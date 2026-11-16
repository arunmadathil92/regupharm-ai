# ReguPharm AI

An independent AI-powered pharmaceutical regulatory intelligence
application, initially focused on publicly available FDA data.

## Project objectives

- Ingest publicly available FDA drug-label information.
- Discover and retrieve related regulatory documents.
- Store structured information in PostgreSQL.
- Extract and organize evidence from XML and PDF documents.
- Provide natural-language search over structured data and documents.
- Return answers supported by identifiable source evidence.

## Initial scope

FDA first. EMA integration is a possible future extension, not part
of the initial implementation.

## Planned architecture

openFDA API
→ Python ingestion
→ PostgreSQL staging and structured data
→ DailyMed document discovery
→ Local XML/PDF storage
→ Text extraction and processing
→ Document chunking and embeddings
→ PostgreSQL with pgvector
→ Retrieval and language-model tools
→ Application interface

This is the target architecture, not a statement that these
components have already been implemented.

## Technology choices

| Component | Current decision |
|---|---|
| Language | Python; project version pending |
| Database | PostgreSQL 18 installation |
| FDA source | openFDA |
| Document source | DailyMed, where applicable |
| Vector search | pgvector, planned |
| AI integration | OpenAI API, planned |
| Orchestration | LangChain initially; LangGraph later if needed |
| Interface | Streamlit candidate |
| Source control | Git |
| Deployment | Public GitHub and suitable free-tier hosting, planned |

Exact dependency versions will be selected, tested and recorded before
installation.

## Project structure

See `docs/02_Project_Structure.md`.

## Environment setup

See:
- `docs/00_Development_Environment.md`
- `docs/03_Requirements_and_Versions.md`
- `docs/04_Installation_Guide.md`

## Database safety

The existing database named `reg_intel` is outside this project and
must not be modified. A separate database named `reg_intel_v2` is
planned, subject to verification and explicit creation.

## Development principles

1. Plan and document before implementation.
2. Make one controlled change at a time.
3. Execute commands locally and record actual results.
4. Validate expected versus actual behavior.
5. Record exact tested software and dependency versions.
6. Never commit credentials, API keys or private data.
7. Do not use former-employer proprietary code, documents or data.
8. Do not claim a component is complete until it has been tested.

## Current status

The initial project directory and documentation files have been
created and verified. Database application development has not begun.

See `docs/PROJECT_STATUS.md`.
