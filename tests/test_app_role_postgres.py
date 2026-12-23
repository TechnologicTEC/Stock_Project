"""
The least-privilege role (`copilot_app`) against a REAL Postgres.

Row-Level Security only exists on Postgres, so SQLite can't show whether the app
and the jobs still work once they stop connecting as `postgres` (which bypasses
RLS). This builds the production schema the way production got it (Alembic
migrations, init_db as the owner, RLS on every table as Supabase does, then
scripts/setup_app_role.py), seeds two users as the owner, and then runs the
app's and the jobs' own database code as `copilot_app`.

Opt-in: set TEST_POSTGRES_URL to a superuser URL on a scratch server, e.g.
    TEST_POSTGRES_URL=postgresql://postgres@/postgres?host=/var/tmp/pgtest&port=5433
It creates and drops its own database there. Without it the module is skipped,
so the normal suite still needs no database.
"""
from __future__ import annotations

import importlib.util
import os
import pathlib
import uuid
from datetime import date

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from db import session as db_session

PG_URL = os.environ.get("TEST_POSTGRES_URL")
pytestmark = pytest.mark.skipif(not PG_URL, reason="set TEST_POSTGRES_URL to run the Postgres role tests")

ROOT = pathlib.Path(__file__).resolve().parents[1]
ROLE = "copilot_app"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def pg_db():
    """A fresh database built like production. Yields (owner_url, app_url)."""
    base = make_url(db_session._name_the_postgres_driver(PG_URL))
    name = f"copilot_test_{uuid.uuid4().hex[:8]}"
    server = create_engine(base, isolation_level="AUTOCOMMIT")
    with server.connect() as c:
        c.execute(text(f'CREATE DATABASE "{name}"'))
        for role in ("anon", "authenticated"):  # Supabase's API roles
            c.execute(text(f"DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '{role}') "
                           f"THEN CREATE ROLE {role} NOLOGIN; END IF; END $$;"))
    owner_url = base.set(database=name).render_as_string(hide_password=False)
    app_url = base.set(database=name, username=ROLE, password="test-only").render_as_string(hide_password=False)

    saved = {k: os.environ.get(k) for k in ("ADMIN_DATABASE_URL", "DATABASE_URL", "APP_DB_PASSWORD")}
    os.environ.update(ADMIN_DATABASE_URL=owner_url, DATABASE_URL=owner_url, APP_DB_PASSWORD="test-only")
    try:
        from alembic import command
        from alembic.config import Config
        # No ini file: alembic.ini's logging section would run fileConfig, which
        # disables every logger already made and breaks later tests that read logs.
        cfg = Config()
        cfg.set_main_option("script_location", str(ROOT / "alembic"))
        command.upgrade(cfg, "head")

        db_session.configure(owner_url)
        db_session.init_db()  # RLS + per-user policies, applied by the owner as in production
        owner = db_session.get_engine()
        with owner.begin() as c:  # Supabase turns RLS on for every new public table
            for (t,) in c.execute(text("select tablename from pg_tables where schemaname = 'public'")).all():
                c.execute(text(f'ALTER TABLE "{t}" ENABLE ROW LEVEL SECURITY'))

        _load("setup_app_role_mod", "scripts/setup_app_role.py").main()

        # Two real users with their own rows, written as the owner.
        from engine import auth, portfolio, watchlist
        for email, held, watched in (("alice@example.com", "AAPL", "NVDA"),
                                     ("bob@example.com", "KO", "TSLA")):
            with db_session.using_user(auth.ensure_user(email, "friend")):
                portfolio.add_holding(held, 1, 100.0, date(2024, 1, 2))
                watchlist.add_to_watchlist(watched)
        yield owner_url, app_url
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        db_session.configure("sqlite:///:memory:")
        with server.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        server.dispose()


@pytest.fixture
def as_app(pg_db, monkeypatch):
    """Point the app at the database as copilot_app, exactly as DATABASE_URL would."""
    _, app_url = pg_db
    monkeypatch.setenv("DATABASE_URL", app_url)
    db_session.configure(app_url)
    db_session.init_db()
    yield
    db_session.configure("sqlite:///:memory:")


def test_the_app_really_connects_as_the_confined_role(as_app):
    with db_session.get_engine().connect() as c:
        who, bypass = c.execute(text(
            "select current_user, rolbypassrls from pg_roles where rolname = current_user")).one()
    assert (who, bypass) == (ROLE, False)


def test_rls_confines_the_app_to_the_current_user(as_app):
    from engine import auth, portfolio
    alice = auth.ensure_user("alice@example.com", "friend")
    with db_session.using_user(alice):
        assert [h["ticker"] for h in portfolio.list_holdings()] == ["AAPL"]
    # A raw query skips the ORM's own filter; RLS still holds it to the current user.
    with db_session.using_user(alice), db_session.get_session() as s:
        assert {r[0] for r in s.execute(text("select ticker from holdings")).all()} == {"AAPL"}


def test_warm_cache_still_finds_every_users_tickers(as_app):
    """warm_cache read `SELECT ticker FROM holdings UNION ... watchlist` and relied
    on BYPASSRLS to see every user's rows. As copilot_app that query silently
    returns nothing, and the nightly job would warm no user's tickers."""
    warm_cache = _load("warm_cache_pg", "scripts/warm_cache.py")
    assert warm_cache.all_tickers() == ["AAPL", "KO", "NVDA", "TSLA"]


def test_the_jobs_shared_tables_work_as_the_role(as_app):
    """The tables the five jobs write: caches, leaderboard, bot journal, creators."""
    from engine import cache, creator_signals, screener
    from engine.bot import journal

    assert cache.get_or_fetch("role-test:key", 60, lambda: {"a": 1}) == {"a": 1}
    assert cache.save_price_bars("AAPL", "alpaca", [{"date": date(2026, 11, 2), "open": 1, "high": 1,
                                                     "low": 1, "close": 1, "volume": 1}]) == 1
    screener.save_leaderboard({"universe": "sp500", "rows": [], "as_of": "2026-11-27"})
    assert screener.load_leaderboard("sp500") is not None
    journal.upsert_config("role_test", enabled=False)
    journal.record(run_id=journal.new_run_id(), strategy="role_test", action="buy", reason="test",
                   status="submitted", ticker="AAPL", order_id="role-test-1", notional=10.0)
    assert len(journal.recent_decisions("role_test")) == 1
    assert creator_signals.seed_default_creators() >= 0
    assert creator_signals.list_creators()


def test_the_role_cannot_change_the_schema(as_app):
    from sqlalchemy.exc import ProgrammingError
    with pytest.raises(ProgrammingError), db_session.get_engine().begin() as c:
        c.execute(text("ALTER TABLE holdings ADD COLUMN should_fail integer"))


def test_jobs_report_which_role_they_connected_as(as_app):
    assert db_session.describe_connection() == f"Postgres as {ROLE} (row-level security applies)"


# --------------------------------------------------------------------------
# scripts/check_app_role.py — the read-only check the owner runs on production.
# --------------------------------------------------------------------------

@pytest.fixture
def owner_conn(pg_db):
    owner_url, _ = pg_db
    engine = create_engine(db_session._name_the_postgres_driver(owner_url))
    conn = engine.connect()
    yield conn
    conn.rollback()
    conn.close()
    engine.dispose()


def test_check_finds_nothing_wrong_on_a_correctly_set_up_database(owner_conn):
    check = _load("check_app_role_mod", "scripts/check_app_role.py")
    lines, problems = check.audit(owner_conn)
    assert problems == [], problems
    assert any(line.startswith("holdings ") and "app_user_isolation" in line for line in lines)


def test_check_flags_a_table_the_role_would_read_as_empty(owner_conn):
    """RLS on and no policy for the role: reads return no rows and no error."""
    check = _load("check_app_role_mod", "scripts/check_app_role.py")
    owner_conn.execute(text("CREATE TABLE silent_trap (id int)"))
    owner_conn.execute(text(f"GRANT SELECT, INSERT, UPDATE, DELETE ON silent_trap TO {ROLE}"))
    owner_conn.execute(text("ALTER TABLE silent_trap ENABLE ROW LEVEL SECURITY"))
    _, problems = check.audit(owner_conn, tables=["silent_trap"])
    assert problems == [f"silent_trap: RLS is on and no policy lets {ROLE} read it, so it would see NO rows"]


def test_check_flags_a_per_user_table_open_to_all_rows(owner_conn):
    check = _load("check_app_role_mod", "scripts/check_app_role.py")
    owner_conn.execute(text(f"CREATE POLICY app_shared_rw ON holdings TO {ROLE} USING (true)"))
    _, problems = check.audit(owner_conn, tables=["holdings"])
    assert problems == ["holdings: per-user table has the all-rows app_shared_rw policy "
                        "(leaks other users' rows)"]


def test_check_as_the_role_matches_the_owners_row_counts(pg_db, owner_conn):
    check = _load("check_app_role_mod", "scripts/check_app_role.py")
    _, app_url = pg_db
    engine = create_engine(db_session._name_the_postgres_driver(app_url))
    with engine.connect() as app_conn:
        lines, problems = check.compare_as_app(owner_conn, app_conn)
        app_conn.rollback()
    engine.dispose()
    assert problems == [], problems
    assert lines[0] == f"connected as {ROLE} (bypasses RLS: no)"


def test_the_snapshot_job_reads_everything_as_the_role_and_cannot_write(as_app, tmp_path):
    """The sixth job. It connects as copilot_app like the others, but only reads,
    in a transaction the database itself has made read-only. Here it takes a
    whole snapshot that way (the Postgres form of the current-values query runs
    only on Postgres), and a write on the same connection is refused."""
    from datetime import datetime

    from sqlalchemy.exc import DBAPIError

    from engine import snapshot
    from tests import test_snapshot

    test_snapshot._seed()                 # the shared caches, written as the role like the other jobs do
    store = snapshot.FolderStore(tmp_path)
    with snapshot.read_only(db_session.get_engine()) as conn:
        manifest = snapshot.take_snapshot(conn, store, now=datetime(2026, 12, 6, 15, 30), code_commit="abc")
        with pytest.raises(DBAPIError, match="read-only transaction"):
            conn.execute(text("delete from news_cache"))

    assert manifest["files"]["fundamentals/2026-12-06.parquet"]["rows"] == 3
    assert manifest["files"]["leaderboard/2026-12-06.parquet"]["rows"] == 900
    assert "runs/2026-12-06.json" in store.list_files()


def test_the_snapshot_job_stops_when_it_is_not_the_least_privilege_role(pg_db):
    """Handed the owner's address by mistake, the snapshot job must refuse before
    it reads anything: the owner bypasses row-level security."""
    from engine import snapshot

    owner_url, _ = pg_db
    owner = create_engine(db_session._name_the_postgres_driver(owner_url))
    try:
        with pytest.raises(snapshot.SnapshotError, match=f"not as {ROLE}"):
            with snapshot.read_only(owner):
                pass
    finally:
        owner.dispose()
