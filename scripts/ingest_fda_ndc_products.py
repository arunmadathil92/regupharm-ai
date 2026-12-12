"""Load FDA NDC product records for candidate and selected products."""

from __future__ import annotations

import argparse
import json
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from config.db_connection import get_connection


TARGET_DATABASE = "regupharm_ai"
API_URL = "https://api.fda.gov/drug/ndc.json"

FIND_NDCS_SQL = """
    SELECT DISTINCT trim(item.value) AS product_ndc
    FROM cfg.fda_product_selection AS p
    JOIN cfg.fda_product_label_map AS m
      ON m.product_selection_sk = p.product_selection_sk
    JOIN stg.stg_fda_drug_label AS f
      ON f.fda_drug_label_sk = m.fda_drug_label_sk
    CROSS JOIN LATERAL jsonb_array_elements_text(
        CASE
            WHEN jsonb_typeof(f.openfda_data->'product_ndc') = 'array'
            THEN f.openfda_data->'product_ndc'
            ELSE '[]'::jsonb
        END
    ) AS item(value)
    WHERE p.selection_status IN ('CANDIDATE', 'SELECTED')
      AND m.match_status IN ('PENDING', 'CONFIRMED')
      AND trim(item.value) <> ''
    ORDER BY product_ndc
"""

UPSERT_SQL = """
    INSERT INTO stg.stg_fda_ndc_product (
        product_ndc,
        generic_name,
        brand_name,
        labeler_name,
        active_ingredients,
        dosage_form,
        route,
        packaging,
        product_type,
        marketing_category,
        application_number,
        marketing_start_date,
        marketing_end_date,
        listing_expiration_date,
        spl_id,
        openfda_data,
        raw_payload,
        retrieved_at
    )
    VALUES (
        %s, %s, %s, %s,
        %s::jsonb, %s, %s::jsonb, %s::jsonb,
        %s, %s, %s, %s, %s, %s, %s,
        %s::jsonb, %s::jsonb, CURRENT_TIMESTAMP
    )
    ON CONFLICT (product_ndc) DO UPDATE SET
        generic_name = EXCLUDED.generic_name,
        brand_name = EXCLUDED.brand_name,
        labeler_name = EXCLUDED.labeler_name,
        active_ingredients = EXCLUDED.active_ingredients,
        dosage_form = EXCLUDED.dosage_form,
        route = EXCLUDED.route,
        packaging = EXCLUDED.packaging,
        product_type = EXCLUDED.product_type,
        marketing_category = EXCLUDED.marketing_category,
        application_number = EXCLUDED.application_number,
        marketing_start_date = EXCLUDED.marketing_start_date,
        marketing_end_date = EXCLUDED.marketing_end_date,
        listing_expiration_date = EXCLUDED.listing_expiration_date,
        spl_id = EXCLUDED.spl_id,
        openfda_data = EXCLUDED.openfda_data,
        raw_payload = EXCLUDED.raw_payload,
        retrieved_at = CURRENT_TIMESTAMP
"""


def json_text(value: object, default: object) -> str:
    """Serialize a value for insertion into a JSONB column."""
    return json.dumps(default if value is None else value)


def fetch_product(product_ndc: str) -> dict | None:
    """Fetch one exact product NDC record; return None if FDA has no record."""
    query = urlencode(
        {
            "search": f'product_ndc:"{product_ndc}"',
            "limit": "1",
        }
    )
    request = Request(
        f"{API_URL}?{query}",
        headers={"User-Agent": "ReguPharm-AI/1.0"},
    )

    try:
        with urlopen(request, timeout=30) as response:
            payload = json.load(response)
    except HTTPError as error:
        if error.code == 404:
            return None
        raise

    results = payload.get("results", [])
    if not results:
        return None

    product = results[0]
    # Guard against inserting a result that isn't the exact requested NDC.
    if product.get("product_ndc") != product_ndc:
        return None

    return product


def to_database_row(product: dict) -> tuple:
    """Map one FDA NDC API record to the staging table columns."""
    return (
        product["product_ndc"],
        product.get("generic_name"),
        product.get("brand_name"),
        product.get("labeler_name"),
        json_text(product.get("active_ingredients"), []),
        product.get("dosage_form"),
        json_text(product.get("route"), []),
        json_text(product.get("packaging"), []),
        product.get("product_type"),
        product.get("marketing_category"),
        product.get("application_number"),
        product.get("marketing_start_date"),
        product.get("marketing_end_date"),
        product.get("listing_expiration_date"),
        product.get("spl_id"),
        json_text(product.get("openfda"), {}),
        json_text(product, {}),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="upsert retrieved NDC products into the staging table",
    )
    args = parser.parse_args()

    with get_connection() as conn:
        database = conn.execute("SELECT current_database()").fetchone()[0]
        if database != TARGET_DATABASE:
            raise RuntimeError(
                f"Refusing to use database {database!r}; "
                f"expected {TARGET_DATABASE!r}."
            )
        ndcs = [row[0] for row in conn.execute(FIND_NDCS_SQL).fetchall()]

    print(f"Database: {TARGET_DATABASE}")
    print(f"Distinct product NDCs to look up: {len(ndcs)}")

    products: list[dict] = []
    not_found: list[str] = []

    for index, product_ndc in enumerate(ndcs, start=1):
        try:
            product = fetch_product(product_ndc)
        except Exception as error:
            raise RuntimeError(
                f"FDA lookup failed for NDC {product_ndc}: {error}"
            ) from error

        if product is None:
            not_found.append(product_ndc)
        else:
            products.append(product)

        if index < len(ndcs):
            time.sleep(0.3)

    print(f"FDA product records found: {len(products)}")
    print(f"NDCs not found in the FDA response: {len(not_found)}")
    if not_found:
        print("Unmatched NDCs:", ", ".join(not_found))

    if not args.apply:
        print("Preview only; no database rows were written. Add --apply to save.")
        return

    if not products:
        print("No product records to write.")
        return

    rows = [to_database_row(product) for product in products]
    with get_connection() as conn:
        database = conn.execute("SELECT current_database()").fetchone()[0]
        if database != TARGET_DATABASE:
            raise RuntimeError(
                f"Refusing to write to database {database!r}; "
                f"expected {TARGET_DATABASE!r}."
            )
        with conn.cursor() as cursor:
            cursor.executemany(UPSERT_SQL, rows)

    print(f"NDC product records inserted or updated: {len(rows)}")


if __name__ == "__main__":
    main()