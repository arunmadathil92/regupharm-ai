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
