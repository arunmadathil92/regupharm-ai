"""Fetch openFDA label pages, retain raw JSON, and upsert into staging."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from psycopg.types.json import Jsonb

from config.db_connection import get_connection
from scripts.openfda_client import LABEL_ENDPOINT, OpenFDAClient


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "fda" / "raw"
TARGET_DATABASE = "regupharm_ai"


def _first_text(value: Any) -> str | None:
    if isinstance(value, list):
        value = value[0] if value else None
    return None if value is None else str(value)


def _prepare_record(record: dict[str, Any]) -> dict[str, Any]:
    openfda = record.get("openfda")
    openfda = openfda if isinstance(openfda, dict) else None

    source_record_id = _first_text(record.get("id"))
    if not source_record_id and openfda:
        source_record_id = _first_text(openfda.get("spl_id"))
    if not source_record_id:
        raise ValueError("FDA label record has no source record ID.")

    spl_set_id = _first_text(record.get("set_id"))
    if not spl_set_id and openfda:
        spl_set_id = _first_text(openfda.get("spl_set_id"))

    canonical_json = json.dumps(
        record,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return {
        "source_record_id": source_record_id,
        "spl_set_id": spl_set_id,
        "effective_time": _first_text(record.get("effective_time")),
        "label_version": _first_text(record.get("version")),
        "openfda_data": openfda,
        "raw_payload": record,
        "record_hash": hashlib.sha256(canonical_json).hexdigest(),
    }


def _create_run(query_parameters: dict[str, Any]) -> int:
    with get_connection() as conn:
        database_name = conn.execute("SELECT current_database()").fetchone()[0]
        if database_name != TARGET_DATABASE:
            raise RuntimeError(
                f"Refusing to ingest into {database_name!r}; expected {TARGET_DATABASE!r}."
            )
        row = conn.execute(
            """
            INSERT INTO stg.stg_fda_ingestion_run
                (api_endpoint, query_parameters, run_status)
            VALUES (%s, %s, 'RUNNING')
            RETURNING ingestion_run_id
            """,
            (LABEL_ENDPOINT, Jsonb(query_parameters)),
        ).fetchone()
        return row[0]


def _write_raw_page(run_id: int, page_number: int, payload: dict[str, Any]) -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = RAW_DIR / f"openfda_run_{run_id}_page_{page_number:04d}.json"
    with path.open("x", encoding="utf-8") as output:
        json.dump(payload, output, ensure_ascii=False, indent=2)
        output.write("\n")
    return path


def _store_records(
    run_id: int,
    records: list[dict[str, Any]],
    response_meta: dict[str, Any],
    records_received: int,
) -> tuple[int, int, int]:
    prepared = [_prepare_record(record) for record in records]
    inserted = updated = skipped = 0

    with get_connection() as conn:
        database_name = conn.execute("SELECT current_database()").fetchone()[0]
        if database_name != TARGET_DATABASE:
            raise RuntimeError(
                f"Refusing to ingest into {database_name!r}; expected {TARGET_DATABASE!r}."
            )

        ids = [row["source_record_id"] for row in prepared]
        existing = {}
        if ids:
            existing = dict(
                conn.execute(
                    """
                    SELECT source_record_id, record_hash
                    FROM stg.stg_fda_drug_label
                    WHERE source_record_id = ANY(%s)
                    """,
                    (ids,),
                ).fetchall()
            )

        for row in prepared:
            source_record_id = row["source_record_id"]
            old_hash = existing.get(source_record_id)
            if old_hash == row["record_hash"]:
                skipped += 1
                continue

            if old_hash is None:
                conn.execute(
                    """
                    INSERT INTO stg.stg_fda_drug_label (
                        ingestion_run_id, source_record_id, spl_set_id,
                        effective_time, label_version, openfda_data,
                        raw_payload, record_hash, api_endpoint
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        run_id,
                        source_record_id,
                        row["spl_set_id"],
                        row["effective_time"],
                        row["label_version"],
                        Jsonb(row["openfda_data"]) if row["openfda_data"] is not None else None,
                        Jsonb(row["raw_payload"]),
                        row["record_hash"],
                        LABEL_ENDPOINT,
                    ),
                )
                inserted += 1
            else:
                conn.execute(
                    """
                    UPDATE stg.stg_fda_drug_label
                    SET ingestion_run_id = %s,
                        spl_set_id = %s,
                        effective_time = %s,
                        label_version = %s,
                        openfda_data = %s,
                        raw_payload = %s,
                        record_hash = %s,
                        api_endpoint = %s,
                        retrieved_at = CURRENT_TIMESTAMP
                    WHERE source_record_id = %s
                    """,
                    (
                        run_id,
                        row["spl_set_id"],
                        row["effective_time"],
                        row["label_version"],
                        Jsonb(row["openfda_data"]) if row["openfda_data"] is not None else None,
                        Jsonb(row["raw_payload"]),
                        row["record_hash"],
                        LABEL_ENDPOINT,
                        source_record_id,
                    ),
                )
                updated += 1

            existing[source_record_id] = row["record_hash"]

        run_status = "SUCCESS"
        conn.execute(
            """
            UPDATE stg.stg_fda_ingestion_run
            SET fda_response_meta = %s,
                records_received = %s,
                records_inserted = %s,
                records_updated = %s,
                records_skipped = %s,
                run_status = %s,
                completed_at = CURRENT_TIMESTAMP,
                error_message = NULL
            WHERE ingestion_run_id = %s
            """,
            (
                Jsonb(response_meta),
                records_received,
                inserted,
                updated,
                skipped,
                run_status,
                run_id,
            ),
        )

    return inserted, updated, skipped


def _mark_failed(run_id: int, records_received: int, error: Exception) -> None:
    message = f"{type(error).__name__}: {error}"[:2000]
    with get_connection() as conn:
        database_name = conn.execute("SELECT current_database()").fetchone()[0]
        if database_name != TARGET_DATABASE:
            raise RuntimeError(
                f"Refusing to update run in {database_name!r}; expected {TARGET_DATABASE!r}."
            )
        conn.execute(
            """
            UPDATE stg.stg_fda_ingestion_run
            SET records_received = %s,
                run_status = 'FAILED',
                completed_at = CURRENT_TIMESTAMP,
                error_message = %s
            WHERE ingestion_run_id = %s
            """,
            (records_received, message, run_id),
        )


def ingest(search: str | None, max_records: int, page_size: int) -> None:
    query_parameters = {
        "search": search,
        "max_records": max_records,
        "page_size": page_size,
    }
    run_id = _create_run(query_parameters)
    received = 0
    all_records: list[dict[str, Any]] = []
    first_meta: dict[str, Any] = {}
    raw_paths: list[Path] = []

    try:
        client = OpenFDAClient()
        for page_number, payload in enumerate(
            client.iter_pages(
                search=search,
                max_records=max_records,
                page_size=page_size,
            ),
            start=1,
        ):
            raw_paths.append(_write_raw_page(run_id, page_number, payload))
            if not first_meta:
                first_meta = payload["meta"]
            page_records = payload["results"]
            received += len(page_records)
            all_records.extend(page_records)

        inserted, updated, skipped = _store_records(
            run_id,
            all_records,
            first_meta,
            received,
        )
    except Exception as exc:
        _mark_failed(run_id, received, exc)
        raise

    print(f"Database: {TARGET_DATABASE}")
    print(f"Ingestion run: {run_id} (SUCCESS)")
    print(
        f"Received: {received}; inserted: {inserted}; "
        f"updated: {updated}; skipped: {skipped}"
    )
    for path in raw_paths:
        print(f"Raw response: {path.relative_to(PROJECT_ROOT)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--search",
        default="active_ingredient:acetaminophen",
        help="openFDA drug-label search expression",
    )
    parser.add_argument(
        "--max-records",
        type=int,
        default=1,
        help="maximum records to retrieve (default: 1)",
    )
    parser.add_argument(
        "--page-size",
        type=int,
        default=100,
        help="records per API page, up to 1000 (default: 100)",
    )
    args = parser.parse_args()
    ingest(args.search, args.max_records, args.page_size)


if __name__ == "__main__":
    main()
