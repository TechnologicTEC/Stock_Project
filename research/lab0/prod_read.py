"""
The read-only production reader.

Phase 0 reads a few small things from the production database: stored results,
bot tables, sizes. This is the only door to it from research code, and it is
built so that it cannot write and cannot hold a transaction open (an open
transaction blocks the owner's migrations):

- it connects with ADMIN_DATABASE_URL only, read straight from `.env` without
  loading the rest of the file into the process (that would set DATABASE_URL
  ahead of the scratch guard);
- it refuses, before sending, any statement that is not a single plain read;
- it makes the transaction READ ONLY at the database and checks that took,
  the same pattern as scripts/check_app_role.py;
- it rolls back, closes and disposes on the way out, every time.

It never touches `db.session`, so the app's own engine stays on the scratch file.
"""
from __future__ import annotations

import os
import re
from contextlib import contextmanager
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

_READ_STARTS = ("select", "with", "show")
_WRITE_WORDS = re.compile(
    r"\b(insert|update|delete|drop|truncate|alter|create|grant|revoke|into|copy|merge)\b",
    re.IGNORECASE)


class ProdReadError(RuntimeError):
    """A production read was refused or could not be made safely."""


def admin_url(env_file: Path = ENV_FILE) -> str:
    """The owner URL: ADMIN_DATABASE_URL from the environment, else from
    `env_file`. Never DATABASE_URL, and never anything but Postgres."""
    url = (os.environ.get("ADMIN_DATABASE_URL") or "").strip()
    if not url:
        from dotenv import dotenv_values  # reads the file; does not touch os.environ

        url = (dotenv_values(env_file).get("ADMIN_DATABASE_URL") or "").strip()
    if not url:
        raise ProdReadError(
            "ADMIN_DATABASE_URL is not set (environment or .env). Not falling back to "
            "DATABASE_URL: that is the app's own connection, not the one to read from.")
    if not url.startswith(("postgresql://", "postgres://", "postgresql+")):
        raise ProdReadError("ADMIN_DATABASE_URL is not a Postgres URL.")
    return url


def assert_read_statement(sql: str) -> None:
    """Raise ProdReadError unless `sql` is one plain read. A second line of
    defence: the READ ONLY transaction is the first."""
    statement = (sql or "").strip().rstrip(";").strip()
    if not statement:
        raise ProdReadError("Empty statement.")
    if ";" in statement:
        raise ProdReadError("One statement at a time.")
    if not statement.lower().startswith(_READ_STARTS):
        raise ProdReadError("Only SELECT, WITH and SHOW statements are sent to production.")
    found = _WRITE_WORDS.search(statement)
    if found:
        raise ProdReadError(
            f"Refusing a statement containing {found.group(1).upper()!r}. Pass values as "
            "parameters if that word is data.")


def _with_driver(url: str) -> str:
    """Name the driver we install (psycopg2), as db.session does."""
    for prefix in ("postgresql://", "postgres://"):
        if url.startswith(prefix):
            return "postgresql+psycopg2://" + url[len(prefix):]
    return url


@contextmanager
def read_only(url: str | None = None, application_name: str = "lab0-read-only"):
    """A connection whose transaction is READ ONLY, closed on exit."""
    from sqlalchemy import create_engine, text
    from sqlalchemy.pool import NullPool

    engine = create_engine(
        _with_driver(url or admin_url()), poolclass=NullPool,
        connect_args={"connect_timeout": 20, "application_name": application_name})
    try:
        conn = engine.connect()
        try:
            conn.execute(text("SET TRANSACTION READ ONLY"))
            state = conn.execute(text("SHOW transaction_read_only")).scalar()
            if state != "on":
                raise ProdReadError(f"The transaction is not read-only (reported {state!r}).")
            yield conn
        finally:
            conn.rollback()
            conn.close()
    finally:
        engine.dispose()


def fetch(sql: str, params: dict | None = None, *, url: str | None = None,
          application_name: str = "lab0-read-only") -> list[dict]:
    """Run one read and return its rows as dicts. Opens, reads, closes."""
    from sqlalchemy import text

    assert_read_statement(sql)
    with read_only(url, application_name) as conn:
        result = conn.execute(text(sql), params or {})
        return [dict(row) for row in result.mappings().all()]
