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
