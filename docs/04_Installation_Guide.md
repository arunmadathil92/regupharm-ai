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
