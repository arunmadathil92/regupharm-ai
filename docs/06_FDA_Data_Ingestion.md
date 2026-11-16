# 06 - FDA Data Ingestion

## 1. Objective

Retrieve public FDA drug-label information and load it into a
traceable PostgreSQL staging process.

## 2. Initial source

openFDA Drug Label API.

API documentation and current endpoint behavior must be checked
against official openFDA documentation during implementation.

## 3. Planned ingestion flow

1. Configure the source endpoint and query parameters.
2. Request FDA records using pagination.
3. Handle HTTP errors, rate limits and retries.
4. Save original API responses under `data/fda/raw/`.
5. Parse and validate response metadata.
6. Load records into PostgreSQL staging.
7. Record batch status and counts.
8. Reconcile source and database counts.
9. Log failures without silently discarding records.

## 4. Data handling

Retain source identifiers and the original payload where appropriate.
Do not assume one FDA label record equals one unique marketed product.

Product identity and document identity must be modeled separately.

## 5. Initial development limits

Small configurable limits may be used during development to keep
tests manageable. Suggested initial test caps are up to 200 label
records and 100 unique products.

These are project testing choices, not FDA API limits. Increase
limits in controlled stages after validation.

## 6. Reliability requirements

- Pagination
- Rate-limit handling
- Timeouts
- Retry policy
- Idempotency
- Duplicate detection
- Incremental refresh
- Batch audit
- Error logging
- Source-to-target reconciliation

## 7. Planned staging data

Candidate table:

`stg.stg_fda_drug_label`

The final table design, JSONB structure, unique keys and load
functions remain pending.

## 8. Completion criteria

Ingestion is complete only when:
- Records are retrieved reliably.
- Raw responses are retained.
- Database rows are validated.
- Duplicate and retry behavior is tested.
- Counts reconcile.
- Failures are observable and recoverable.

## 9. Status

No FDA ingestion code or staging tables have been created yet.
