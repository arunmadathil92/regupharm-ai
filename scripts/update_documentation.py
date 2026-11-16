from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FILES = {
    "README.md": r"""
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
""",

    "docs/00_Development_Environment.md": r"""
# 00 - Development Environment

## 1. Purpose

Record the actual development environment so the project can be
reproduced on another Mac or deployment environment.

## 2. Verified project information

| Item | Result | Status |
|---|---|---|
| Project | ReguPharm AI | Confirmed |
| Project directory | `/Users/arsh/regupharm-ai` | Verified |
| Python command | `python3` | Verified |
| Python version | 3.13.0 | Verified |
| PostgreSQL client | 18.6 | Verified |
| PostgreSQL readiness | Accepting connections | Verified |
| PostgreSQL port | 5432 | Verified |
| PostgreSQL installation | `/Library/PostgreSQL/18` | Verified |
| Git | 2.52.0 | Verified |
| Homebrew | 7.0.6 | Verified |
| Project virtual environment | Not created | Pending |

## 3. PostgreSQL verification evidence

Command:

`/Library/PostgreSQL/18/bin/psql --version`

Observed:

`psql (PostgreSQL) 18.6`

Command:

`/Library/PostgreSQL/18/bin/pg_isready`

Observed:

`/tmp:5432 - accepting connections`

This confirms readiness at the time of the check. It does not establish
the exact server version or the identity of the database user.

## 4. Other detected installations

PostgreSQL 16 and PostgreSQL 18 application folders were observed
under `/Applications`. PostgreSQL 18 command-line executables were
found under `/Library/PostgreSQL/18/bin`.

Do not uninstall, upgrade or change either installation as part of
this project without a separately documented decision.

## 5. Pending environment checks

- macOS version
- CPU architecture (`arm64` or `x86_64`)
- Exact PostgreSQL server version
- PostgreSQL service configuration and connection user
- VS Code version
- DBeaver version
- Python versions available on the machine
- Whether PostgreSQL 18 has the required extensions available

## 6. Environment rules

- Do not change global Python installations unnecessarily.
- Use a project-specific virtual environment.
- Record exact versions after verification.
- Keep secrets in local environment configuration.
- Never commit `.env` or credentials.
- Do not modify the existing `reg_intel` database.

## 7. Reproducibility

All installation commands, version outputs, configuration names,
and validation results must be recorded in the relevant installation
and dependency documents.
""",

    "docs/01_Project_Overview.md": r"""
# 01 - Project Overview

## 1. Vision

ReguPharm AI is an independently developed pharmaceutical regulatory
intelligence assistant. It will use public regulatory information,
structured database retrieval and document-based evidence to answer
natural-language questions.

## 2. Example questions

- Give me available medicines for fever and identify any restrictions
  found in the available regulatory information.
- Give me the names of medicines that have restrictions.
- Find the relevant warnings and precautions for a selected medicine.
- Show the regulatory document and section supporting an answer.

These are intended use cases. They are not claims of existing
application functionality.

## 3. Initial scope

FDA is the first regulatory source.

The initial implementation will focus on:
- Drug-label data available through openFDA.
- Related Structured Product Label (SPL) documents where discoverable.
- Product and document identity matching.
- Structured extraction of warnings, contraindications and other
  relevant regulatory information.
- Evidence-based natural-language retrieval.

EMA may be considered after the FDA workflow is validated.

## 4. Functional principles

- Search structured records using validated database functions.
- Retrieve document evidence using controlled retrieval tools.
- Return only the information requested.
- Distinguish source facts from generated explanations.
- Include document identifiers and relevant source sections.
- Clearly report when evidence is missing or ambiguous.

## 5. Safety and limitations

This is a research and information-retrieval project, not a diagnostic
or prescribing system. It must not replace professional medical
judgment or official regulatory sources.

The application must not invent regulatory restrictions or infer
that a medicine is safe merely because no restriction was retrieved.

## 6. Independent development

The project must use independently written code, original schemas,
publicly accessible sources and independently designed workflows.
No former-employer confidential material, source code, internal
documents or proprietary data may be used.

## 7. Out of scope initially

- Complete EMA ingestion.
- Clinical diagnosis or treatment recommendations.
- Autonomous arbitrary SQL execution by an LLM.
- Unverified claims of regulatory completeness.
- Production deployment before testing and security review.
""",

    "docs/02_Project_Structure.md": r"""
# 02 - Project Structure

## 1. Verified root

`/Users/arsh/regupharm-ai`

The following directories and files were confirmed by the user's
`find ~/regupharm-ai -print | sort` output.

## 2. Directory inventory

| Path | Intended purpose | Status |
|---|---|---|
| `config/` | Application configuration | Created |
| `data/` | Local data root | Created |
| `data/fda/` | FDA source data | Created |
| `data/fda/raw/` | Raw API responses | Created |
| `data/fda/xml/` | Retrieved XML documents | Created |
| `data/fda/pdf/` | Retrieved PDF documents | Created |
| `data/fda/logs/` | Ingestion and processing logs | Created |
| `docs/` | Project documentation | Created |
| `scripts/` | Utility and ingestion scripts | Created |
| `sql/` | Database DDL and SQL functions | Created |
| `tests/` | Automated tests | Created |

## 3. Root files

| File | Intended purpose | Status |
|---|---|---|
| `.gitignore` | Exclude local and sensitive files | Created; content pending |
| `README.md` | Project introduction | Documented |
| `requirements.in` | Direct Python dependencies | Created; content pending |
| `requirements.txt` | Resolved dependency lock | Created; content pending |

## 4. Documentation inventory

| File | Purpose |
|---|---|
| `00_Development_Environment.md` | Verified environment |
| `01_Project_Overview.md` | Objectives and scope |
| `02_Project_Structure.md` | Folder and file inventory |
| `03_Requirements_and_Versions.md` | Requirements and versions |
| `04_Installation_Guide.md` | Installation procedure |
| `05_Database_Setup.md` | Database setup |
| `06_FDA_Data_Ingestion.md` | FDA ingestion |
| `07_Document_Processing.md` | XML/PDF processing |
| `08_RAG_Implementation.md` | Retrieval and embeddings |
| `09_AI_Application.md` | AI application |
| `10_Testing.md` | Test strategy |
| `11_Deployment.md` | Deployment |
| `CHANGELOG.md` | Change history |
| `DECISION_LOG.md` | Architecture decisions |
| `PROJECT_STATUS.md` | Progress tracker |
| `TROUBLESHOOTING.md` | Issues and resolutions |

## 5. Planned future directories

These are proposals, not created directories:

- `src/` - application Python package
- `src/ingestion/` - FDA and document ingestion
- `src/database/` - database access
- `src/documents/` - extraction and parsing
- `src/retrieval/` - search and retrieval
- `src/ai/` - model and agent integration
- `src/ui/` - user interface
- `config/prompts/` - versioned application prompts

Create these only when their purpose and design are documented.

## 6. Data and Git policy

Downloaded regulatory source data, generated documents, logs,
credentials and local environment files must be reviewed before
being committed. Large or reproducible data files should normally
remain outside Git.
""",

    "docs/03_Requirements_and_Versions.md": r"""
# 03 - Requirements and Versions

## 1. Purpose

Track required software, tested versions, installation methods and
compatibility decisions.

A proposed version is not a tested version.

## 2. Current version matrix

| Component | Detected / selected | Status |
|---|---|---|
| macOS | Not yet recorded | Pending |
| CPU architecture | Not yet recorded | Pending |
| Python | 3.13.0 detected | Compatibility review pending |
| PostgreSQL client | 18.6 | Verified |
| PostgreSQL server | Not yet queried | Pending |
| Git | 2.52.0 | Verified |
| Homebrew | 7.0.6 | Verified |
| pgvector | Not installed/verified | Pending |
| VS Code | Version not recorded | Pending |
| DBeaver | Version not recorded | Pending |

## 3. Planned Python dependencies

The following are candidates only. Do not install until compatibility
and version selection have been documented.

| Package | Purpose |
|---|---|
| requests | HTTP/API requests |
| psycopg | PostgreSQL connectivity |
| python-dotenv | Local environment configuration |
| pydantic | Data validation |
| pymupdf | PDF text extraction |
| langchain | LLM and retrieval integrations |
| langchain-openai | OpenAI integration |
| langgraph | Stateful workflows, if needed |
| streamlit | Web application interface |
| pytest | Automated testing |

Additional packages may be added only when required.

## 4. Python version policy

Python 3.13.0 is currently detected on the Mac. The project version
has not yet been selected.

Before selection:
1. Check compatibility of the chosen database, AI and document
   processing packages.
2. Select a supported Python release.
3. Record the exact version.
4. Create a project virtual environment.
5. Verify the interpreter used by VS Code and Terminal.

Do not downgrade or replace the global Python installation.

## 5. Dependency management

- `requirements.in` will contain intentional direct dependencies.
- `requirements.txt` will contain resolved, pinned versions.
- Record the Python version used to generate the lock file.
- Record installation and verification commands.
- Re-test after dependency upgrades.

A `pyproject.toml` may be introduced when packaging and tooling
decisions are made.

## 6. Deployment requirements

The deployment environment must record:
- Python runtime version
- PostgreSQL version and extension requirements
- Dependency lock file
- Environment variable names
- Storage requirements
- API access requirements
- Startup command
- Health-check procedure
- Migration procedure
- Backup and recovery procedure

## 7. Cost considerations

ChatGPT subscription access does not include OpenAI API usage credits.
API use may incur separate charges. Record model, embedding model,
token usage and estimated operating cost before enabling paid calls.
""",

    "docs/04_Installation_Guide.md": r"""
# 04 - Installation Guide

## 1. Current status

The project directories and documentation files have been created.
No project Python dependencies have been installed as part of this
initialization.

## 2. Installation principles

- Do not install duplicate PostgreSQL instances.
- Do not change global Python installations unnecessarily.
- Prefer a project-specific Python virtual environment.
- Pin and document dependencies.
- Verify each installation before proceeding.

## 3. Pending preparation

Before Python setup:
1. Record macOS version and CPU architecture.
2. Review Python package compatibility.
3. Select the project Python version.
4. Confirm the intended PostgreSQL server and connection.

## 4. Planned Python setup

After the Python version is approved, create a virtual environment
inside the project, for example:

`python3 -m venv .venv`

Activate it:

`source .venv/bin/activate`

Verify:

`python --version`

The command above is an example. Use the selected interpreter
explicitly if multiple Python versions are installed.

## 5. Dependency installation

After `requirements.in` is finalized and the lock file is generated:

`python -m pip install --upgrade pip`

`python -m pip install -r requirements.txt`

Verify installed packages:

`python -m pip list`

Do not run these installation commands until the dependency list
and Python version have been approved.

## 6. Environment variables

A local `.env` file may later contain:
- Database connection settings
- OpenAI API key
- Optional service configuration

Never commit `.env`. Provide `.env.example` containing placeholder
names only, without real credentials.

## 7. Installation record

For every installation, record:
- Date
- Command
- Package and exact version
- Installation source
- Result
- Validation output
- Any issue and resolution

## 8. Status

Python version selection, virtual environment creation and package
installation are pending.
""",

    "docs/05_Database_Setup.md": r"""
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
""",

    "docs/06_FDA_Data_Ingestion.md": r"""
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
""",

    "docs/07_Document_Processing.md": r"""
# 07 - Document Processing

## 1. Objective

Discover, download, identify and extract regulatory document content
associated with FDA drug-label records.

## 2. Candidate document source

DailyMed provides Structured Product Label (SPL) information.
Its current API and download behavior must be verified against
official DailyMed documentation during implementation.

## 3. Candidate API patterns

SPL search:

`https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json?drug_name=acetaminophen&pagesize=5`

SPL XML:

`https://dailymed.nlm.nih.gov/dailymed/services/v2/spls/{SET_ID}.xml`

PDF download:

`https://dailymed.nlm.nih.gov/dailymed/downloadpdffile.cfm?setId={SET_ID}`

These are implementation references, not proof that a document
exists for every FDA record. Verify current API behavior before use.

## 4. Product-document matching

- Use available SPL set identifiers where present.
- Do not blindly select the first search result.
- Validate product name, labeler, strength, dosage form and other
  available identifying attributes.
- Preserve one-to-many product/document relationships.
- Record match method and confidence.
- Send ambiguous matches for review.

## 5. Local storage

| Directory | Intended content |
|---|---|
| `data/fda/xml/` | Retrieved SPL XML |
| `data/fda/pdf/` | Retrieved PDF documents |
| `data/fda/logs/` | Download and extraction logs |

PostgreSQL should retain document metadata, identifiers, processing
status and local paths rather than unnecessarily duplicating files.

## 6. Extraction requirements

- XML parsing
- PDF text extraction
- Section identification
- Text normalization
- Language detection where needed
- Extraction error handling
- Source-page or section references
- Document version and update tracking

## 7. Relevant regulatory sections

Potential sections include:
- Boxed warning
- Indications and usage
- Contraindications
- Warnings and precautions
- Adverse reactions
- Drug interactions
- Use in specific populations

Section names and availability vary by document.

## 8. Missing documents

Not every FDA record will have a matching SPL identifier or
downloadable document. Record unavailable, missing and ambiguous
cases explicitly. Do not silently discard them.

## 9. Status

No document discovery, download or extraction implementation has
been created yet.
""",

    "docs/08_RAG_Implementation.md": r"""
# 08 - RAG Implementation

## 1. Objective

Build retrieval-augmented generation over processed regulatory
documents, with source-grounded evidence.

## 2. Planned flow

Document
→ extraction
→ section-aware cleaning
→ chunking
→ embeddings
→ vector storage
→ similarity retrieval
→ evidence validation
→ answer generation

## 3. Embeddings

`text-embedding-3-small` is a candidate embedding model.
The final model, dimensions, cost and compatibility must be reviewed
and recorded before implementation.

## 4. Vector storage

PostgreSQL with pgvector is the planned initial vector store.
Extension availability, index strategy and performance must be
tested on the selected server.

## 5. Chunk metadata

Each chunk should retain enough information to identify:
- Source document
- SPL set identifier, where available
- Product mapping
- Document version/date
- Section name
- Page or source location where available
- Chunk sequence
- Extraction version

## 6. Structured retrieval and RAG

Structured product and regulatory queries should use validated
database functions and parameterized SQL.

RAG should retrieve relevant document passages. The application
should combine structured facts and document evidence where
appropriate.

## 7. Restriction extraction

A planned enhancement is to identify regulatory restriction-related
content during document processing and store normalized findings
with document and section references.

Candidate categories include contraindications, warnings,
precautions and other explicitly supported restrictions.

Do not treat a generated classification as authoritative without
source evidence and validation.

## 8. Grounding and evaluation

- Provide source document references.
- Preserve relevant section context.
- Avoid unsupported conclusions.
- Report missing evidence.
- Evaluate retrieval precision and recall.
- Test ambiguous and contradictory source cases.

## 9. Status

No embeddings, vector tables, retrieval pipeline or RAG workflow
have been implemented yet.
""",

    "docs/09_AI_Application.md": r"""
# 09 - AI Application

## 1. Objective

Provide a natural-language interface to structured FDA information
and retrieved regulatory document evidence.

## 2. Initial model provider

OpenAI API is the initial candidate provider.

Important: ChatGPT subscription access is separate from API billing.
API requests may incur additional charges. Do not assume API access
or credits are included with a ChatGPT plan.

## 3. Planned architecture

User question
→ intent and query interpretation
→ validated search plan
→ structured database tools and/or document retriever
→ evidence assembly
→ response generation
→ answer and source references

## 4. Safe database access

The language model must not execute arbitrary generated SQL.

Instead:
- Define approved query functions.
- Use parameterized SQL.
- Validate input values and filters.
- Restrict database permissions.
- Return only necessary data.
- Log query execution and failures.

## 5. LangChain and LangGraph

LangChain is a candidate for model, prompt, tool and retriever
integrations.

Begin with a simple controlled retrieval workflow. Introduce
LangGraph later if conditional, stateful, multi-step execution,
retries or validation workflows justify the added complexity.

## 6. User experience

Answers should adapt to the question. If the user asks for medicine
names only, do not return unnecessary long explanations.

When evidence is requested, show document identifiers and relevant
sections.

## 7. Interface

Streamlit is a candidate for the initial user interface.
The framework and deployment approach remain subject to review.

## 8. Failure handling

The application should handle:
- No matching records
- Missing documents
- Ambiguous product identity
- Conflicting evidence
- API failure
- Database failure
- Model timeout
- Invalid user filters

## 9. Status

No AI model integration, agent workflow or UI has been implemented.
""",

    "docs/10_Testing.md": r"""
# 10 - Testing

## 1. Objective

Validate correctness, reliability, security and reproducibility
before deployment.

## 2. Planned test levels

| Test type | Purpose |
|---|---|
| Unit | Test individual parsing and validation functions |
| Integration | Test API, database and document workflows |
| Data quality | Validate keys, counts and relationships |
| Regression | Detect previously fixed defects |
| Retrieval | Evaluate relevant document retrieval |
| Answer quality | Evaluate evidence-grounded answers |
| Security | Check secrets, permissions and input validation |
| Deployment | Verify startup, health and recovery |

## 3. FDA ingestion tests

- API response parsing
- Pagination
- HTTP errors and retry behavior
- Duplicate records
- Idempotent re-runs
- Null and malformed fields
- Source-to-target counts

## 4. Document tests

- SPL matching
- Incorrect or ambiguous matches
- XML parsing
- PDF extraction
- Missing documents
- Empty or corrupt files
- Section extraction
- Document version changes

## 5. Database tests

- Constraints and indexes
- Referential integrity
- Safe parameterized queries
- Permissions
- Batch audit
- Transaction rollback behavior

## 6. RAG and AI tests

- Relevant passage retrieval
- Correct product association
- Citation accuracy
- Unsupported-answer detection
- Conflicting evidence
- No-evidence responses
- Output relevance to the question

## 7. Test records

For each test, record:
- Test ID and objective
- Input and setup
- Expected result
- Actual result
- Pass/fail
- Defect reference
- Resolution and retest

## 8. Status

No automated tests have been implemented or executed yet.
""",

    "docs/11_Deployment.md": r"""
# 11 - Deployment

## 1. Objective

Deploy a reproducible public demonstration after local development,
testing, security review and IP review.

## 2. Candidate hosting

- GitHub: source control and public repository, after review.
- Streamlit Community Cloud: candidate application hosting.
- Supabase PostgreSQL with pgvector: possible hosted database.

Provider features, free-tier quotas, storage, pausing behavior,
network access and current pricing must be verified at deployment
time. Free-tier availability is not guaranteed.

## 3. Local versus cloud data

The complete development dataset and downloaded documents should
remain local unless there is a clear deployment requirement.

The public demonstration may use a small, selected dataset and
limited document chunks.

## 4. Required deployment records

- Python runtime version
- Dependency lock file
- Database version
- PostgreSQL extensions
- Schema migrations
- Environment variable names
- Secret configuration procedure
- Storage paths and permissions
- Build and startup commands
- Health checks
- Logging and monitoring
- Backup and recovery
- Rollback procedure

## 5. Security

- Never commit API keys or passwords.
- Never publish `.env`.
- Use least-privilege database roles.
- Validate user inputs.
- Do not expose arbitrary SQL execution.
- Review repository history for accidentally committed secrets.
- Do not publish private or restricted documents.

## 6. GitHub publication

The repository is intended to become public, but should remain
private during development until:
- IP and employment obligations have been reviewed.
- Source code has been checked for proprietary material.
- Secrets and local data have been excluded.
- Documentation and licensing have been reviewed.
- Dependencies and licenses have been checked.

## 7. IP and independent implementation

Use public regulatory sources and independently written code.
Do not use former-employer source code, internal documents,
specifications, database scripts, screenshots, datasets or secrets.

A distinct product name or user interface alone does not establish
legal clearance. Review applicable employment and IP obligations
before publication.

## 8. Deployment status

No cloud service has been configured and no deployment has occurred.
""",

    "docs/DECISION_LOG.md": r"""
# Architecture Decision Log

Decisions are recorded with status. Proposed decisions must not be
treated as implemented functionality.

## DEC-001 - Independent project
Decision: Develop ReguPharm AI independently using public regulatory
sources and original implementation.
Status: Confirmed.

## DEC-002 - Project name
Decision: ReguPharm AI.
Repository directory: `regupharm-ai`.
Status: Confirmed; trademark/domain clearance not yet checked.

## DEC-003 - Initial regulatory scope
Decision: FDA first. EMA may be considered later.
Status: Confirmed.

## DEC-004 - Database isolation
Decision: Use a separate project database named `reg_intel_v2`.
Existing `reg_intel` must remain untouched.
Status: Planned; database not created.

## DEC-005 - Local document storage
Decision: Store downloaded XML and PDF files locally during
development; store metadata and paths in PostgreSQL.
Status: Planned.

## DEC-006 - Structured retrieval safety
Decision: Use approved parameterized database functions. Do not allow
the LLM to execute arbitrary SQL.
Status: Architectural decision.

## DEC-007 - RAG
Decision: Use PostgreSQL with pgvector as the initial vector-store
candidate.
Status: Pending compatibility verification.

## DEC-008 - AI provider
Decision: OpenAI API is the initial candidate.
API billing is separate from ChatGPT subscription access.
Status: Planned.

## DEC-009 - Orchestration
Decision: Start with simple LangChain integrations; introduce
LangGraph when multi-step stateful workflows are needed.
Status: Planned.

## DEC-010 - Deployment
Decision: Public GitHub and suitable free-tier hosting are targets,
subject to security and IP review.
Status: Planned.

## DEC-011 - Documentation
Decision: Document planned and completed folders, dependencies,
versions, commands, configurations, tests, issues and deployment.
Status: Confirmed.
""",

    "docs/CHANGELOG.md": r"""
# Changelog

## 2026-11-16 - Initial project foundation

- Confirmed project name ReguPharm AI.
- Confirmed project root `/Users/arsh/regupharm-ai`.
- Created initial directory structure.
- Created 17 documentation files.
- Detected Python 3.13.0.
- Verified PostgreSQL client 18.6.
- Verified PostgreSQL readiness on port 5432.
- Detected Git 2.52.0.
- Detected Homebrew 7.0.6.
- Added project overview and proposed architecture.
- Added requirements, installation and deployment documentation.
- Recorded that existing database `reg_intel` must remain untouched.
- Recorded implementation and environment items still pending.

This entry records project setup and documentation only. It does
not indicate that database, ingestion, RAG or AI implementation
has been completed.
""",

    "docs/PROJECT_STATUS.md": r"""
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
""",

    "docs/TROUBLESHOOTING.md": r"""
# Troubleshooting

## General rule

Record the command, full error, environment, cause, resolution and
verification result for each issue. Do not guess at a fix that may
change system-wide configuration.

## PostgreSQL client not found on PATH

Observed earlier:
`zsh: command not found: psql`

The PostgreSQL 18 client was found at:
`/Library/PostgreSQL/18/bin/psql`

Verified command:
`/Library/PostgreSQL/18/bin/psql --version`

Result:
`psql (PostgreSQL) 18.6`

PATH configuration remains pending. The absolute path can be used
until a documented PATH decision is made.

## PostgreSQL readiness

Command:
`/Library/PostgreSQL/18/bin/pg_isready`

Observed:
`/tmp:5432 - accepting connections`

This verifies server readiness at the time of the check. It does
not identify the exact server version or connected database.

## Multiple PostgreSQL installations

PostgreSQL 16 and 18 application folders were observed.
Do not uninstall or modify either installation without first
identifying service usage, data directories and dependencies.

## Python version

Python 3.13.0 was detected. Package compatibility has not yet been
assessed. Do not install the full dependency set until a project
Python version has been selected.

## Project files

If a documentation update reports that a file already contains
content, inspect and preserve that content before attempting another
update. Do not force overwrite without review.

## Issue log template

- Date:
- Component:
- Command/action:
- Expected result:
- Actual result:
- Error:
- Root cause:
- Resolution:
- Verification:
- Status:
"""
}

def main():
    missing = []
    nonempty = []

    for relative_path in FILES:
        path = ROOT / relative_path
        if not path.exists():
            missing.append(relative_path)
        elif path.read_text(encoding="utf-8").strip():
            nonempty.append(relative_path)

    if missing:
        raise SystemExit(
            "Stopped: expected files are missing:\n" + "\n".join(missing)
        )

    if nonempty:
        raise SystemExit(
            "Stopped to protect existing content. These files are not empty:\n"
            + "\n".join(nonempty)
            + "\nReview them before updating."
        )

    for relative_path, content in FILES.items():
        path = ROOT / relative_path
        path.write_text(content.strip() + "\n", encoding="utf-8")
        print(f"Updated: {relative_path}")

    gitignore = ROOT / ".gitignore"
    if gitignore.read_text(encoding="utf-8").strip():
        print("Preserved existing .gitignore content.")
    else:
        gitignore.write_text(
            "\n".join([
                "# Python",
                ".venv/",
                "__pycache__/",
                "*.py[cod]",
                ".pytest_cache/",
                "",
                "# Secrets and local configuration",
                ".env",
                ".env.*",
                "!.env.example",
                "",
                "# Local data and generated files",
                "data/fda/raw/",
                "data/fda/xml/",
                "data/fda/pdf/",
                "data/fda/logs/",
                "*.log",
                "",
                "# Editors and operating system",
                ".DS_Store",
                ".vscode/",
                "",
            ]),
            encoding="utf-8"
        )
        print("Updated: .gitignore")

    print(f"\nCompleted. Updated {len(FILES)} documentation files.")
    print("No packages, databases or system settings were changed.")

if __name__ == "__main__":
    main()
