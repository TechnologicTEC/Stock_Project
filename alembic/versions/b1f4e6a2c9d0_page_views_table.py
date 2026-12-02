"""page_views: a count of page views by day, page and role

Revision ID: b1f4e6a2c9d0
Revises: a3c9e7d15f22
Create Date: 2026-12-03 00:00:00.000000

One GLOBAL/shared table (no user_id) holding counts only: how many times a page
was opened, or a run-button pressed, on a UTC day, by role (owner, friend,
guest). Nothing that identifies a person. See engine/page_views.py.

Like the creator and bot tables (c4d1f8a7b2e6, d8f3a91c4b27) it needs the
permissive, role-scoped RLS policy: Supabase enables RLS on every new table in
`public`, and a table with RLS on and no policy is default-deny, which would
leave the app's least-privilege role unable to write a single count. That
failure would be quiet (the counter logs a warning and carries on), so the
policy is created here, in the same step as the table.

RUN THIS BEFORE DEPLOYING THE CODE. The app's own role cannot create tables;
init_db() would fail at startup if the model existed and the table did not.

Postgres-only for the policy half; the CREATE TABLE runs everywhere.
"""
import os
import re
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b1f4e6a2c9d0"
down_revision: Union[str, Sequence[str], None] = "a3c9e7d15f22"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_TABLE = "page_views"
_POLICY = "app_shared_rw"


def _role() -> str:
    """The app's runtime role (must match scripts/setup_app_role.py). Validated:
    role names can't be bound as SQL parameters."""
    role = os.environ.get("APP_DB_ROLE") or "copilot_app"   # `or`: an empty env var must not win
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", role):
        raise ValueError(f"Unsafe APP_DB_ROLE: {role!r}")
    return role


def upgrade() -> None:
    op.create_table(
        _TABLE,
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("page", sa.String(length=40), nullable=False),
        sa.Column("role", sa.String(length=8), nullable=False),
        sa.Column("views", sa.Integer(), nullable=False, server_default="0"),
        sa.PrimaryKeyConstraint("day", "page", "role"),
    )

    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return  # SQLite has no RLS

    role = _role()
    role_exists = bind.execute(sa.text("select 1 from pg_roles where rolname = :r"), {"r": role}).first()

    bind.execute(sa.text(f'ALTER TABLE "{_TABLE}" ENABLE ROW LEVEL SECURITY'))
    if not role_exists:
        return  # no least-privilege role on this DB; the owner/BYPASSRLS role needs no policy
    bind.execute(sa.text(f'GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE "{_TABLE}" TO {role}'))
    bind.execute(sa.text(f'DROP POLICY IF EXISTS {_POLICY} ON "{_TABLE}"'))
    bind.execute(sa.text(f'CREATE POLICY {_POLICY} ON "{_TABLE}" TO {role} USING (true) WITH CHECK (true)'))


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        bind.execute(sa.text(f'DROP POLICY IF EXISTS {_POLICY} ON "{_TABLE}"'))
    op.drop_table(_TABLE)
