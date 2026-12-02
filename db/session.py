"""
Engine + session management for the SQLite database described in Section 8.

Deliberately NOT a single hardcoded module-level engine — `configure()` lets
tests (and, if you ever move to Postgres per Section 13, production) point
this at a different database without editing this file.
"""
from __future__ import annotations

import contextvars
import os
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from sqlalchemy import Engine, create_engine, event, select, text
from sqlalchemy.orm import Session, sessionmaker, with_loader_criteria
from sqlalchemy.pool import StaticPool

from engine import config  # noqa: F401  (side effect: loads .env)
from db.models import (
    BacktestRun, Base, CashFlow, Holding, ScreenerScore, Transaction, User, Wallet, WatchlistItem,
)

_engine: Engine | None = None
_SessionLocal: sessionmaker | None = None
# The engine init_db() last finished setting up. Every page calls init_db() at
# the top, and Streamlit re-runs the page on every click, so without this the
# live site re-ran ~50 DDL statements (ALTER TABLE ... ROW LEVEL SECURITY,
# DROP/CREATE POLICY on nine tables) per click — each one a brief exclusive
# lock on holdings, transactions and the wallet. The setup only needs to
# happen once per database per process; configure() resets this.
_initialized_engine: Engine | None = None

# --------------------------------------------------------------------------
# Multi-user scoping (see multi_user_plan.md). Every read of a user-owned
# table is auto-filtered to the current user, and every write is auto-stamped
# with their id, via the two SQLAlchemy events below — so the engine modules
# (portfolio, watchlist, screener, backtest) don't have to repeat the filter.
#
# `current_user_id` is a ContextVar set at the top of each page (Phase B).
# When it's unset — local/dev, tests, background jobs — everything falls back
# to a single bootstrap "owner" user, so the app behaves exactly as the old
# single-user version.
# --------------------------------------------------------------------------

BOOTSTRAP_EMAIL = "local@localhost"

_USER_SCOPED_MODELS = (Holding, Transaction, WatchlistItem, Wallet, CashFlow, ScreenerScore, BacktestRun)
_USER_SCOPED_TABLES = [m.__tablename__ for m in _USER_SCOPED_MODELS]

_current_user_id: contextvars.ContextVar[int | None] = contextvars.ContextVar("current_user_id", default=None)
_bootstrap_user_id: int | None = None


def _effective_user_id() -> int | None:
    """The id used for scoping: the explicit current user, else the bootstrap
    owner (which init_db() ensures exists). None only before init_db()."""
    uid = _current_user_id.get()
    return uid if uid is not None else _bootstrap_user_id


def current_user_id() -> int | None:
    return _effective_user_id()


def set_current_user(user_id: int | None) -> None:
    _current_user_id.set(user_id)


# The shared guest demo is one account every anonymous visitor uses, and the
# login screen promises it is read-only. Hiding the buttons is not that promise:
# this refuses, at the flush, any write to a user-owned row while the session
# is read-only (_refuse_read_only_writes below). Shared caches stay writable.
READ_ONLY_MESSAGE = "This is the shared demo portfolio, so it can't be changed. Sign in to keep your own."


class ReadOnlyError(ValueError):
    """A write to user-owned data while the current session is read-only."""


_read_only: contextvars.ContextVar[bool] = contextvars.ContextVar("read_only", default=False)


def set_read_only(flag: bool) -> None:
    _read_only.set(bool(flag))


def is_read_only() -> bool:
    return _read_only.get()


@contextmanager
def writable() -> Iterator[None]:
    """Lift read-only for a block — the app preparing the demo, never a visitor."""
    token = _read_only.set(False)
    try:
        yield
    finally:
        _read_only.reset(token)


@contextmanager
def using_user(user_id: int | None) -> Iterator[None]:
    """Scope a block of work to a specific user (e.g. a page run, or a test)."""
    token = _current_user_id.set(user_id)
    try:
        yield
    finally:
        _current_user_id.reset(token)


def _default_db_url() -> str:
    db_path = Path(__file__).resolve().parent / "investment.db"
    return os.environ.get("DATABASE_URL", f"sqlite:///{db_path}")


def _name_the_postgres_driver(url: str) -> str:
    """Put the driver we actually install into a Postgres URL.

    SQLAlchemy's default driver for a bare `postgresql://` URL is not a fixed
    thing: 2.1 changed it from psycopg2 to psycopg 3. We install psycopg2
    (see requirements.txt), so the day 2.1 shipped every hosted job died on
    `No module named 'psycopg'`. The URL is a deployment secret, so it can't
    say the driver itself — which makes this the place to say it.

    An explicit driver is left alone, so `postgresql+psycopg://` still opts in.
    """
    for prefix in ("postgresql://", "postgres://"):
        if url.startswith(prefix):
            return "postgresql+psycopg2://" + url[len(prefix):]
    return url


def configure(database_url: str | None = None) -> Engine:
    """
    Point the app at a database. Called automatically (with the default
    SQLite file) the first time it's needed, so you don't have to call this
    yourself in normal use — it's here mainly so tests can do:

        configure("sqlite:///:memory:")

    before each test, to get a clean, isolated database.
    """
    global _engine, _SessionLocal, _bootstrap_user_id, _initialized_engine
    _bootstrap_user_id = None  # a fresh DB (esp. the in-memory test DB) re-derives this in init_db()
    _initialized_engine = None  # ...and a fresh database needs its setup run again

    url = _name_the_postgres_driver(database_url or _default_db_url())
    kwargs: dict = {}
    if url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
        if ":memory:" in url:
            # Without StaticPool, every new connection to ":memory:" gets its
            # own blank database — fine for SQLite on disk, broken for tests.
            kwargs["poolclass"] = StaticPool
    else:
        # Hosted Postgres (Supabase pooler): validate a pooled connection before
        # use so a connection the pooler has silently dropped surfaces as a quick
        # reconnect rather than a slow/failed request, and recycle connections
        # before the pooler times them out.
        kwargs["pool_pre_ping"] = True
        kwargs["pool_recycle"] = 300

    _engine = create_engine(url, **kwargs)
    _SessionLocal = sessionmaker(bind=_engine, expire_on_commit=False)
    return _engine


def get_engine() -> Engine:
    if _engine is None:
        configure()
    return _engine  # type: ignore[return-value]


def describe_connection() -> str:
    """Which database, and which Postgres role, the app is connected as — in one
    line for a job's log. The secret holding the URL can't be read back, so this
    is how a run shows whether it used the least-privilege role (RLS applies) or
    a role that bypasses RLS."""
    engine = get_engine()
    if engine.url.get_backend_name() != "postgresql":
        return "SQLite (no row-level security)"
    with engine.connect() as conn:
        who, bypass = conn.execute(text(
            "select current_user, rolbypassrls or rolsuper from pg_roles where rolname = current_user"
        )).one()
    return f"Postgres as {who} ({'BYPASSES row-level security' if bypass else 'row-level security applies'})"


def init_db() -> None:
    """Create all tables that don't already exist, apply any pending lightweight
    column migrations, ensure the bootstrap owner user exists, backfill any
    pre-existing rows to it, and (on Postgres) apply Row-Level Security.

    Runs once per database per process: a repeat call is a no-op until
    configure() points at a database again (see _initialized_engine)."""
    global _initialized_engine
    engine = get_engine()
    if _initialized_engine is engine and _bootstrap_user_id is not None:
        return
    Base.metadata.create_all(engine)
    _apply_lightweight_migrations(engine)
    _ensure_bootstrap_user()
    _backfill_user_ids(engine)
    _apply_postgres_rls(engine)
    _ensure_alembic_stamp(engine)
    _initialized_engine = engine


def _ensure_bootstrap_user() -> None:
    """Make sure the single local/owner user exists and cache its id, so
    _effective_user_id() has a fallback when no explicit user is set."""
    global _bootstrap_user_id
    with get_session() as session:
        user = session.execute(select(User).where(User.email == BOOTSTRAP_EMAIL)).scalars().first()
        if user is None:
            user = User(email=BOOTSTRAP_EMAIL, role="owner", display_name="Local")
            session.add(user)
            session.flush()
        _bootstrap_user_id = user.id


def _backfill_user_ids(engine: Engine) -> None:
    """Assign pre-existing (pre-multi-user) rows to the bootstrap owner so the
    current single-user data stays visible. SQLite/dev only; Postgres uses a
    proper Alembic migration."""
    if engine.url.get_backend_name() != "sqlite" or _bootstrap_user_id is None:
        return
    with engine.begin() as conn:
        for table in _USER_SCOPED_TABLES:
            if _table_exists(engine, table) and _column_exists(engine, table, "user_id"):
                conn.exec_driver_sql(f"UPDATE {table} SET user_id = {int(_bootstrap_user_id)} WHERE user_id IS NULL")


# --------------------------------------------------------------------------
# Postgres Row-Level Security (the multi_user_plan.md "belt-and-braces backstop").
#
# The ORM events below are the *primary* per-user isolation and are what the app
# relies on today (it connects as `postgres`, which has BYPASSRLS). RLS adds two
# things on top, both Postgres-only:
#
#   1. It closes the Supabase auto-generated REST API surface. Every public
#      table is otherwise reachable by the `anon`/`authenticated` roles (the
#      anon key ships to browsers) — enabling RLS with no permissive policy for
#      them, plus REVOKE, denies that path entirely.
#   2. A per-user policy keyed to the `app.user_id` GUC (set per transaction by
#      the after_begin event). Inert while the app connects as a BYPASSRLS role,
#      but it becomes real enforcement the moment DATABASE_URL points at a
#      least-privilege role — see multi_user_plan.md for that upgrade step.
#
# Idempotent: safe to run on every startup (drops+recreates its own policy).
# --------------------------------------------------------------------------

# user_credentials has a user_id too, so it gets the same per-user policy.
_RLS_USER_TABLES = _USER_SCOPED_TABLES + ["user_credentials"]
_RLS_POLICY = "app_user_isolation"
# NULLIF(...,'')::int → an unset/blank GUC becomes NULL, so `user_id = NULL`
# matches nothing (fail-closed) rather than erroring on ''::int.
_RLS_PREDICATE = "user_id = NULLIF(current_setting('app.user_id', true), '')::int"


def _pg_role_exists(conn, role: str) -> bool:
    return conn.execute(text("select 1 from pg_roles where rolname = :r"), {"r": role}).first() is not None


def _can_manage_rls(conn) -> bool:
    """Only the table owner (or a superuser) may ALTER / CREATE POLICY. When the
    app connects as the least-privilege runtime role it is NOT the owner, so RLS
    setup is skipped here — it's applied by the admin/migration role instead
    (scripts/setup_app_role.py, or init_db run as the owner)."""
    return bool(conn.execute(text(
        "select pg_get_userbyid(relowner) = current_user "
        "or coalesce((select rolsuper from pg_roles where rolname = current_user), false) "
        "from pg_class where relname = 'holdings' limit 1"
    )).scalar())


def _apply_postgres_rls(engine: Engine) -> None:
    if engine.url.get_backend_name() != "postgresql":
        return
    with engine.begin() as conn:
        if not _can_manage_rls(conn):
            return  # least-privilege runtime role: RLS is managed by the admin role
        present_api_roles = [r for r in ("anon", "authenticated") if _pg_role_exists(conn, r)]

        # `users` has no user_id: lock it away from the API roles, no per-user
        # policy (the app, as a BYPASSRLS role, still reads it for auth).
        for table in _RLS_USER_TABLES + ["users"]:
            conn.execute(text(f'ALTER TABLE "{table}" ENABLE ROW LEVEL SECURITY'))
            conn.execute(text(f'ALTER TABLE "{table}" FORCE ROW LEVEL SECURITY'))
            for role in present_api_roles:
                conn.execute(text(f'REVOKE ALL ON TABLE "{table}" FROM "{role}"'))

        for table in _RLS_USER_TABLES:
            conn.execute(text(f'DROP POLICY IF EXISTS {_RLS_POLICY} ON "{table}"'))
            conn.execute(text(
                f'CREATE POLICY {_RLS_POLICY} ON "{table}" '
                f'USING ({_RLS_PREDICATE}) WITH CHECK ({_RLS_PREDICATE})'
            ))


def _ensure_alembic_stamp(engine: Engine) -> None:
    """On a *fresh* Postgres DB whose schema we just built with create_all, record
    it at the Alembic baseline (create the alembic_version row) so a later
    `alembic upgrade head` runs only NEW migrations instead of trying to recreate
    the baseline tables. No-op if the DB is already Alembic-managed, on SQLite, or
    if Alembic isn't installed — the app runs regardless."""
    if engine.url.get_backend_name() != "postgresql":
        return
    from sqlalchemy import inspect
    if inspect(engine).has_table("alembic_version"):
        return  # already migration-managed (stamped or upgraded)
    try:
        from alembic import command
        from alembic.config import Config
        command.stamp(Config(str(Path(__file__).resolve().parent.parent / "alembic.ini")), "head")
    except Exception:  # pragma: no cover - alembic optional at runtime
        pass  # not fatal; a DBA can `alembic stamp head` manually


# --------------------------------------------------------------------------
# Lightweight SQLite migrations (superseded by Alembic on Postgres)
#
# Hand-rolled, SQLite-only: adds a column if a model gained one since the local
# db file was created, so old dev/test files don't error. It never drops or
# renames, so it's safe on every startup. On Postgres, schema changes go through
# Alembic (see alembic/README) instead — do NOT extend this list further; add an
# Alembic revision.
# --------------------------------------------------------------------------

_COLUMN_MIGRATIONS: list[tuple[str, str, str]] = [
    # (table, column, DDL to add it)
    ("holdings", "asset_type", "ALTER TABLE holdings ADD COLUMN asset_type VARCHAR(20) DEFAULT 'stock'"),
    # Multi-user: add a nullable user_id to each user-owned table (backfilled to
    # the bootstrap owner in _backfill_user_ids). Postgres uses Alembic instead.
    ("holdings", "user_id", "ALTER TABLE holdings ADD COLUMN user_id INTEGER"),
    ("transactions", "user_id", "ALTER TABLE transactions ADD COLUMN user_id INTEGER"),
    ("watchlist", "user_id", "ALTER TABLE watchlist ADD COLUMN user_id INTEGER"),
    ("wallet", "user_id", "ALTER TABLE wallet ADD COLUMN user_id INTEGER"),
    ("cash_flows", "user_id", "ALTER TABLE cash_flows ADD COLUMN user_id INTEGER"),
    ("screener_scores", "user_id", "ALTER TABLE screener_scores ADD COLUMN user_id INTEGER"),
    ("backtest_runs", "user_id", "ALTER TABLE backtest_runs ADD COLUMN user_id INTEGER"),
    # The one exception to "no more entries" above, by choice (Oct 2026): the
    # bot reads these columns on every run and page load, so a local db file
    # created before them would fail outright. Postgres gets them from Alembic
    # revision e2a7c5f19b03.
    ("bot_decisions", "filled_qty", "ALTER TABLE bot_decisions ADD COLUMN filled_qty FLOAT"),
    ("bot_decisions", "filled_avg_price", "ALTER TABLE bot_decisions ADD COLUMN filled_avg_price FLOAT"),
    ("bot_decisions", "filled_at", "ALTER TABLE bot_decisions ADD COLUMN filled_at DATETIME"),
    # Same reasoning, Postgres revision a3c9e7d15f22.
    ("video_mentions", "sponsored", "ALTER TABLE video_mentions ADD COLUMN sponsored BOOLEAN NOT NULL DEFAULT 0"),
]


def _apply_lightweight_migrations(engine: Engine) -> None:
    if engine.url.get_backend_name() != "sqlite":
        return  # only the free-tier default needs this; Postgres should use Alembic
    for table, column, ddl in _COLUMN_MIGRATIONS:
        if _table_exists(engine, table) and not _column_exists(engine, table, column):
            with engine.begin() as conn:
                conn.exec_driver_sql(ddl)


def _table_exists(engine: Engine, table: str) -> bool:
    with engine.connect() as conn:
        row = conn.exec_driver_sql(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,)
        ).fetchone()
        return row is not None


def _column_exists(engine: Engine, table: str, column: str) -> bool:
    with engine.connect() as conn:
        rows = conn.exec_driver_sql(f"PRAGMA table_info({table})").fetchall()
        return any(r[1] == column for r in rows)


@contextmanager
def get_session() -> Iterator[Session]:
    """
    Use as:
        with get_session() as session:
            session.add(...)
    Commits on a clean exit, rolls back on exception, always closes.
    """
    if _SessionLocal is None:
        configure()
    session = _SessionLocal()  # type: ignore[misc]
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


# --------------------------------------------------------------------------
# ORM scoping events — the single choke-point for per-user isolation.
#
# do_orm_execute: inject `WHERE user_id = <current>` into every SELECT that
# touches a user-owned model (via with_loader_criteria — the documented
# multi-tenant pattern). Pass execution_option `include_all_users=True` to opt
# out for the rare admin/maintenance query.
#
# before_flush: stamp new user-owned rows with the current user's id.
#
# When there's no effective user (only before init_db()), both no-op. In
# production, Postgres Row-Level Security is the belt-and-braces backstop.
# --------------------------------------------------------------------------

@event.listens_for(Session, "do_orm_execute")
def _scope_selects_to_user(orm_execute_state) -> None:
    if not orm_execute_state.is_select:
        return
    if orm_execute_state.execution_options.get("include_all_users"):
        return
    uid = _effective_user_id()
    if uid is None:
        return
    for model in _USER_SCOPED_MODELS:
        orm_execute_state.statement = orm_execute_state.statement.options(
            with_loader_criteria(model, model.user_id == uid, include_aliases=True)
        )


@event.listens_for(Session, "before_flush")
def _refuse_read_only_writes(session: Session, flush_context, instances) -> None:
    if not _read_only.get():
        return
    if any(isinstance(obj, _USER_SCOPED_MODELS)
           for obj in (*session.new, *session.dirty, *session.deleted)):
        raise ReadOnlyError(READ_ONLY_MESSAGE)


@event.listens_for(Session, "before_flush")
def _stamp_user_id(session: Session, flush_context, instances) -> None:
    uid = _effective_user_id()
    if uid is None:
        return
    for obj in session.new:
        if isinstance(obj, _USER_SCOPED_MODELS) and getattr(obj, "user_id", None) is None:
            obj.user_id = uid


@event.listens_for(Session, "after_begin")
def _set_rls_user_guc(session: Session, transaction, connection) -> None:
    """Publish the effective user id to Postgres as a transaction-local GUC, so
    the RLS policies (_apply_postgres_rls) can read it via current_setting. No-op
    on SQLite. is_local=True scopes it to this transaction, so it's correct even
    when connections are reused across users by a pool/pooler."""
    if connection.dialect.name != "postgresql":
        return
    uid = _effective_user_id()
    connection.execute(
        text("SELECT set_config('app.user_id', :uid, true)"),
        {"uid": str(uid) if uid is not None else ""},
    )
