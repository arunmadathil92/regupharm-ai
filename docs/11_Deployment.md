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
