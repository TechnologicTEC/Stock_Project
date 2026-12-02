"""
Page-view counts: how often each page is opened and each run-button pressed,
by day and by role.

Why this exists: the Phase 0 usage audit could not say whether seven features
are used at all, because nothing recorded that a page had been opened.

What is stored: one row per (UTC day, page or action name, role) with a count.
Nothing that identifies a person: no user id, no email, no ticker, no text a
person typed. The name must match `_NAME` and the role must be one of `ROLES`,
so nothing else can get into the table by accident.

Two rules shape the code:

- **Counting never breaks a page.** `record` catches every error.
- **A failure is never silent.** A counter that quietly stops would read as
  "nobody visited", which is the wrong conclusion. So a failure is logged as a
  warning and `record` returns False.

The add is done by the database (`views = views + 1`), not read-then-write in
Python, so two sessions counting at the same moment cannot lose a count.
"""
from __future__ import annotations

import logging
import re
from datetime import date

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from db.models import PageView
from db.session import get_session
from engine.time_utils import utcnow

log = logging.getLogger(__name__)

ROLES = frozenset({"owner", "friend", "guest"})
_NAME = re.compile(r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)?")   # "health" or "screener.run"
_MAX_NAME = 40


def _add_one(day: date, name: str, role: str) -> None:
    key = (PageView.day == day, PageView.page == name, PageView.role == role)
    with get_session() as session:
        done = session.execute(update(PageView).where(*key).values(views=PageView.views + 1))
        if done.rowcount:
            return
        session.add(PageView(day=day, page=name, role=role, views=1))


def record(name: str, role: str, *, day: date | None = None) -> bool:
    """Add one to today's count for `name` and `role`. True if it was stored.
    Never raises: a failure is logged and reported as False."""
    if (not isinstance(name, str) or len(name) > _MAX_NAME or not _NAME.fullmatch(name)
            or role not in ROLES):
        log.warning("page view not counted: refused name or role (%d characters)", len(str(name)))
        return False
    day = day or utcnow().date()
    try:
        try:
            _add_one(day, name, role)
        except IntegrityError:
            # Another session created the day's row between our UPDATE and INSERT.
            _add_one(day, name, role)
        return True
    except Exception as exc:  # noqa: BLE001 - counting must never take a page down
        log.warning("page view not counted: %s on %s for %s", type(exc).__name__, name, role)
        return False


def counts(since: date | None = None) -> list[dict]:
    """Stored counts, oldest first: [{"day", "page", "role", "views"}]."""
    query = select(PageView).order_by(PageView.day, PageView.page, PageView.role)
    if since is not None:
        query = query.where(PageView.day >= since)
    with get_session() as session:
        return [{"day": r.day, "page": r.page, "role": r.role, "views": r.views}
                for r in session.execute(query).scalars()]
