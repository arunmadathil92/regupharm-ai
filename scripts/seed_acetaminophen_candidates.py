"""Create reviewable catalog candidates from staged single-ingredient labels."""

from __future__ import annotations

import argparse
import re
from collections import defaultdict

from config.db_connection import get_connection


TARGET_DATABASE = "regupharm_ai"
SOURCE_QUERY = "active_ingredient:acetaminophen"
FORM_RE = re.compile(r"\(in each\s+([^)]*)\)", re.IGNORECASE)
STRENGTH_RE = re.compile(r"\b(\d+(?:\.\d+)?)\s*mg\b", re.IGNORECASE)


def _one(value):
    if isinstance(value, list):
        return value[0] if value else None
    return value


def _normalized_form(value: str) -> str:
    value = re.sub(r"\s+", " ", value.strip().lower())
    if "teaspoonful" in value or re.search(r"\b\d+(?:\.\d+)?\s*ml\b", value):
        return "oral liquid"
    if "extended-release" in value or "extended release" in value:
        return "extended-release tablet" if "tablet" in value else value
    return value


def _prepare(row):
    label_sk, source_id, openfda, raw = row
    ingredients = openfda.get("substance_name") or []
    ingredient_names = {str(x).strip().upper() for x in ingredients if x}
    if ingredient_names != {"ACETAMINOPHEN"}:
        return None

    active_text = " ".join(raw.get("active_ingredient") or [])
    form_match = FORM_RE.search(active_text)
    strength_match = STRENGTH_RE.search(active_text)
    route = _one(openfda.get("route"))
    product_type = _one(openfda.get("product_type"))
    if not form_match or not strength_match or not route or not product_type:
        return None

    amount = strength_match.group(1).rstrip("0").rstrip(".") if "." in strength_match.group(1) else strength_match.group(1)
    strength = f"{amount} mg"
    dosage_form = _normalized_form(form_match.group(1))
    route = str(route).strip().upper()
    product_type = "OTC" if "OTC" in str(product_type).upper() else "PRESCRIPTION"
    key = "|".join(("ACETAMINOPHEN", strength.upper(), dosage_form.upper(), route))
    return {
        "label_sk": label_sk,
        "source_id": source_id,
        "group_key": key,
        "product_key": key,
        "generic_name": "Acetaminophen",
        "active_ingredient": "ACETAMINOPHEN",
        "strength": strength,
        "dosage_form": dosage_form,
        "route": route,
        "product_type": product_type,
        "brand": _one(openfda.get("brand_name")),
    }


def seed(apply: bool) -> None:
    with get_connection() as conn:
        db = conn.execute("SELECT current_database()").fetchone()[0]
        if db != TARGET_DATABASE:
            raise RuntimeError(f"Refusing to write to {db!r}; expected {TARGET_DATABASE!r}.")

        rows = conn.execute(
            """SELECT fda_drug_label_sk, source_record_id, openfda_data, raw_payload
               FROM stg.stg_fda_drug_label
               WHERE jsonb_typeof(openfda_data->'substance_name') = 'array'
                 AND jsonb_array_length(openfda_data->'substance_name') = 1
               ORDER BY fda_drug_label_sk"""
        ).fetchall()
        groups = defaultdict(list)
        skipped = 0
        for row in rows:
            prepared = _prepare(row)
            if prepared is None:
                skipped += 1
                continue
            groups[prepared["group_key"]].append(prepared)

        print(f"Database: {db}")
        print(f"Single-ingredient labels examined: {len(rows)}")
        print(f"Candidate product groups: {len(groups)}")
        print(f"Labels linked by parsed ingredient/strength/form/route: {sum(map(len, groups.values()))}")
        print(f"Skipped for missing or unparsed fields: {skipped}")
        if not apply:
            for key, labels in sorted(groups.items()):
                print(f"  {key}: {len(labels)} label(s)")
            print("Preview only. Re-run with --apply to write candidate rows and pending label links.")
            return

        inserted_candidates = inserted_links = 0
        for key, labels in sorted(groups.items()):
            brands = sorted({str(item["brand"]).strip() for item in labels if item["brand"]})
            brands = [brand for brand in brands if brand]
            first = labels[0]
            row = conn.execute(
                """INSERT INTO cfg.fda_product_selection
                       (product_key, generic_name, brand_name, active_ingredient,
                        strength, dosage_form, route, therapeutic_category,
                        product_type, selection_status, selection_reason, source_query)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, 'PAIN_FEVER', %s, 'CANDIDATE', %s, %s)
                   ON CONFLICT (product_key) DO NOTHING
                   RETURNING product_selection_sk""",
                (
                    first["product_key"], first["generic_name"], brands[0] if len(brands) == 1 else None,
                    first["active_ingredient"], first["strength"], first["dosage_form"],
                    first["route"], first["product_type"],
                    "Automated grouping of staged FDA labels by single active ingredient, strength, dosage form, and route; candidate requires review.",
                    SOURCE_QUERY,
                ),
            ).fetchone()
            if row:
                inserted_candidates += 1
            selection_sk = conn.execute(
                "SELECT product_selection_sk FROM cfg.fda_product_selection WHERE product_key = %s",
                (first["product_key"],),
            ).fetchone()[0]
            for label in labels:
                link = conn.execute(
                    """INSERT INTO cfg.fda_product_label_map
                           (product_selection_sk, fda_drug_label_sk, match_method, match_status, match_notes)
                       VALUES (%s, %s, 'INGREDIENT_STRENGTH', 'PENDING', %s)
                       ON CONFLICT (product_selection_sk, fda_drug_label_sk) DO NOTHING
                       RETURNING 1""",
                    (selection_sk, label["label_sk"], "Grouped from OpenFDA active ingredient text; verify product identity."),
                ).fetchone()
                inserted_links += bool(link)

        print(f"Candidate products inserted: {inserted_candidates}")
        print(f"Pending FDA label links inserted: {inserted_links}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="write candidate records and pending label links")
    args = parser.parse_args()
    seed(args.apply)


if __name__ == "__main__":
    main()
