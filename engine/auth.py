"""
Auth logic for the multi-user app (Phase B — see multi_user_plan.md). Kept
**Streamlit-free** so it's fully unit-testable; the thin Streamlit glue that
reads the logged-in identity lives in app/_auth.py.

Roles come from email allowlists in the environment (`OWNER_EMAILS`,
`FRIEND_EMAILS`, comma-separated); anyone else is a `guest`. Guests share a
single read-only demo account with a seeded sample portfolio, so the pages they
can see aren't empty. Everyone else gets their own `users` row and their own
per-user data (scoped by db/session.py).
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date

from sqlalchemy import select

from db import session as db_session
from db.models import User
from engine.time_utils import utcnow

OWNER, FRIEND, GUEST = "owner", "friend", "guest"

GUEST_EMAIL = "guest@localhost"

# Pages a guest may open (keys match the gate() call in each page).
# screener, validation and bot were added on 3 Dec 2026 as READ-ONLY views: a
# guest sees what a scheduled job already stored there and nothing else. Each of
# those pages hides its run and save controls when db.session.is_read_only().
GUEST_PAGES = {"main", "portfolio", "health", "backtest", "chat", "screener", "validation", "bot"}
# The three a guest may only read. On these the cache is stored-only for a guest
# (engine/cache.set_stored_only): what is stored is shown, nothing is fetched.
READ_ONLY_PAGES = {"screener", "validation", "bot"}


@dataclass
class Identity:
    user_id: int
    email: str
    role: str


def _allowlist(var: str) -> set[str]:
    return {e.strip().lower() for e in (os.environ.get(var, "") or "").split(",") if e.strip()}


def resolve_role(email: str | None) -> str:
    """Map an email to a role via the allowlists. The bootstrap owner and the
    `OWNER_EMAILS` list are owners; `FRIEND_EMAILS` are friends; everyone else
    (including not-logged-in) is a guest."""
    email = (email or "").strip().lower()
    if not email:
        return GUEST
    if email == db_session.BOOTSTRAP_EMAIL or email in _allowlist("OWNER_EMAILS"):
        return OWNER
    if email in _allowlist("FRIEND_EMAILS"):
        return FRIEND
    return GUEST


def can_access(role: str, page_key: str) -> bool:
    """Owners and friends see everything; guests are limited to GUEST_PAGES."""
    if role in (OWNER, FRIEND):
        return True
    return page_key in GUEST_PAGES


def ensure_user(email: str, role: str) -> int:
    """Upsert a user by email, keeping their role in sync with the allowlist and
    stamping last_login_at. Returns the user id. Never demotes the bootstrap
    owner. Runs unscoped (User isn't a per-user table)."""
    email = (email or "").strip().lower()
    with db_session.get_session() as session:
        user = session.execute(select(User).where(User.email == email)).scalars().first()
        if user is None:
            user = User(email=email, role=role, last_login_at=utcnow())
            session.add(user)
            session.flush()
        else:
            if user.email != db_session.BOOTSTRAP_EMAIL:
                user.role = role
            user.last_login_at = utcnow()
        return user.id


def _seed_demo_if_empty(user_id: int) -> None:
    """Give the shared guest demo account a small sample portfolio the first
    time, so guest pages aren't empty, and keep its ledger settled.

    Guests can't write (db.session read-only), so the Holdings page's own
    backfills don't run for them; they run here instead, as the app. The
    funding deposit comes first because buys debit the wallet: seeding the
    purchases alone left the demo at -$3,100 of cash.
    """
    from engine import portfolio  # local import: portfolio pulls heavier deps

    with db_session.using_user(user_id), db_session.writable():
        if not portfolio.list_holdings():
            portfolio.deposit_to_wallet(5100.0, when=date(2024, 1, 1))   # $4,100 of buys + $1,000 cash
            portfolio.add_holding("AAPL", 10, 150.0, date(2024, 1, 2))
            portfolio.add_holding("MSFT", 5, 300.0, date(2024, 1, 2))
            portfolio.add_holding("KO", 20, 55.0, date(2024, 1, 2))
        portfolio.backfill_missing_transactions()
        portfolio.backfill_wallet_cash_flows()
        portfolio.backfill_purchase_funding()


def demo_user_id() -> int:
    """The shared guest/demo account id (created + seeded on first use)."""
    uid = ensure_user(GUEST_EMAIL, GUEST)
    _seed_demo_if_empty(uid)
    return uid


def apply_login(email: str | None) -> Identity:
    """Resolve `email` to a role, pick the right account (a guest shares the demo
    account), set it as the current DB user, and return the Identity."""
    role = resolve_role(email)
    if role == GUEST:
        return _activate(demo_user_id(), GUEST_EMAIL, GUEST)
    return _activate(ensure_user(email, role), (email or "").strip().lower(), role)


def credentials_fallback(role: str) -> str:
    """The `.env` fallback scope for a role (see engine/credentials.py): the owner
    falls back to the host env for everything, the shared guest demo only for
    read-only market-data keys, and friends not at all (own keys only)."""
    from engine import credentials
    if role == OWNER:
        return credentials.FALLBACK_ALL
    if role == GUEST:
        return credentials.FALLBACK_SHARED
    return credentials.FALLBACK_NONE


def _activate(user_id: int, email: str, role: str) -> Identity:
    db_session.set_current_user(user_id)
    # Set both ways: Streamlit reuses the script thread across reruns, so a
    # guest's read-only flag would otherwise still be set after they sign in.
    db_session.set_read_only(role == GUEST)
    # Load this user's own API keys into the request-scoped credentials context.
    # The owner falls back to the host .env; the guest demo may borrow the host's
    # read-only market-data keys; friends are confined to keys they entered.
    from engine import credentials
    credentials.set_current_keys(credentials.load_user_keys(user_id), fallback=credentials_fallback(role))
    return Identity(user_id=user_id, email=email, role=role)
