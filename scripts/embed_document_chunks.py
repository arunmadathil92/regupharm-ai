"""Generate local Ollama embeddings for document chunks."""

from __future__ import annotations

import argparse
import json
from urllib.request import Request, urlopen

from config.db_connection import get_connection


TARGET_DATABASE = "regupharm_ai"
OLLAMA_URL = "http://localhost:11434/api/embed"
MODEL = "embeddinggemma"
DIMENSIONS = 768


def pending_chunks(limit: int | None):
    sql = """
        SELECT c.document_chunk_sk, c.content_hash, c.chunk_text
        FROM doc.document_chunk AS c
        LEFT JOIN stg.stg_chunk_embedding AS e
          ON e.document_chunk_sk = c.document_chunk_sk
         AND e.embedding_model = %s
        WHERE e.stg_chunk_embedding_sk IS NULL
           OR e.content_hash IS DISTINCT FROM c.content_hash
        ORDER BY c.document_chunk_sk
    """
    params = [MODEL]
    if limit is not None:
        sql += " LIMIT %s"
        params.append(limit)

    with get_connection() as conn:
        database = conn.execute("SELECT current_database()").fetchone()[0]
        if database != TARGET_DATABASE:
            raise RuntimeError(
                f"Refusing to process {database!r}; expected {TARGET_DATABASE!r}."
            )
        return conn.execute(sql, params).fetchall()


def get_embeddings(texts: list[str]) -> list[list[float]]:
    payload = json.dumps({"model": MODEL, "input": texts}).encode("utf-8")
    request = Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
    )

    with urlopen(request, timeout=180) as response:
        result = json.load(response)

    vectors = result.get("embeddings")
    if not isinstance(vectors, list) or len(vectors) != len(texts):
        raise RuntimeError("Ollama returned an unexpected number of embeddings.")

    for vector in vectors:
        if len(vector) != DIMENSIONS:
            raise RuntimeError(
                f"Expected {DIMENSIONS} dimensions; Ollama returned {len(vector)}."
            )
    return vectors


def vector_literal(vector: list[float]) -> str:
    return "[" + ",".join(format(value, ".9g") for value in vector) + "]"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="generate embeddings and write them to staging",
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="process at most this many chunks; useful for a small pilot",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=8,
        help="chunks sent to Ollama per request (default: 8)",
    )
    args = parser.parse_args()

    if args.limit is not None and args.limit < 1:
        raise ValueError("--limit must be at least 1.")
    if args.batch_size < 1:
        raise ValueError("--batch-size must be at least 1.")

    rows = pending_chunks(args.limit)
    print(f"Embedding model: {MODEL}")
    print(f"Pending chunks: {len(rows)}")

    if not args.apply:
        print("Preview only; no model calls or database writes. Add --apply to proceed.")
        return

    completed = 0
    for offset in range(0, len(rows), args.batch_size):
        batch = rows[offset : offset + args.batch_size]
        vectors = get_embeddings([row[2] for row in batch])

        values = [
            (
                row[0],
                MODEL,
                row[1],
                vector_literal(vector),
            )
            for row, vector in zip(batch, vectors)
        ]

        with get_connection() as conn:
            database = conn.execute("SELECT current_database()").fetchone()[0]
            if database != TARGET_DATABASE:
                raise RuntimeError(
                    f"Refusing to write to {database!r}; expected {TARGET_DATABASE!r}."
                )
            conn.cursor().executemany(
                """
                INSERT INTO stg.stg_chunk_embedding (
                    document_chunk_sk,
                    embedding_model,
                    content_hash,
                    embedding
                )
                VALUES (%s, %s, %s, %s::vector)
                ON CONFLICT (document_chunk_sk, embedding_model)
                DO UPDATE SET
                    content_hash = EXCLUDED.content_hash,
                    embedding = EXCLUDED.embedding,
                    created_at = CURRENT_TIMESTAMP
                WHERE stg.stg_chunk_embedding.content_hash
                      IS DISTINCT FROM EXCLUDED.content_hash
                """,
                values,
            )

        completed += len(batch)
        print(f"Embedded {completed}/{len(rows)} chunks")

    print(f"Completed local embedding for {completed} chunks.")


if __name__ == "__main__":
    main()