"""Seed reviewable amoxicillin candidates from unambiguous FDA dosage sections."""

from __future__ import annotations

import argparse
import re
from collections import defaultdict

from config.db_connection import get_connection


TARGET_DATABASE = "regupharm_ai"
SOURCE_QUERY = "openfda.substance_name:AMOXICILLIN"
FORMS = (
    ("chewable tablet", re.compile(r"\bchewable\s+tablets?\b", re.IGNORECASE)),
    ("tablet", re.compile(r"\btablets?\b", re.IGNORECASE)),
    ("capsule", re.compile(r"\bcapsules?\b", re.IGNORECASE)),
    (
        "oral suspension",
        re.compile(r"\b(?:powder\s+for\s+)?(?:oral\s+)?suspension\b", re.IGNORECASE),
    ),
)
STRENGTH_RE = re.compile(
    r"\b(\d+(?:\.\d+)?)\s*mg(?:\s*/\s*(\d+(?:\.\d+)?)\s*mL)?\b",
    re.IGNORECASE,
)


def _one(value):
    return value[0] if isinstance(value, list) and value else value


def _strengths(text: str, dosage_form: str) -> set[str]:
    result = set()
    for match in STRENGTH_RE.finditer(text):
        amount = match.group(1)
        denominator = match.group(2)
        if dosage_form == "oral suspension":
            # In an oral suspension dosage section, a bare mg amount commonly
            # describes the amount in the standard 5 mL dose. Keep that
            # concentration explicit in the candidate value.
            denominator = denominator or "5"
        result.add(f"{amount} mg/{denominator} mL" if denominator else f"{amount} mg")
    return result


def _parse_rows(rows):
    groups = defaultdict(list)
    skipped_multi_form = 0
    skipped_unparsed = 0
    for label_sk, source_id, raw, openfda in rows:
        dosage_text = " ".join(raw.get("dosage_forms_and_strengths") or [])
        forms = [name for name, pattern in FORMS if pattern.search(dosage_text)]
        if "chewable tablet" in forms and "tablet" in forms:
            forms.remove("tablet")
        if len(forms) != 1:
            skipped_multi_form += 1
            continue
        dosage_form = forms[0]
        strengths = _strengths(dosage_text, dosage_form)
        route = _one(openfda.get("route"))
        generic_name = _one(openfda.get("generic_name"))
        ingredient = _one(openfda.get("substance_name"))
        product_type = _one(openfda.get("product_type"))
        if not strengths or not route or not generic_name or not ingredient or not product_type:
            skipped_unparsed += 1
            continue
        if "PRESCRIPTION" not in str(product_type).upper():
            skipped_unparsed += 1
            continue
        for strength in strengths:
            key = "|".join((str(ingredient).upper(), strength.upper(), dosage_form.upper(), str(route).upper()))
            groups[key].append(
                {
                    "label_sk": label_sk,
                    "source_id": source_id,
                    "product_key": key,
                    "generic_name": str(generic_name).title(),
                    "active_ingredient": str(ingredient).upper(),
                    "strength": strength,
                    "dosage_form": dosage_form,
                    "route": str(route).upper(),
                    "brand": _one(openfda.get("brand_name")),
                }
            )
    return groups, skipped_multi_form, skipped_unparsed


def seed(apply: bool) -> None:
    with get_connection() as conn:
        database = conn.execute("SELECT current_database()").fetchone()[0]
        if database != TARGET_DATABASE:
            raise RuntimeError(f"Refusing to write to {database!r}; expected {TARGET_DATABASE!r}.")
        rows = conn.execute(
            """SELECT fda_drug_label_sk, source_record_id, raw_payload, openfda_data
               FROM stg.stg_fda_drug_label
               WHERE openfda_data->'substance_name' ? 'AMOXICILLIN'
                 AND jsonb_array_length(openfda_data->'substance_name') = 1
               ORDER BY fda_drug_label_sk"""
        ).fetchall()
        groups, skipped_multi_form, skipped_unparsed = _parse_rows(rows)
        label_count = len({item["label_sk"] for labels in groups.values() for item in labels})
        link_count = sum(len(labels) for labels in groups.values())
        print(f"Database: {database}")
        print(f"Single-ingredient amoxicillin labels examined: {len(rows)}")
        print(f"Candidate product groups: {len(groups)}")
        print(f"Labels represented: {label_count}; pending label links to create: {link_count}")
        print(f"Skipped because multiple dosage forms are listed: {skipped_multi_form}")
        print(f"Skipped because required fields could not be parsed: {skipped_unparsed}")
        if not apply:
            for key, labels in sorted(groups.items()):
                print(f"  {key}: {len({item['label_sk'] for item in labels})} label(s)")
            print("Preview only. Re-run with --apply to write candidates and pending links.")
            return

        inserted_candidates = inserted_links = 0
        for key, labels in sorted(groups.items()):
            first = labels[0]
            brands = sorted({str(item["brand"]).strip() for item in labels if item["brand"]})
            brands = [brand for brand in brands if brand]
            inserted = conn.execute(
                """INSERT INTO cfg.fda_product_selection
                       (product_key, generic_name, brand_name, active_ingredient,
                        strength, dosage_form, route, therapeutic_category,
                        product_type, selection_status, selection_reason, source_query)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, 'ANTIBIOTICS', 'PRESCRIPTION',
                           'CANDIDATE', %s, %s)
                   ON CONFLICT (product_key) DO NOTHING
                   RETURNING product_selection_sk""",
                (
                    first["product_key"], first["generic_name"],
                    brands[0] if len(brands) == 1 else None,
                    first["active_ingredient"], first["strength"], first["dosage_form"],
                    first["route"],
                    "Derived from single-form FDA dosage sections; strength, product identity, and label links require review.",
                    SOURCE_QUERY,
                ),
            ).fetchone()
            if inserted:
                inserted_candidates += 1
            selection_sk = conn.execute(
                "SELECT product_selection_sk FROM cfg.fda_product_selection WHERE product_key = %s",
                (first["product_key"],),
            ).fetchone()[0]
            for label in labels:
                linked = conn.execute(
                    """INSERT INTO cfg.fda_product_label_map
                           (product_selection_sk, fda_drug_label_sk, match_method, match_status, match_notes)
                       VALUES (%s, %s, 'INGREDIENT_STRENGTH', 'PENDING', %s)
                       ON CONFLICT (product_selection_sk, fda_drug_label_sk) DO NOTHING
                       RETURNING 1""",
                    (
                        selection_sk,
                        label["label_sk"],
                        "Single-form dosage section lists this strength; confirm product-level match.",
                    ),
                ).fetchone()
                inserted_links += bool(linked)
        print(f"Candidate products inserted: {inserted_candidates}")
        print(f"Pending FDA label links inserted: {inserted_links}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="write candidates and pending label links")
    args = parser.parse_args()
    seed(args.apply)


if __name__ == "__main__":
    main()
