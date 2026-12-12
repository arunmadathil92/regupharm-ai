"""Create PostgreSQL connections from explicit ReguPharm environment settings."""

from __future__ import annotations

import os

import psycopg
from dotenv import load_dotenv


def get_connection() -> psycopg.Connection:
    """Open a PostgreSQL connection using REGUPHARM_DB_* environment variables.

    Required variables: REGUPHARM_DB_HOST, REGUPHARM_DB_NAME,
    REGUPHARM_DB_USER, and REGUPHARM_DB_PASSWORD.
    REGUPHARM_DB_PORT defaults to 5432.
    """
    load_dotenv()

    required = (
        "REGUPHARM_DB_HOST",
        "REGUPHARM_DB_NAME",
        "REGUPHARM_DB_USER",
        "REGUPHARM_DB_PASSWORD",
    )
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise RuntimeError(
            "Missing required database environment variables: " + ", ".join(missing)
        )

    dbname = os.environ["REGUPHARM_DB_NAME"]
    if dbname.casefold() == "reg_intel":
        raise RuntimeError(
            "Refusing to connect to reg_intel; choose the dedicated ReguPharm AI database."
        )

    try:
        port = int(os.getenv("REGUPHARM_DB_PORT", "5432"))
    except ValueError as exc:
        raise RuntimeError("REGUPHARM_DB_PORT must be an integer.") from exc

    return psycopg.connect(
        host=os.environ["REGUPHARM_DB_HOST"],
        port=port,
        dbname=dbname,
        user=os.environ["REGUPHARM_DB_USER"],
        password=os.environ["REGUPHARM_DB_PASSWORD"],
        connect_timeout=5,
    )
