"""
The cache layer everything else routes through.

This is the implementation of the single architectural rule from Section 5:
"the dashboard pages never call external APIs directly. They only call
functions in engine/, which in turn only go through cache.py." Nothing in
this file makes a network call itself — every function here takes a
`fetch_fn` callback (defined in engine/data_sources/*) and decides whether
calling it is actually necessary.

Three caching strategies, matching the three shapes of data in Section 8:

  1. get_or_fetch()              — generic key -> JSON blob, TTL-checked.
                                    For FRED series, EDGAR lookups, Alpaca
                                    snapshots, fundamentals shortcuts, etc.
  2. price bar helpers           — structured per (ticker, date, source),
                                    since backtesting needs to query date
                                    ranges, not just "the latest blob".
  3. news helpers                — dedup by URL rather than TTL, since news
                                    is append-only; staleness is tracked
                                    separately via a marker key in ApiCache.
"""
from __future__ import annotations

import contextvars
import json
import logging
from datetime import date, timedelta
from typing import Any, Callable

from sqlalchemy import delete, func, or_, select

from db.models import ApiCache, FundamentalsCache, NewsCache, PriceCache
from db.session import get_session
from engine.time_utils import utcnow as _utcnow

logger = logging.getLogger(__name__)


# --------------------------------------------------------------------------
# 1. Generic TTL cache
# --------------------------------------------------------------------------

# --------------------------------------------------------------------------
# Stored-only: read what is cached, never fetch (3 Dec 2026).
#
# The guest demo may READ the Screener, Validation and Trading Bot pages. On
# those pages a visitor must cost no outside call: not a quote, not a company
# name, not a price bar. app/_auth.gate() switches this on for a guest on one of
# those pages and off for everything else, every time a page runs.
#
# While it is on, the fetching helpers below (and engine/price_history) return
# what is stored, WHATEVER ITS AGE, and None or nothing when nothing is stored.
# They never call out and never write.
# --------------------------------------------------------------------------

_stored_only: contextvars.ContextVar[bool] = contextvars.ContextVar("cache_stored_only", default=False)


def set_stored_only(flag: bool) -> None:
    _stored_only.set(bool(flag))


def is_stored_only() -> bool:
    return _stored_only.get()


def get_or_fetch(cache_key: str, ttl_seconds: int, fetch_fn: Callable[[], Any],
                 *, fallback_to_stale: bool = False) -> Any:
    """
    Return the cached value for `cache_key` if it's younger than
    `ttl_seconds`; otherwise call `fetch_fn()`, store the result, and
    return that instead.

    `fetch_fn`'s return value must be JSON-serializable (plain dicts/lists/
    numbers/strings — exactly what the engine/data_sources/* functions
    already return).

    `fallback_to_stale=True` returns the EXPIRED cached value when the refetch
    fails, instead of raising. Opt-in, because it is only right where an old
    answer beats no answer — reference data that barely changes, not a price.

    That distinction has already cost something. The screener reads a company's
    industry through here on a 7-day TTL, and screening 500 tickers fetches
    hard enough that the provider refuses some calls. Every refusal threw away
    a perfectly good 8-day-old industry and dropped the stock onto generic
    valuation curves instead of its sector's — 45 of 503 names in one run,
    scored against the wrong benchmark and then traded on. A sector from last
    week is not stale in any way that matters; sectors essentially never change,
    which is exactly why the TTL is a week in the first place.
    """
    stale_value, had_row = None, False
    with get_session() as session:
        row = session.get(ApiCache, cache_key)
        if row is not None:
            had_row = True
            stale_value = json.loads(row.value_json)
            if _utcnow() - row.fetched_at < timedelta(seconds=ttl_seconds):
                logger.debug("cache hit: %s", cache_key)
                return stale_value
        logger.debug("cache miss/stale: %s", cache_key)

    if is_stored_only():
        return stale_value if had_row else None      # an old answer or none; never a fetch

    # Deliberately fetch outside the `with` block above — never hold a DB
    # session open across a network call.
    try:
        fresh_value = fetch_fn()
    except Exception:
        if fallback_to_stale and had_row:
            logger.warning("fetch failed for %s; serving the expired cached value", cache_key)
            return stale_value
        raise

    with get_session() as session:
        row = session.get(ApiCache, cache_key)
        payload = json.dumps(fresh_value, default=str)
        if row is None:
            session.add(ApiCache(cache_key=cache_key, value_json=payload, fetched_at=_utcnow()))
        else:
            row.value_json = payload
            row.fetched_at = _utcnow()

    return fresh_value


def get_or_fetch_fundamentals(ticker: str, ttl_seconds: int, fetch_fn: Callable[[], dict],
                              *, fallback_to_stale: bool = False) -> dict:
    """Same idea as get_or_fetch(), but against the structured
    fundamentals_cache table from Section 8 instead of the generic one.

    `fallback_to_stale=True` serves the expired row when the refetch fails.
    This is where the damage actually was: the TTL is ~20 hours, so a screen of
    503 names refetches essentially all of them in one burst, the provider
    refuses a slice of that, and every refusal dropped THREE factors —
    valuation, growth and profitability, 60% of the composite's weighting.
    Those names were then scored on the remaining 40%, renormalised, and
    published in the same column as fully-scored ones.

    Yesterday's fundamentals are a far better estimate of a company's P/E than
    no fundamentals at all.
    """
    ticker = ticker.upper()

    stale, had_row = None, False
    with get_session() as session:
        row = session.get(FundamentalsCache, ticker)
        if row is not None:
            had_row = True
            stale = json.loads(row.data_json)
            if _utcnow() - row.fetched_at < timedelta(seconds=ttl_seconds):
                return stale

    if is_stored_only():
        return stale if had_row else None            # an old answer or none; never a fetch

    try:
        fresh = fetch_fn()
    except Exception:
        if fallback_to_stale and had_row:
            logger.warning("fundamentals fetch failed for %s; serving the expired row", ticker)
            return stale
        raise

    with get_session() as session:
        row = session.get(FundamentalsCache, ticker)
        payload = json.dumps(fresh, default=str)
        if row is None:
            session.add(FundamentalsCache(ticker=ticker, data_json=payload, fetched_at=_utcnow()))
        else:
            row.data_json = payload
            row.fetched_at = _utcnow()

    return fresh


# --------------------------------------------------------------------------
# 2. Price bars — structured so backtesting can query date ranges directly
# --------------------------------------------------------------------------

def get_cached_price_dates(ticker: str, source: str, start: date, end: date) -> set[date]:
    """Which dates in [start, end] are already cached for this ticker/source.
    Lets a caller fetch only the gap instead of re-downloading a whole range
    every time (the whole point of 'download once, store locally' in
    Section 4's data source map)."""
    ticker = ticker.upper()
    with get_session() as session:
        stmt = select(PriceCache.date).where(
            PriceCache.ticker == ticker,
            PriceCache.source == source,
            PriceCache.date >= start,
            PriceCache.date <= end,
        )
        return {row[0] for row in session.execute(stmt)}


def save_price_bars(ticker: str, source: str, bars: list[dict]) -> int:
    """
    Upsert OHLCV bars by (ticker, date, source).

    bars: list of {"date": date, "open": float, "high": float,
                    "low": float, "close": float, "volume": int}
    Returns the number of bars processed.

    Uses a single atomic INSERT ... ON CONFLICT DO UPDATE so it's safe under
    concurrency: a read-then-write loop races (two requests both read "not
    cached", both insert → duplicate-key error on the unique constraint), which
    surfaced on Postgres when the app and a cache pre-warm ran at once.
    """
    ticker = ticker.upper()
    if not bars:
        return 0

    now = _utcnow()
    rows = [
        {"ticker": ticker, "date": b["date"], "open": b["open"], "high": b["high"],
         "low": b["low"], "close": b["close"], "volume": b["volume"], "source": source,
         "fetched_at": now}
        for b in bars
    ]
    with get_session() as session:
        if session.bind.dialect.name == "sqlite":
            from sqlalchemy.dialects.sqlite import insert as _insert
        else:
            from sqlalchemy.dialects.postgresql import insert as _insert
        stmt = _insert(PriceCache).values(rows)
        stmt = stmt.on_conflict_do_update(
            index_elements=["ticker", "date", "source"],
            set_={
                "open": stmt.excluded.open, "high": stmt.excluded.high, "low": stmt.excluded.low,
                "close": stmt.excluded.close, "volume": stmt.excluded.volume,
                "fetched_at": stmt.excluded.fetched_at,
            },
        )
        session.execute(stmt)
    return len(bars)


def get_price_history(ticker: str, source: str, start: date, end: date) -> list[dict]:
    """Returns cached bars in [start, end], oldest first. Pure cache read —
    callers are responsible for calling save_price_bars() first to fill gaps
    (see get_cached_price_dates)."""
    ticker = ticker.upper()
    with get_session() as session:
        stmt = (
            select(PriceCache)
            .where(
                PriceCache.ticker == ticker,
                PriceCache.source == source,
                PriceCache.date >= start,
                PriceCache.date <= end,
            )
            .order_by(PriceCache.date)
        )
        rows = session.execute(stmt).scalars().all()
        return [
            {
                "date": r.date,
                "open": r.open,
                "high": r.high,
                "low": r.low,
                "close": r.close,
                "volume": r.volume,
            }
            for r in rows
        ]


def get_stored_closes(ticker: str, source: str, start: date | None = None,
                      end: date | None = None) -> list[tuple]:
    """(date, close, fetched_at) for one ticker's cached bars, oldest first.
    The whole stored history when `start`/`end` are left out. `fetched_at` is
    what lets a caller tell a bar saved after its session closed from one saved
    while the day was still trading (engine/price_history._settled)."""
    ticker = ticker.upper()
    with get_session() as session:
        stmt = select(PriceCache.date, PriceCache.close, PriceCache.fetched_at).where(
            PriceCache.ticker == ticker, PriceCache.source == source)
        if start is not None:
            stmt = stmt.where(PriceCache.date >= start)
        if end is not None:
            stmt = stmt.where(PriceCache.date <= end)
        return [tuple(row) for row in session.execute(stmt.order_by(PriceCache.date))]


def get_closes_for(tickers, source: str, start: date, end: date) -> dict:
    """Closes for MANY tickers in one query: {TICKER: [(date, close), ...]}.

    Same egress argument as `price_history.window`, one level up. The decile
    spread prices a hundred names across a month, and doing that a ticker at a
    time is a hundred round trips plus a hundred `ensure_cached` freshness
    checks — measured at over two minutes against the pooler, which is far too
    slow for something a page renders. One query is ~100ms.

    A pure cache read, deliberately: it never fetches. A caller that needs a
    cold ticker warmed should say so explicitly, and a caller that can tolerate
    a gap (the spread reports what it could not price) should not pay for a
    network round trip it did not ask for.
    """
    wanted = sorted({(t or "").upper() for t in tickers if t})
    if not wanted:
        return {}
    out: dict[str, list] = {t: [] for t in wanted}
    with get_session() as session:
        stmt = (
            select(PriceCache.ticker, PriceCache.date, PriceCache.close)
            .where(
                PriceCache.ticker.in_(wanted),
                PriceCache.source == source,
                PriceCache.date >= start,
                PriceCache.date <= end,
            )
            .order_by(PriceCache.ticker, PriceCache.date)
        )
        for ticker, day, close in session.execute(stmt).all():
            out.setdefault(ticker.upper(), []).append((day, close))
    return out


def get_bars_for(tickers, source: str, start: date, end: date) -> dict:
    """`{TICKER: [(date, open, close), ...]}` — same bulk read as
    `get_closes_for`, with the open alongside.

    The open earns its place for one reason: the bot submits after the close and
    fills at the NEXT open, so reconstructing what a dollar order actually
    bought needs the open, not the close of the day it was decided. Also a pure
    cache read — it never fetches.
    """
    wanted = sorted({(t or "").upper() for t in tickers if t})
    if not wanted:
        return {}
    out: dict[str, list] = {t: [] for t in wanted}
    with get_session() as session:
        stmt = (
            select(PriceCache.ticker, PriceCache.date, PriceCache.open, PriceCache.close)
            .where(
                PriceCache.ticker.in_(wanted),
                PriceCache.source == source,
                PriceCache.date >= start,
                PriceCache.date <= end,
            )
            .order_by(PriceCache.ticker, PriceCache.date)
        )
        for ticker, day, open_, close in session.execute(stmt).all():
            out.setdefault(ticker.upper(), []).append((day, open_, close))
    return out


# --------------------------------------------------------------------------
# 3. News — dedup by URL; staleness tracked via a marker key, since
#    news_cache itself (Section 8) has no fetched_at column
# --------------------------------------------------------------------------

def save_news_articles(ticker: str, articles: list[dict]) -> int:
    """
    Insert any articles not already stored (by URL). Safe to call
    repeatedly with overlapping results — already-seen articles are
    silently skipped rather than duplicated.

    articles: list of {"headline", "source", "url", "published_at",
                        "sentiment_score" (optional)}
    Returns the number of *new* articles added.
    """
    ticker = ticker.upper()
    added = 0
    with get_session() as session:
        for art in articles:
            existing = session.execute(select(NewsCache).where(NewsCache.url == art["url"])).scalar_one_or_none()
            if existing is not None:
                continue
            session.add(
                NewsCache(
                    ticker=ticker,
                    headline=art["headline"],
                    source=art["source"],
                    url=art["url"],
                    published_at=art["published_at"],
                    sentiment_score=art.get("sentiment_score"),
                )
            )
            added += 1
    return added


def get_cached_news(ticker: str, limit: int = 50) -> list[dict]:
    ticker = ticker.upper()
    with get_session() as session:
        stmt = (
            select(NewsCache)
            .where(NewsCache.ticker == ticker)
            .order_by(NewsCache.published_at.desc())
            .limit(limit)
        )
        rows = session.execute(stmt).scalars().all()
        return [
            {
                "headline": r.headline,
                "source": r.source,
                "url": r.url,
                "published_at": r.published_at,
                "sentiment_score": r.sentiment_score,
            }
            for r in rows
        ]


def _news_marker_key(ticker: str) -> str:
    return f"news_fetch_marker:{ticker.upper()}"


def is_news_stale(ticker: str, ttl_seconds: int) -> bool:
    """True if we've never fetched news for this ticker, or it's been
    longer than ttl_seconds since we last asked the API about it."""
    with get_session() as session:
        row = session.get(ApiCache, _news_marker_key(ticker))
        if row is None:
            return True
        return _utcnow() - row.fetched_at >= timedelta(seconds=ttl_seconds)


def mark_news_fetched(ticker: str) -> None:
    """Call this right after a successful news API call, regardless of how
    many (if any) new articles came back, so is_news_stale() reflects when
    we last *asked*, not when we last found something new."""
    key = _news_marker_key(ticker)
    with get_session() as session:
        row = session.get(ApiCache, key)
        if row is None:
            session.add(ApiCache(cache_key=key, value_json="null", fetched_at=_utcnow()))
        else:
            row.fetched_at = _utcnow()


def prune_news(*, keep_newest: int, keep_days: int, dry_run: bool = False) -> int:
    """Delete headlines no reader can see. Returns how many were removed (or,
    with `dry_run`, how many would be — nothing is deleted).

    A row goes only when it is BOTH outside its ticker's `keep_newest` newest
    AND older than `keep_days`. The first keeps exactly what the sentiment
    score reads (news.analyze_ticker takes each ticker's newest
    NEWS_DISPLAY_LIMIT, however old). The second keeps everything a fetch could
    still return, so de-duplication by URL never re-adds a deleted story.

    Why it exists: news_cache was 222 MB of a free-plan 500 MB database in
    Oct 2026, growing ~3,100 rows a day, and ~220k of its rows fell under both
    rules. A database over its cap goes read-only.
    """
    rank = func.row_number().over(
        partition_by=NewsCache.ticker, order_by=NewsCache.published_at.desc()
    ).label("rank")
    ranked = select(NewsCache.id, NewsCache.published_at, rank).subquery()
    doomed = (select(ranked.c.id)
              .where(ranked.c.rank > keep_newest)
              .where(ranked.c.published_at < _utcnow() - timedelta(days=keep_days)))
    with get_session() as session:
        if dry_run:
            return session.execute(select(func.count()).select_from(doomed.subquery())).scalar_one()
        result = session.execute(delete(NewsCache).where(NewsCache.id.in_(doomed)))
        return result.rowcount or 0


# api_cache keys that carry their own date (`insider:<ticker>:<start>`,
# `pricefetch:<ticker>:<source>:<end>`): each day asks for a new key, so a row
# is dead once its day has passed. Pruned nightly by scripts/warm_cache.py.
DATED_KEY_PREFIXES = ("insider:", "pricefetch:")
DATED_KEY_KEEP_DAYS = 30


def prune_dated_keys(prefixes=DATED_KEY_PREFIXES, *, older_than_days: int = DATED_KEY_KEEP_DAYS,
                     dry_run: bool = False) -> int:
    """Delete api_cache rows under `prefixes` fetched more than `older_than_days`
    ago. Returns how many were removed (or would be, with `dry_run`).

    Only for keys whose name holds a date: no reader ever asks for an old one
    again. 30 days is far past their TTLs (20 h for insider data, 6 h for a
    fetch marker), so nothing live is touched. 9,598 insider rows and 11,792
    fetch markers had built up by Oct 2026, ~1,000 more a week.
    """
    cutoff = _utcnow() - timedelta(days=older_than_days)
    match = or_(*[ApiCache.cache_key.like(f"{p}%") for p in prefixes])
    with get_session() as session:
        if dry_run:
            return session.execute(select(func.count()).select_from(ApiCache)
                                   .where(match, ApiCache.fetched_at < cutoff)).scalar_one()
        result = session.execute(delete(ApiCache).where(match, ApiCache.fetched_at < cutoff))
        return result.rowcount or 0


# --------------------------------------------------------------------------
# Generic flags - for things like "is this endpoint gated on my current
# API plan", where re-discovering the answer means wasting a call on
# something already known to fail. Built on the same ApiCache table as
# get_or_fetch(), just read/written directly rather than wrapping a fetch.
# --------------------------------------------------------------------------

def get_flag(key: str, ttl_seconds: int | None = None) -> bool | None:
    """Returns the previously-stored flag, or None if it was never set, or
    if it's older than ttl_seconds (so a 'permanently' gated endpoint still
    gets periodically rechecked rather than being assumed dead forever)."""
    with get_session() as session:
        row = session.get(ApiCache, key)
        if row is None:
            return None
        if ttl_seconds is not None and _utcnow() - row.fetched_at >= timedelta(seconds=ttl_seconds):
            return None
        return bool(json.loads(row.value_json))


def set_flag(key: str, value: bool) -> None:
    with get_session() as session:
        row = session.get(ApiCache, key)
        payload = json.dumps(bool(value))
        if row is None:
            session.add(ApiCache(cache_key=key, value_json=payload, fetched_at=_utcnow()))
        else:
            row.value_json = payload
            row.fetched_at = _utcnow()


# Written by scripts/warm_cache.py when it finishes: {"session": ISO date of the
# latest closed US session it refreshed, "finished_at": ...}. The bot's morning
# run waits for it (scripts/run_bot._wait_for_warm_cache) instead of trusting the
# 15 minutes the schedule puts between the two jobs, which GitHub's start delays
# routinely erase.
WARM_DONE_KEY = "warm_cache:done"


def get_value(key: str, ttl_seconds: int | None = None) -> Any | None:
    """Read a JSON value stored via set_value(), or None if it was never
    stored (or is older than ttl_seconds). Generalizes get_flag() to any
    JSON-serializable payload — used e.g. to remember a validation IC so the
    projections page can reuse it without re-running the walk-forward."""
    with get_session() as session:
        row = session.get(ApiCache, key)
        if row is None:
            return None
        if ttl_seconds is not None and _utcnow() - row.fetched_at >= timedelta(seconds=ttl_seconds):
            return None
        return json.loads(row.value_json)


def set_value(key: str, value: Any) -> None:
    """Store a JSON-serializable value under `key` (upsert, timestamped)."""
    with get_session() as session:
        row = session.get(ApiCache, key)
        payload = json.dumps(value, default=str)
        if row is None:
            session.add(ApiCache(cache_key=key, value_json=payload, fetched_at=_utcnow()))
        else:
            row.value_json = payload
            row.fetched_at = _utcnow()
