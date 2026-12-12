"""Split curated DailyMed sections into versioned staging chunks."""

from __future__ import annotations

import argparse
import hashlib
import re

from config.db_connection import get_connection


TARGET_DATABASE = "regupharm_ai"
CHUNKER_VERSION = "sentence_window_1500_150_v1"
MAX_CHARS = 1500
OVERLAP_CHARS = 150
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def chunk_text(text: str) -> list[str]:
    """Split text near sentence boundaries, with a small overlap."""
    text = " ".join(text.split())
    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        limit = min(start + MAX_CHARS, len(text))

        if limit == len(text):
            end = limit
        else:
            search_from = start + int(MAX_CHARS * 0.65)
            boundaries = [
                match.end()
                for match in SENTENCE_END.finditer(text, start, limit)
                if match.end() >= search_from
            ]

            if boundaries:
                end = boundaries[-1]
            else:
                whitespace = text.rfind(" ", search_from, limit)
                end = whitespace if whitespace > start else limit

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = max(start + 1, end - OVERLAP_CHARS)
        while start < len(text) and text[start].isspace():
            start += 1

    return chunks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="write the chunks to stg.stg_dailymed_chunk",
    )
    args = parser.parse_args()

    with get_connection() as conn:
        database = conn.execute("SELECT current_database()").fetchone()[0]
        if database != TARGET_DATABASE:
            raise RuntimeError(
                f"Refusing to process {database!r}; expected {TARGET_DATABASE!r}."
            )

        sections = conn.execute(
            """
            SELECT document_section_sk, content_hash, section_text
            FROM doc.document_section
            ORDER BY document_section_sk
            """
        ).fetchall()

        prepared = []
        for section_sk, source_hash, section_text in sections:
            chunks = chunk_text(section_text)
            prepared.append((section_sk, source_hash, chunks))

        total_chunks = sum(len(chunks) for _, _, chunks in prepared)
        longest_chunk = max(
            (len(chunk) for _, _, chunks in prepared for chunk in chunks),
            default=0,
        )
        long_sections = sum(
            1 for _, _, chunks in prepared if len(chunks) > 1
        )

        print(f"Database: {database}")
        print(f"Sections read: {len(sections)}")
        print(f"Chunks prepared: {total_chunks}")
        print(f"Sections split into multiple chunks: {long_sections}")
        print(f"Longest chunk: {longest_chunk} characters")

        if not args.apply:
            print("Preview only; no rows were written. Add --apply to save chunks.")
            return

        changed = 0
        stale_removed = 0

        for section_sk, source_hash, chunks in prepared:
            for sequence, chunk in enumerate(chunks, start=1):
                chunk_hash = hashlib.sha256(chunk.encode("utf-8")).hexdigest()
                result = conn.execute(
                    """
                    INSERT INTO stg.stg_dailymed_chunk (
                        document_section_sk,
                        chunker_version,
                        chunk_sequence,
                        chunk_text,
                        source_content_hash,
                        content_hash
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (
                        document_section_sk,
                        chunker_version,
                        chunk_sequence
                    )
                    DO UPDATE SET
                        chunk_text = EXCLUDED.chunk_text,
                        source_content_hash = EXCLUDED.source_content_hash,
                        content_hash = EXCLUDED.content_hash
                    WHERE ROW(
                        stg.stg_dailymed_chunk.chunk_text,
                        stg.stg_dailymed_chunk.source_content_hash,
                        stg.stg_dailymed_chunk.content_hash
                    ) IS DISTINCT FROM ROW(
                        EXCLUDED.chunk_text,
                        EXCLUDED.source_content_hash,
                        EXCLUDED.content_hash
                    )
                    """,
                    (
                        section_sk,
                        CHUNKER_VERSION,
                        sequence,
                        chunk,
                        source_hash,
                        chunk_hash,
                    ),
                )
                changed += result.rowcount

            result = conn.execute(
                """
                DELETE FROM stg.stg_dailymed_chunk
                WHERE document_section_sk = %s
                  AND chunker_version = %s
                  AND chunk_sequence > %s
                """,
                (section_sk, CHUNKER_VERSION, len(chunks)),
            )
            stale_removed += result.rowcount

        print(f"Chunk rows inserted or updated: {changed}")
        print(f"Stale chunks removed: {stale_removed}")


if __name__ == "__main__":
    main()