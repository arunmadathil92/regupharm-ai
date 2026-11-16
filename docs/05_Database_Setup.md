# 05 - Database Setup

## 1. Existing environment

PostgreSQL 18 client version 18.6 is installed at:

`/Library/PostgreSQL/18/bin/psql`

The readiness check reported:

`/tmp:5432 - accepting connections`

The exact server version, connection user and database list have
not yet been verified.

## 2. Critical database safety rule

The existing database `reg_intel` must remain untouched.

Do not drop, truncate, alter, rename or otherwise modify it.
Do not use it for ReguPharm AI development.

## 3. Planned project database

Proposed separate database:

`reg_intel_v2`

This database has not been created. Before creation:
- Verify server version.
- Verify connection identity.
- Check whether the proposed database name already exists.
- Confirm that the connection is to the intended PostgreSQL 18 server.
- Back up or otherwise protect unrelated databases as appropriate.

Database creation must be a separate, documented action.

## 4. Proposed schemas

| Schema | Intended purpose |
|---|---|
| `stg` | Raw/staging FDA records |
| `trf` | Transformation and normalized intermediate data |
| `cfg` | Reference/configuration data |
| `doc` | Document metadata and mappings |
| `rag` | Chunks, embeddings and retrieval metadata |
| `audit` | Batch, execution and data-quality audit |

These are proposed schemas, not created objects.

## 5. Proposed initial staging tables

- `stg.stg_fda_drug_label`
- `stg.stg_fda_drug_product`
- `stg.stg_fda_documents`

Final DDL and keys must be designed before execution.

## 6. Data engineering requirements

- Batch/run identifiers
- Source record identifiers
- Ingestion timestamps
- Idempotent loads
- Retry and error handling
- Incremental refresh strategy
- Source payload retention
- Data-quality checks
- Reconciliation counts
- Referential integrity

## 7. Vector extension

pgvector is planned for embedding storage and similarity search.
Its availability and compatibility with the selected PostgreSQL
server must be verified before installation or activation.

## 8. Database validation

Future validation should include:
- Server version
- Connection and role
- Database existence
- Schema existence
- Extension availability
- Table definitions
- Constraints and indexes
- Read/write tests

No database or schema has been created for this project yet.
