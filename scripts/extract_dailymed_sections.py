"""Extract titled sections from staged DailyMed XML files."""

from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path
import xml.etree.ElementTree as ET

from config.db_connection import get_connection


PROJECT_ROOT = Path(__file__).resolve().parents[1]
TARGET_DATABASE = "regupharm_ai"
SECTION_CODE_RE = re.compile(r"^\s*(\d+(?:\.\d+)*)(?:\s|$)")


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def section_heading(section: ET.Element) -> tuple[str | None, str | None]:
    title = None
    code_value = None
    display_name = None

    for child in section:
        if local_name(child.tag) == "title":
            title = " ".join("".join(child.itertext()).split())
        elif local_name(child.tag) == "code":
            code_value = child.attrib.get("code")
            display_name = child.attrib.get("displayName")

    return title or display_name, code_value


def titled_sections(node: ET.Element):
    """Yield headed sections without separately yielding nested subsections."""
    for child in node:
        if local_name(child.tag) == "section":
            heading, code_value = section_heading(child)
            if heading:
                yield child, heading, code_value
                continue
        yield from titled_sections(child)


def extract_sections(xml_path: Path) -> list[dict[str, object]]:
    root = ET.parse(xml_path).getroot()
    extracted = []

    for section, title, code_value in titled_sections(root):
        text = " ".join(part.strip() for part in section.itertext() if part.strip())
        if not text:
            continue

        code_match = SECTION_CODE_RE.match(title)
        content_hash = hashlib.sha256(
            f"{title}\n{text}".encode("utf-8")
        ).hexdigest()

        extracted.append(
            {
                "section_sequence": len(extracted) + 1,
                "section_code": code_value
                or (code_match.group(1) if code_match else None),
                "section_title": title,
                "section_text": text,
                "content_hash": content_hash,
            }
        )

    return extracted


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="write extracted sections to the staging table",
    )
    args = parser.parse_args()

    with get_connection() as conn:
        database = conn.execute("SELECT current_database()").fetchone()[0]
        if database != TARGET_DATABASE:
            raise RuntimeError(
                f"Refusing to process {database!r}; expected {TARGET_DATABASE!r}."
            )

        documents = conn.execute(
            """
            SELECT dailymed_document_sk, xml_file_path
            FROM stg.stg_dailymed_document
            WHERE xml_download_status = 'SUCCESS'
              AND xml_file_path IS NOT NULL
            ORDER BY dailymed_document_sk
            """
        ).fetchall()

        parsed = []
        errors = []

        for document_sk, relative_path in documents:
            xml_path = (PROJECT_ROOT / relative_path).resolve()
            try:
                if not xml_path.is_file():
                    raise FileNotFoundError(relative_path)
                parsed.append((document_sk, extract_sections(xml_path)))
            except (ET.ParseError, OSError, ValueError) as exc:
                errors.append((document_sk, str(exc)))

        section_total = sum(len(sections) for _, sections in parsed)
        documents_with_sections = sum(bool(sections) for _, sections in parsed)

        print(f"Database: {database}")
        print(f"XML documents found: {len(documents)}")
        print(f"Documents parsed: {len(parsed)}")
        print(f"Documents with sections: {documents_with_sections}")
        print(f"Sections extracted: {section_total}")
        print(f"Documents with errors: {len(errors)}")

        if not args.apply:
            print("Preview only; no rows were written. Add --apply to save the sections.")
            return

        changed = 0
        for document_sk, sections in parsed:
            for section in sections:
                result = conn.execute(
                    """
                    INSERT INTO stg.stg_dailymed_section (
                        dailymed_document_sk,
                        section_sequence,
                        section_code,
                        section_title,
                        section_text,
                        content_hash
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (dailymed_document_sk, section_sequence)
                    DO UPDATE SET
                        section_code = EXCLUDED.section_code,
                        section_title = EXCLUDED.section_title,
                        section_text = EXCLUDED.section_text,
                        content_hash = EXCLUDED.content_hash,
                        extracted_at = CURRENT_TIMESTAMP
                    WHERE stg.stg_dailymed_section.content_hash
                          IS DISTINCT FROM EXCLUDED.content_hash
                    """,
                    (
                        document_sk,
                        section["section_sequence"],
                        section["section_code"],
                        section["section_title"],
                        section["section_text"],
                        section["content_hash"],
                    ),
                )
                changed += result.rowcount

        print(f"Section rows inserted or updated: {changed}")
        for document_sk, error in errors[:10]:
            print(f"Could not parse document {document_sk}: {error}")


if __name__ == "__main__":
    main()