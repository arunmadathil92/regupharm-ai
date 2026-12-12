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


## 2026-11-16 - Git initialization

- Initialized local Git repository.
- Confirmed `main` as the current branch.
- Reviewed `.gitignore`.
- Verified documentation updater script.
- Confirmed dependency files are intentionally empty.
- First Git commit remains pending.

## 2026-11-16 - GitHub connection

- Connected local repository to GitHub origin.
- Authenticated Git operations using GitHub CLI.
- Pushed initial commit 8846479 to origin/main.
- Verified local branch tracks origin/main.
- Verified clean working tree.


## 2026-12-12 - RAG and product catalog status

- Updated project documentation to reflect the local PostgreSQL, FDA/DailyMed processing, product catalog, pgvector search and Ollama RAG workflow.
- Recorded the latest known RAG evaluation status: 8 cases reviewed; required phrase and citation checks passed, including no-evidence abstention.
- Deferred broader evaluation cases for other drugs and question types.
- Kept Airflow deferred until the manual ETL workflow is ready.
- No database changes, commits or pushes were made as part of this documentation update.
