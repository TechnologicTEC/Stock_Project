"""
The read-only production reader. Phase 0 reads a few small things from the
production database (stored results, bot tables, sizes). It must never write
there, never hold a transaction open, and never be handed the wrong database.
"""
from __future__ import annotations

import os

import pytest
from sqlalchemy import create_engine, text

from research.lab0 import prod_read

PG_URL = os.environ.get("TEST_POSTGRES_URL")


def _env_file(tmp_path, **values):
    path = tmp_path / ".env"
    path.write_text("".join(f"{k}={v}\n" for k, v in values.items()), encoding="utf-8")
    return path


# --- which database ---------------------------------------------------------

def test_the_owner_url_comes_from_admin_database_url(tmp_path, monkeypatch):
    monkeypatch.delenv("ADMIN_DATABASE_URL", raising=False)
    env = _env_file(tmp_path,
                    DATABASE_URL="postgresql://app:pw@db.example.test:6543/postgres",
                    ADMIN_DATABASE_URL="postgresql://owner:pw@db.example.test:5432/postgres")

    assert prod_read.admin_url(env) == "postgresql://owner:pw@db.example.test:5432/postgres"


def test_a_missing_admin_url_is_an_error_not_a_fallback_to_database_url(tmp_path, monkeypatch):
    """DATABASE_URL is the app's own connection (and, under the guard, the
    scratch file). Falling back to it would read the wrong database silently."""
    monkeypatch.delenv("ADMIN_DATABASE_URL", raising=False)
    monkeypatch.setenv("DATABASE_URL", "postgresql://app:pw@db.example.test:6543/postgres")
    env = _env_file(tmp_path, DATABASE_URL="postgresql://app:pw@db.example.test:6543/postgres")

    with pytest.raises(prod_read.ProdReadError):
        prod_read.admin_url(env)


def test_a_sqlite_admin_url_is_refused_without_echoing_it(tmp_path, monkeypatch):
    monkeypatch.delenv("ADMIN_DATABASE_URL", raising=False)
    env = _env_file(tmp_path, ADMIN_DATABASE_URL="sqlite:///C:/somewhere/private.db")

    with pytest.raises(prod_read.ProdReadError) as refused:
        prod_read.admin_url(env)

    assert "private.db" not in str(refused.value)


def test_reading_the_env_file_leaves_the_process_environment_alone(tmp_path, monkeypatch):
    """If this loaded .env into os.environ it would set DATABASE_URL ahead of
    the scratch guard, which is exactly the order the guard exists to prevent."""
    monkeypatch.delenv("ADMIN_DATABASE_URL", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("LAB0_PROBE_KEY", raising=False)
    env = _env_file(tmp_path,
                    DATABASE_URL="postgresql://app:pw@db.example.test:6543/postgres",
                    ADMIN_DATABASE_URL="postgresql://owner:pw@db.example.test:5432/postgres",
                    LAB0_PROBE_KEY="1")

    prod_read.admin_url(env)

    assert "DATABASE_URL" not in os.environ
    assert "ADMIN_DATABASE_URL" not in os.environ
    assert "LAB0_PROBE_KEY" not in os.environ


# --- which statements -------------------------------------------------------

@pytest.mark.parametrize("sql", [
    "select 1",
    "  SELECT cache_key, fetched_at FROM api_cache WHERE cache_key LIKE :pattern",
    "with latest as (select max(date) d from bot_equity_snapshots) select * from latest",
    "show transaction_read_only",
    "select pg_database_size(current_database())",
    # column names that merely contain a write keyword are still reads
    "select updated_at, created_at, deleted from bot_config",
])
def test_reads_are_allowed(sql):
    prod_read.assert_read_statement(sql)  # does not raise


@pytest.mark.parametrize("sql", [
    "delete from api_cache",
    "update bot_config set killed = true",
    "insert into api_cache values ('a', 'b', now())",
    "drop table api_cache",
    "truncate api_cache",
    "alter table api_cache add column x int",
    "create table scratch (x int)",
    "grant all on api_cache to public",
    "select 1; delete from api_cache",
    "with gone as (delete from api_cache returning *) select * from gone",
    "select * into copy_of_cache from api_cache",
    "",
])
def test_anything_that_could_write_is_refused_before_it_is_sent(sql):
    with pytest.raises(prod_read.ProdReadError):
        prod_read.assert_read_statement(sql)


def test_fetch_refuses_a_write_without_opening_a_connection():
    # An unroutable URL: reaching for the network would fail differently.
    with pytest.raises(prod_read.ProdReadError):
        prod_read.fetch("delete from api_cache",
                        url="postgresql://owner:pw@127.0.0.1:1/postgres")


# --- against a real Postgres (opt-in, like tests/test_app_role_postgres.py) --

needs_postgres = pytest.mark.skipif(
    not PG_URL, reason="set TEST_POSTGRES_URL to run the read-only connection tests")


@needs_postgres
def test_fetch_returns_rows_as_dicts_from_a_real_postgres():
    assert prod_read.fetch("select 1 as one, 'a' as letter", url=PG_URL) == [{"one": 1, "letter": "a"}]


@needs_postgres
def test_the_connection_is_read_only_at_the_database_not_just_by_the_statement_check():
    with prod_read.read_only(PG_URL) as conn:
        assert conn.execute(text("show transaction_read_only")).scalar() == "on"
        with pytest.raises(Exception) as refused:
            conn.execute(text("create temporary table lab0_probe (x int)"))
    assert "read-only" in str(refused.value).lower()


@needs_postgres
def test_no_connection_or_transaction_is_left_open_afterwards():
    marker = "lab0-prod-read-probe"
    prod_read.fetch("select 1", url=PG_URL, application_name=marker)

    watcher = create_engine(prod_read._with_driver(PG_URL))
    with watcher.connect() as conn:
        still_there = conn.execute(text(
            "select count(*) from pg_stat_activity where application_name = :m"), {"m": marker}).scalar()
    watcher.dispose()
    assert still_there == 0
