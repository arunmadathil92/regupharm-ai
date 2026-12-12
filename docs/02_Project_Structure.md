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


## 7. Additional project files

| File | Purpose | Status |
|---|---|---|
| `scripts/update_documentation.py` | Updates project documentation | Created |

## 8. Git status

- Local Git repository initialized.
- Current branch: `main`.
- Initial commit: Pending.
- GitHub remote: Not configured.

## 9. Dependency files

`requirements.in` and `requirements.txt` exist and are intentionally
empty. Dependencies will be added after Python compatibility review.

## 10. GitHub repository

- Repository: https://github.com/arunmadathil92/regupharm-ai
- Remote name: origin
- Remote branch: main
- Local branch: main
- Upstream tracking: origin/main
- Initial commit: 8846479
- Push: Successful
- Working tree: Clean at verification
