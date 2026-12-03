"""
Seed the scratch database with reference rows copied from production.

The engine's reconstruction reads three kinds of reference data through its
cache, and a blank scratch database has none of them:

- `profile:<TICKER>`: the sector and company name. Read on a 7-day TTL with no
  stale fallback (engine/screener_history.py:86-99); on a miss it calls Finnhub
  and on any failure silently uses the default sector. So seeded profiles are
  re-stamped with the time of seeding, or they would be refetched.
- `spinoff_adjustments`: applied to every freshly fetched Alpaca bar
  (engine/price_history.py:104-105). Without it, spun-off parents' prices differ
  from production's.
- `price_mode:<TICKER>`: which adjustment a ticker's bars use, remembered so every
  window agrees.

The last two are read without a TTL and keep their original timestamps.

Nothing is seeded unless the app is on the scratch file.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from research.lab0 import guard


def seed_api_cache(rows: list[dict], *, scratch: Path = guard.SCRATCH_DB,
                   now: datetime | None = None,
                   restamp_prefixes: tuple[str, ...] = ("profile",)) -> dict[str, int]:
    """Upsert copied `api_cache` rows ({cache_key, value_json, fetched_at}) into the
    scratch database. Returns rows seeded per key prefix."""
    guard.assert_scratch(scratch)

    from db.models import ApiCache
    from db.session import get_session

    now = now or datetime.utcnow()
    counts: dict[str, int] = {}
    with get_session() as session:
        for row in rows:
            key = row["cache_key"]
            prefix = key.split(":", 1)[0]
            stamp = now if prefix in restamp_prefixes else datetime.fromisoformat(str(row["fetched_at"]))
            existing = session.get(ApiCache, key)
            if existing is None:
                session.add(ApiCache(cache_key=key, value_json=row["value_json"], fetched_at=stamp))
            else:
                existing.value_json = row["value_json"]
                existing.fetched_at = stamp
            counts[prefix] = counts.get(prefix, 0) + 1
    guard.assert_scratch(scratch)
    return counts
