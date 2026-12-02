"""
Read-only check that the least-privilege role (`copilot_app`) is ready for the
app and the scheduled jobs. Run it before and after pointing DATABASE_URL at the
role. It changes nothing: every query runs in a READ ONLY transaction, which is
closed straight away.

What it checks, connected as the owner (ADMIN_DATABASE_URL):
  * the role exists, can log in, and does NOT bypass row-level security;
  * on every table the app uses: the role has SELECT/INSERT/UPDATE/DELETE, and
    if RLS is on, a policy that lets the role see rows. A table with RLS on and
    no policy for the role is the dangerous case: reads come back EMPTY, with no
    error, so a job would quietly do nothing;
  * per-user tables have the per-user policy, shared tables the all-rows one;
  * the role can use every sequence (inserts need them).

With --as-app it also connects as the role itself (DATABASE_URL) and compares,
table by table, the rows the role can see with the rows the owner sees: equal
on shared tables, zero on per-user tables when no user is set.

Usage (repo root):
    python scripts/check_app_role.py            # owner-side check
    python scripts/check_app_role.py --as-app   # plus the check as copilot_app

Exit code 0 when nothing is wrong, 1 when anything is.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, ".")  # runnable from repo root or scripts/

from sqlalchemy import create_engine, text  # noqa: E402

from engine import config  # noqa: F401,E402  (loads .env)
from db.models import Base  # noqa: E402
from db.session import _RLS_POLICY, _RLS_USER_TABLES, _name_the_postgres_driver  # noqa: E402

ROLE = os.environ.get("APP_DB_ROLE") or "copilot_app"
SHARED_POLICY = "app_shared_rw"
DML = ("SELECT", "INSERT", "UPDATE", "DELETE")


def _engine(url: str | None, what: str):
    url = _name_the_postgres_driver(url or "")
    if not url.startswith("postgresql"):
        sys.exit(f"{what} must be a Postgres URL.")
    return create_engine(url, connect_args={"connect_timeout": 20})


def _read_only(engine):
    conn = engine.connect()
    conn.execute(text("SET TRANSACTION READ ONLY"))
    return conn


def audit(conn, role: str = ROLE, tables: list[str] | None = None) -> tuple[list[str], list[str]]:
    """(report lines, problems). `conn` is an owner connection. Reads only."""
    tables = sorted(tables if tables is not None else Base.metadata.tables)
    lines: list[str] = []
    problems: list[str] = []

    r = conn.execute(text(
        "select rolcanlogin, rolbypassrls, rolsuper from pg_roles where rolname = :r"), {"r": role}).first()
    if r is None:
        return lines, [f"role {role!r} does not exist (run scripts/setup_app_role.py)"]
    can_login, bypass, superuser = r
    lines.append(f"role {role}: login={'yes' if can_login else 'NO'}, "
                 f"bypasses RLS={'YES' if bypass or superuser else 'no'}")
    if not can_login:
        problems.append(f"{role} cannot log in (set APP_DB_PASSWORD and re-run scripts/setup_app_role.py)")
    if bypass or superuser:
        problems.append(f"{role} bypasses row-level security, so it is not least-privilege")

    present = {t for (t,) in conn.execute(text(
        "select tablename from pg_tables where schemaname = 'public'")).all()}
    lines.append(f"{'table':22} {'RLS':4} {'privileges':11} policies for {role}")
    for table in tables:
        if table not in present:
            problems.append(f"{table}: table missing (migrations not at head?)")
            continue
        rls = conn.execute(text(
            "select c.relrowsecurity from pg_class c join pg_namespace n on n.oid = c.relnamespace "
            "where n.nspname = 'public' and c.relname = :t"), {"t": table}).scalar()
        missing = [p for p in DML if not conn.execute(text(
            "select has_table_privilege(:r, :t, :p)"), {"r": role, "t": f'public."{table}"', "p": p}).scalar()]
        policies = [name for (name,) in conn.execute(text(
            "select policyname from pg_policies where schemaname = 'public' and tablename = :t "
            "and (:r = any(roles) or 'public' = any(roles)) and cmd in ('ALL', 'SELECT') order by 1"),
            {"t": table, "r": role}).all()]
        lines.append(f"{table:22} {'on' if rls else 'off':4} "
                     f"{'ok' if not missing else 'MISSING ' + ','.join(missing):11} {', '.join(policies) or '-'}")
        if missing:
            problems.append(f"{table}: {role} lacks {', '.join(missing)}")
        if rls and not policies:
            problems.append(f"{table}: RLS is on and no policy lets {role} read it, so it would see NO rows")
        if table in _RLS_USER_TABLES and _RLS_POLICY not in policies:
            problems.append(f"{table}: per-user table without the {_RLS_POLICY} policy")
        if table in _RLS_USER_TABLES and SHARED_POLICY in policies:
            problems.append(f"{table}: per-user table has the all-rows {SHARED_POLICY} policy (leaks other users' rows)")

    seqs = [s for (s,) in conn.execute(text(
        "select sequence_name from information_schema.sequences where sequence_schema = 'public'")).all()]
    no_seq = [s for s in seqs if not conn.execute(text(
        "select has_sequence_privilege(:r, :s, 'USAGE')"), {"r": role, "s": f'public."{s}"'}).scalar()]
    lines.append(f"sequences: {len(seqs) - len(no_seq)} of {len(seqs)} usable by {role}")
    if no_seq:
        problems.append(f"{role} cannot use sequences: {', '.join(no_seq)}")
    return lines, problems


def compare_as_app(owner_conn, app_conn, tables: list[str] | None = None) -> tuple[list[str], list[str]]:
    """Rows the role sees vs rows the owner sees, per table, with no user set."""
    tables = sorted(tables if tables is not None else Base.metadata.tables)
    lines, problems = [], []
    who, bypass = app_conn.execute(text(
        "select current_user, rolbypassrls or rolsuper from pg_roles where rolname = current_user")).one()
    lines.append(f"connected as {who} (bypasses RLS: {'YES' if bypass else 'no'})")
    if bypass:
        problems.append(f"DATABASE_URL connects as {who}, which bypasses row-level security")
    app_conn.execute(text("select set_config('app.user_id', '', true)"))
    for table in tables:
        total = owner_conn.execute(text(f'select count(*) from "{table}"')).scalar()
        seen = app_conn.execute(text(f'select count(*) from "{table}"')).scalar()
        expected = 0 if table in _RLS_USER_TABLES else total
        lines.append(f"{table:22} owner sees {total:>8}  role sees {seen:>8}")
        # Shared tables can gain rows between the two counts while a job runs,
        # so "fewer" is the failure, not "different".
        if table in _RLS_USER_TABLES and seen != 0:
            problems.append(f"{table}: role sees {seen} rows with no user set (expected 0)")
        if table not in _RLS_USER_TABLES and seen < expected:
            problems.append(f"{table}: role sees {seen} of {total} rows")
    return lines, problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--as-app", action="store_true",
                        help="Also connect as the role (DATABASE_URL) and compare row counts.")
    args = parser.parse_args()

    owner = _engine(os.environ.get("ADMIN_DATABASE_URL"), "ADMIN_DATABASE_URL")
    problems: list[str] = []
    with _read_only(owner) as conn:
        print(f"Owner connection: {conn.execute(text('select current_user')).scalar()} (read-only)\n")
        lines, found = audit(conn)
        print("\n".join(lines))
        problems += found
        if args.as_app:
            app = _engine(os.environ.get("DATABASE_URL"), "DATABASE_URL")
            with _read_only(app) as app_conn:
                print()
                lines, found = compare_as_app(conn, app_conn)
                print("\n".join(lines))
                problems += found
                app_conn.rollback()
            app.dispose()
        conn.rollback()
    owner.dispose()

    print()
    if problems:
        print(f"{len(problems)} problem(s):")
        print("\n".join(f"  - {p}" for p in problems))
        return 1
    print(f"No problems found: {ROLE} is ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
