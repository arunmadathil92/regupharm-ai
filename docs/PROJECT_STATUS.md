# ReguPharm AI - Project Status

Last updated: 2026-11-16

## Project foundation

| Task | Status |
|---|---|
| Project name selected | Complete |
| Project root created | Complete |
| Initial directories created | Complete |
| Documentation files created | Complete |
| Documentation content prepared | Complete after updater verification |
| Git repository initialized | Pending |

## Environment

| Task | Status |
|---|---|
| Python 3.13.0 detected | Verified |
| Project Python version selected | Pending |
| PostgreSQL client 18.6 verified | Complete |
| PostgreSQL readiness verified | Complete |
| PostgreSQL server version verified | Pending |
| macOS version recorded | Pending |
| CPU architecture recorded | Pending |
| Git 2.52.0 detected | Verified |
| Homebrew 7.0.6 detected | Verified |
| Virtual environment created | Pending |

## Database

| Task | Status |
|---|---|
| Separate project database designed | Planned |
| `reg_intel_v2` created | Pending |
| `stg` schema created | Pending |
| FDA staging tables created | Pending |
| pgvector availability checked | Pending |

Existing `reg_intel` must not be modified.

## Implementation

| Task | Status |
|---|---|
| FDA ingestion | Not started |
| Document discovery/download | Not started |
| XML/PDF extraction | Not started |
| Structured restriction extraction | Not started |
| Embeddings and vector storage | Not started |
| RAG retrieval | Not started |
| AI integration | Not started |
| User interface | Not started |
| Automated tests | Not started |
| Deployment | Not started |

## Working method

Plan → Document → Execute → Verify → Update status → Proceed.

Never mark planned work as completed without evidence.


## Git and repository

- [x] Local Git repository initialized
- [x] Main branch verified
- [ ] First commit
- [ ] GitHub remote configuration
- [ ] Public repository review

## Documentation updater

- [x] scripts/update_documentation.py created
- [x] Documentation update executed
- [x] Documentation line counts verified

## Dependency files

- [x] requirements.in created
- [x] requirements.txt created
- [ ] Python version selected
- [ ] Dependencies selected and pinned

## GitHub and source control

- [x] Git repository initialized
- [x] Main branch created
- [x] Git identity configured
- [x] Initial commit created
- [x] GitHub authentication completed
- [x] Origin remote configured
- [x] Main branch pushed to GitHub
- [x] Upstream tracking configured
- [x] Clean working tree verified
- [ ] Repository visibility independently verified


## Current project status (2026-12-12)

This section supersedes earlier "not started" status entries above.

### Completed
- Local PostgreSQL database `regupharm_ai` is set up with staging, document, core, configuration and AI schemas.
- FDA label and NDC data are staged; canonical product catalog records have been promoted for acetaminophen and amoxicillin.
- DailyMed documents have been processed into searchable sections, chunks and pgvector embeddings. Last recorded totals: 400 XML documents, 6,234 sections, 11,125 chunks and 11,125 embeddings.
- Local Ollama RAG uses `embeddinggemma` for embeddings and `qwen3:1.7b` for answer generation.
- Hybrid retrieval, product catalog lookup, evidence-focused answers and source citations are implemented.
- The latest recorded RAG evaluation covered 8 cases. Required phrase and citation checks passed; the patient-specific blood-pressure question correctly abstained.

### Deferred / pending
- Broader evaluation cases for other drugs and question types are deferred for later.
- Airflow orchestration is deferred until the manual ETL pipeline is ready.
- Application API/UI and cloud deployment remain future work.
- Do not modify the separate `reg_intel` database.
- Do not commit or push project changes to GitHub.

Continue using: Plan → Document → Execute → Verify → Update status → Proceed.
