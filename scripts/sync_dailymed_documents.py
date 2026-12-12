"""Sync DailyMed SPL XML/PDF files for FDA labels already in staging."""

from __future__ import annotations

import argparse
import hashlib
import io
import re
import time
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Literal
from urllib.parse import quote

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config.db_connection import get_connection


PROJECT_ROOT = Path(__file__).resolve().parents[1]
XML_ROOT = PROJECT_ROOT / "data" / "fda" / "xml"
PDF_ROOT = PROJECT_ROOT / "data" / "fda" / "pdf"
TARGET_DATABASE = "regupharm_ai"
DAILYMED_SERVICES = "https://dailymed.nlm.nih.gov/dailymed/services/v2/spls"
DAILYMED_PDF = "https://dailymed.nlm.nih.gov/dailymed/downloadpdffile.cfm"

DownloadStatus = Literal["SUCCESS", "FAILED", "NOT_AVAILABLE"]


@dataclass
class DownloadResult:
    status: DownloadStatus
    path: str | None = None
    size_bytes: int | None = None
    checksum: str | None = None
    error: str | None = None
    source_url: str | None = None


@dataclass
class DocumentResult:
    spl_set_id: str
    document_version: str | None
    effective_time: str | None
    source_url: str
    xml: DownloadResult
    pdf: DownloadResult
    error: str | None


def _session(retries: int) -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=retries,
        connect=retries,
        read=retries,
        status=retries,
        backoff_factor=0.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET"}),
        respect_retry_after_header=True,
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))
    session.headers.update({"User-Agent": "ReguPharmAI/0.1 (public FDA label sync)"})
    return session


def _xml_details(content: bytes, expected_set_id: str) -> tuple[str | None, str | None]:
    root = ET.fromstring(content)
    names = lambda element: element.tag.rsplit("}", 1)[-1].lower()

    found_set_ids = {
        value.lower()
        for element in root.iter()
        if names(element) == "setid"
        for value in (element.attrib.get("root"), element.attrib.get("extension"))
        if value
    }
    if found_set_ids and expected_set_id.lower() not in found_set_ids:
        raise ValueError("DailyMed XML set ID does not match the requested FDA set ID.")

    version = None
    effective_time = None
    for element in root.iter():
        if version is None and names(element) == "versionnumber":
            version = element.attrib.get("value") or (element.text or "").strip() or None
        if effective_time is None and names(element) == "effectivetime":
            value = element.attrib.get("value")
            if value and re.fullmatch(r"\d{8}", value):
                effective_time = value
        if version is not None and effective_time is not None:
            break
    return version, effective_time


def _file_result(path: Path, content: bytes, source_url: str) -> DownloadResult:
    return DownloadResult(
        status="SUCCESS",
        path=path.relative_to(PROJECT_ROOT).as_posix(),
        size_bytes=len(content),
        checksum=hashlib.sha256(content).hexdigest(),
        source_url=source_url,
    )


def _save_download(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".part")
    temporary_path.write_bytes(content)
    temporary_path.replace(path)


def _download(
    session: requests.Session,
    *,
    url: str,
    path: Path,
    kind: Literal["xml", "pdf"],
    set_id: str,
    timeout: tuple[float, float],
) -> tuple[DownloadResult, str | None, str | None]:
    if path.exists():
        content = path.read_bytes()
        if kind == "pdf":
            if not content.startswith(b"%PDF-"):
                return DownloadResult("FAILED", error="Existing local file is not a PDF."), None, None
            return _file_result(path, content, url), None, None
        try:
            version, effective_time = _xml_details(content, set_id)
        except (ET.ParseError, ValueError) as exc:
            return DownloadResult("FAILED", error=f"Existing local XML is invalid: {exc}"), None, None
        return _file_result(path, content, url), version, effective_time

    try:
        response = session.get(url, timeout=timeout)
    except requests.RequestException as exc:
        return DownloadResult("FAILED", error=f"Request failed ({type(exc).__name__})."), None, None

    if response.status_code == 404:
        if kind == "xml":
            zip_url = f"https://dailymed.nlm.nih.gov/dailymed/downloadzipfile.cfm?setId={quote(set_id, safe='')}"
            try:
                zip_response = session.get(zip_url, timeout=timeout)
            except requests.RequestException as exc:
                return DownloadResult(
                    "FAILED", error=f"DailyMed XML and ZIP requests failed ({type(exc).__name__})."
                ), None, None
            if zip_response.status_code == 404:
                return DownloadResult(
                    "NOT_AVAILABLE", error="DailyMed XML and ZIP endpoints returned HTTP 404."
                ), None, None
            if not zip_response.ok:
                return DownloadResult(
                    "FAILED", error=f"DailyMed ZIP endpoint returned HTTP {zip_response.status_code}."
                ), None, None
            try:
                with zipfile.ZipFile(io.BytesIO(zip_response.content)) as archive:
                    xml_members = [
                        name for name in archive.namelist()
                        if name.lower().endswith(".xml") and not name.endswith("/")
                    ]
                    if not xml_members:
                        raise ValueError("DailyMed ZIP contained no XML file.")
                    content = archive.read(xml_members[0])
                version, effective_time = _xml_details(content, set_id)
            except (zipfile.BadZipFile, KeyError, ET.ParseError, ValueError) as exc:
                return DownloadResult(
                    "FAILED", error=f"DailyMed ZIP XML validation failed: {exc}"
                ), None, None
            _save_download(path, content)
            return _file_result(path, content, zip_url), version, effective_time
        return DownloadResult("NOT_AVAILABLE", error="DailyMed returned HTTP 404."), None, None
    if not response.ok:
        return DownloadResult("FAILED", error=f"DailyMed returned HTTP {response.status_code}."), None, None

    content = response.content
    version = effective_time = None
    if kind == "pdf":
        if not content.startswith(b"%PDF-"):
            return DownloadResult("FAILED", error="DailyMed response was not a PDF."), None, None
    else:
        try:
            version, effective_time = _xml_details(content, set_id)
        except (ET.ParseError, ValueError) as exc:
            return DownloadResult("FAILED", error=f"DailyMed XML validation failed: {exc}"), None, None

    _save_download(path, content)
    return _file_result(path, content, url), version, effective_time


def _collect_set_ids(
    max_documents: int,
    ingredient: str | None = None,
) -> tuple[list[str], list[tuple[int, str]], str]:
    with get_connection() as conn:
        database_name = conn.execute("SELECT current_database()").fetchone()[0]
        if database_name != TARGET_DATABASE:
            raise RuntimeError(
                f"Refusing to sync from {database_name!r}; expected {TARGET_DATABASE!r}."
            )
        query = """
            SELECT fda_drug_label_sk, spl_set_id
            FROM stg.stg_fda_drug_label
            WHERE spl_set_id IS NOT NULL
              AND (%s::text IS NULL OR openfda_data->'substance_name' ? upper(%s))
            ORDER BY spl_set_id, fda_drug_label_sk
            """
        labels = conn.execute(query, (ingredient, ingredient)).fetchall()

    unique_set_ids = list(dict.fromkeys(set_id for _, set_id in labels))[:max_documents]
    selected_set_ids = set(unique_set_ids)
    selected_labels = [
        (label_sk, set_id) for label_sk, set_id in labels if set_id in selected_set_ids
    ]
    return unique_set_ids, selected_labels, database_name


def _fetch_documents(
    set_ids: list[str],
    *,
    timeout: tuple[float, float],
    retries: int,
    delay_seconds: float,
) -> list[DocumentResult]:
    session = _session(retries)
    results: list[DocumentResult] = []
    for index, set_id in enumerate(set_ids, start=1):
        escaped_set_id = quote(set_id, safe="")
        xml_url = f"{DAILYMED_SERVICES}/{escaped_set_id}.xml"
        pdf_url = f"{DAILYMED_PDF}?setId={escaped_set_id}"
        xml_path = XML_ROOT / set_id / "label.xml"
        pdf_path = PDF_ROOT / set_id / "label.pdf"

        xml_result, version, effective_time = _download(
            session,
            url=xml_url,
            path=xml_path,
            kind="xml",
            set_id=set_id,
            timeout=timeout,
        )
        time.sleep(delay_seconds)
        pdf_result, _, _ = _download(
            session,
            url=pdf_url,
            path=pdf_path,
            kind="pdf",
            set_id=set_id,
            timeout=timeout,
        )

        errors = [item for item in (xml_result.error, pdf_result.error) if item]
        results.append(
            DocumentResult(
                spl_set_id=set_id,
                document_version=version,
                effective_time=effective_time,
                source_url=xml_result.source_url or xml_url,
                xml=xml_result,
                pdf=pdf_result,
                error="; ".join(errors)[:2000] or None,
            )
        )
        if index % 25 == 0 or index == len(set_ids):
            print(f"Fetched DailyMed documents for {index}/{len(set_ids)} set IDs.", flush=True)
        time.sleep(delay_seconds)

    return results


def _upsert_documents(
    label_set_ids: list[tuple[int, str]],
    documents: list[DocumentResult],
) -> tuple[int, int, int]:
    document_ids: dict[str, int] = {}
    documents_by_set_id = {item.spl_set_id: item for item in documents}
    successful_files = 0
    removed_placeholders = 0
    with get_connection() as conn:
        database_name = conn.execute("SELECT current_database()").fetchone()[0]
        if database_name != TARGET_DATABASE:
            raise RuntimeError(
                f"Refusing to write to {database_name!r}; expected {TARGET_DATABASE!r}."
            )

        for document in documents:
            cursor = conn.execute(
                """
                INSERT INTO stg.stg_dailymed_document (
                    spl_set_id, document_version, effective_time,
                    xml_file_path, xml_file_size_bytes, xml_checksum,
                    xml_download_status, xml_downloaded_at,
                    pdf_file_path, pdf_file_size_bytes, pdf_checksum,
                    pdf_download_status, pdf_downloaded_at,
                    source_url, last_error, updated_at
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s, %s,
                    CASE WHEN %s = 'SUCCESS' THEN CURRENT_TIMESTAMP END,
                    %s, %s, %s, %s,
                    CASE WHEN %s = 'SUCCESS' THEN CURRENT_TIMESTAMP END,
                    %s, %s, CURRENT_TIMESTAMP
                )
                ON CONFLICT (spl_set_id, document_version) DO UPDATE SET
                    effective_time = EXCLUDED.effective_time,
                    xml_file_path = EXCLUDED.xml_file_path,
                    xml_file_size_bytes = EXCLUDED.xml_file_size_bytes,
                    xml_checksum = EXCLUDED.xml_checksum,
                    xml_download_status = EXCLUDED.xml_download_status,
                    xml_downloaded_at = EXCLUDED.xml_downloaded_at,
                    pdf_file_path = EXCLUDED.pdf_file_path,
                    pdf_file_size_bytes = EXCLUDED.pdf_file_size_bytes,
                    pdf_checksum = EXCLUDED.pdf_checksum,
                    pdf_download_status = EXCLUDED.pdf_download_status,
                    pdf_downloaded_at = EXCLUDED.pdf_downloaded_at,
                    source_url = EXCLUDED.source_url,
                    last_error = EXCLUDED.last_error,
                    updated_at = CURRENT_TIMESTAMP
                RETURNING dailymed_document_sk
                """,
                (
                    document.spl_set_id,
                    document.document_version,
                    document.effective_time,
                    document.xml.path,
                    document.xml.size_bytes,
                    document.xml.checksum,
                    document.xml.status,
                    document.xml.status,
                    document.pdf.path,
                    document.pdf.size_bytes,
                    document.pdf.checksum,
                    document.pdf.status,
                    document.pdf.status,
                    document.source_url,
                    document.error,
                ),
            )
            document_ids[document.spl_set_id] = cursor.fetchone()[0]
            if document.xml.status == "SUCCESS" or document.pdf.status == "SUCCESS":
                successful_files += 1

        mappings = 0
        for label_sk, set_id in label_set_ids:
            document_sk = document_ids.get(set_id)
            if document_sk is None:
                continue
            result = documents_by_set_id[set_id]
            if result.xml.status != "SUCCESS" and result.pdf.status != "SUCCESS":
                continue
            conn.execute(
                """
                INSERT INTO cfg.fda_label_dailymed_map (
                    fda_drug_label_sk, dailymed_document_sk,
                    match_method, match_status, match_notes
                )
                VALUES (%s, %s, 'SPL_SET_ID', 'CONFIRMED', %s)
                ON CONFLICT (fda_drug_label_sk, dailymed_document_sk) DO UPDATE SET
                    match_method = EXCLUDED.match_method,
                    match_status = EXCLUDED.match_status,
                    match_notes = EXCLUDED.match_notes
                """,
                (
                    label_sk,
                    document_sk,
                    f"Exact SPL set ID match; XML={result.xml.status}; PDF={result.pdf.status}",
                ),
            )
            mappings += 1

        for set_id, current_document_sk in document_ids.items():
            current_document = documents_by_set_id[set_id]
            if current_document.document_version is None:
                continue
            placeholders = conn.execute(
                """
                SELECT dailymed_document_sk
                FROM stg.stg_dailymed_document
                WHERE spl_set_id = %s
                  AND document_version IS NULL
                  AND xml_download_status <> 'SUCCESS'
                  AND dailymed_document_sk <> %s
                """,
                (set_id, current_document_sk),
            ).fetchall()
            for (placeholder_sk,) in placeholders:
                conn.execute(
                    "DELETE FROM cfg.fda_label_dailymed_map WHERE dailymed_document_sk = %s",
                    (placeholder_sk,),
                )
                conn.execute(
                    "DELETE FROM stg.stg_dailymed_document WHERE dailymed_document_sk = %s",
                    (placeholder_sk,),
                )
                removed_placeholders += 1

    return successful_files, mappings, removed_placeholders


def sync(
    max_documents: int,
    delay_seconds: float,
    retries: int,
    ingredient: str | None = None,
) -> None:
    if max_documents < 1:
        raise ValueError("max_documents must be at least 1.")
    if delay_seconds < 0:
        raise ValueError("delay_seconds cannot be negative.")

    set_ids, label_set_ids, database_name = _collect_set_ids(max_documents, ingredient)
    if not set_ids:
        print("No staged FDA labels have an SPL set ID.")
        return

    filter_label = f"; ingredient: {ingredient}" if ingredient else ""
    print(f"Database: {database_name}; unique DailyMed set IDs: {len(set_ids)}{filter_label}")
    documents = _fetch_documents(
        set_ids,
        timeout=(5.0, 45.0),
        retries=retries,
        delay_seconds=delay_seconds,
    )
    successful_xml = sum(item.xml.status == "SUCCESS" for item in documents)
    successful_pdf = sum(item.pdf.status == "SUCCESS" for item in documents)
    unavailable_xml = sum(item.xml.status == "NOT_AVAILABLE" for item in documents)
    unavailable_pdf = sum(item.pdf.status == "NOT_AVAILABLE" for item in documents)
    successful_files, mappings, removed_placeholders = _upsert_documents(label_set_ids, documents)

    print(f"DailyMed rows upserted: {len(documents)}")
    print(f"XML successful: {successful_xml}; unavailable: {unavailable_xml}")
    print(f"PDF successful: {successful_pdf}; unavailable: {unavailable_pdf}")
    print(f"Set IDs with at least one file: {successful_files}")
    print(f"Confirmed FDA-to-DailyMed mappings upserted: {mappings}")
    print(f"Superseded unavailable placeholders removed: {removed_placeholders}")
    failed = [item for item in documents if item.xml.status == "FAILED" or item.pdf.status == "FAILED"]
    for item in failed[:20]:
        print(f"FAILED {item.spl_set_id}: {item.error}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-documents", type=int, default=200)
    parser.add_argument("--delay-seconds", type=float, default=0.15)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument(
        "--ingredient",
        help="only sync labels whose harmonized active substance matches this name",
    )
    args = parser.parse_args()
    sync(args.max_documents, args.delay_seconds, args.retries, args.ingredient)


if __name__ == "__main__":
    main()
