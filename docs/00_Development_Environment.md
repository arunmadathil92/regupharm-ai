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
