"""
Shared "make sure this ticker's price history is cached, then give it to me
as a DataFrame" helper. Both engine/portfolio.py (value-over-time chart) and
engine/screener.py (momentum factor) need exactly this, so it lives here
once instead of being copy-pasted.
"""
from __future__ import annotations

import logging
import math
import os
from datetime import date, timedelta

import pandas as pd

from engine import cache
from engine.data_sources import yfinance_client

logger = logging.getLogger(__name__)

DEFAULT_SOURCE = "yfinance"   # the no-key fallback; canonical_source() decides the live default
# Market holidays and *today* are weekdays that never get a bar, so "any missing
# business day -> fetch" otherwise re-hits the network on every page load (and
# hangs when yfinance is blocked). Re-attempt a given end-date at most this often.
_FETCH_RETRY_TTL_SECONDS = 6 * 60 * 60
# If the cache already reaches within this many days of `end`, treat the trailing
# gap as holidays/weekend/today (never-fills) and DON'T fetch — this is what keeps
# a warm cache instant instead of chasing an unfetchable gap every render.
_STALE_TOLERANCE_DAYS = 4


def _yf_bars(ticker: str, start: date, end: date) -> list[dict]:
    try:
        return yfinance_client.get_historical_ohlcv(ticker, start, end)
    except Exception:
        return []


def _price_mode_key(ticker: str) -> str:
    return f"price_mode:{ticker.upper()}"


def _alpaca_bars(ticker: str, start: date, end: date) -> list[dict]:
    """Alpaca bars, in the SAME adjustment every time for a given ticker.

    The client picks split-adjusted or raw per fetch, and a window can pick
    differently from the next (alpaca_client.get_bars_and_mode) — HON came back
    doubled for four days in Aug 2025 that way. A "raw" decision is remembered
    here and handed back, so every later window agrees with it."""
    try:
        from engine.data_sources import alpaca_client
        if not alpaca_client.is_market_data_configured():
            return []
        remembered = cache.get_value(_price_mode_key(ticker))
        bars, used = alpaca_client.get_bars_and_mode(ticker, start, end, mode=remembered)
        if used != (remembered or "split"):
            cache.set_value(_price_mode_key(ticker), used)
        return bars
    except Exception:
        return []


_VALID_SOURCES = frozenset({"yfinance", "alpaca"})


def canonical_source() -> str:
    """The price provider to use, decided **identically in every environment** so
    a shared cache and repeated runs agree — this is what makes local and the
    deployed Space reconstruct the SAME series.

    Priority: an explicit ``PRICE_HISTORY_SOURCE`` env var wins (the test suite
    pins ``yfinance``); otherwise **Alpaca** whenever its keys are present, because
    it's the only source that works from a datacenter IP (Yahoo blocks those). So
    with Alpaca configured — true on your machine AND on the Space — both pick
    ``alpaca`` and read the very same cached rows. Falls back to yfinance only when
    Alpaca isn't configured (e.g. tests, or a user without Alpaca keys), where
    cross-environment parity isn't in play anyway.

    (Replaces the old ``PRICE_HISTORY_PREFER_ALPACA`` flag, whose asymmetry — set
    on the Space, unset locally — is exactly what made the two diverge.)"""
    explicit = os.environ.get("PRICE_HISTORY_SOURCE")
    if explicit and explicit.strip():
        chosen = explicit.strip().lower()
        return chosen if chosen in _VALID_SOURCES else DEFAULT_SOURCE
    try:
        from engine.data_sources import alpaca_client
        # Market-data access, not the user's own keys: a guest or a friend reads
        # prices with the app's pair (alpaca_client._market_data_keys), so every
        # visitor reads the same series rather than guests switching to Yahoo.
        if alpaca_client.is_market_data_configured():
            return "alpaca"
    except Exception:
        pass
    return DEFAULT_SOURCE


def _fetch_bars(ticker: str, start: date, end: date, source: str) -> list[dict]:
    if cache.is_stored_only():
        return []       # belt and braces: every fetch in this module comes through here
    """Daily OHLCV bars from EXACTLY ``source``'s provider. Fetching only the named
    provider (rather than falling back to the other) is deliberate: what we cache
    under a label must actually have come from that provider, or a *shared* cache
    would silently mix yfinance and Alpaca bars into one inconsistent series — the
    original cause of local vs online disagreeing. Dispatch resolves the fetcher by
    name at call time (not a table captured at import) so it stays test-patchable."""
    if source == "alpaca":
        # Alpaca doesn't adjust for spin-offs. The ones already applied to the
        # cached rows are applied here too, or a refetch would write the
        # unadjusted prices straight back over them (engine/spinoffs).
        from engine import spinoffs
        return spinoffs.adjust_bars(ticker, _alpaca_bars(ticker, start, end))
    return _yf_bars(ticker, start, end)


def ensure_cached(ticker: str, start: date, end: date, source: str | None = None) -> None:
    """Fetches and caches any business days in [start, end] we don't already have.
    A no-op once the range is covered; otherwise throttled (see above) so a
    holiday/today gap doesn't trigger a network call on every render."""
    if cache.is_stored_only():
        return          # a read-only viewer gets the bars that are stored and no fetch
    source = source or canonical_source()
    ticker = ticker.upper()
    cached_dates = cache.get_cached_price_dates(ticker, source, start, end)
    missing = set(pd.bdate_range(start=start, end=end).date) - cached_dates
    if not missing:
        return
    if cached_dates:
        _fill_older(ticker, start, min(cached_dates), source)
        _fill_holes(ticker, cached_dates, missing, source)
    newest = max(cached_dates) if cached_dates else None
    if newest is not None and (end - newest).days <= _STALE_TOLERANCE_DAYS:
        return  # cache is current within a few days; the gap is holidays/weekend/today
    attempt_key = f"pricefetch:{ticker}:{source}:{end.isoformat()}"
    if cache.get_value(attempt_key, ttl_seconds=_FETCH_RETRY_TTL_SECONDS) is not None:
        return  # tried this range's tail recently; the gap is almost certainly holidays/today
    cache.set_value(attempt_key, True)
    _store(ticker, source, _fetch_bars(ticker, start, end, source))


# How long "there is nothing older than this" is believed. A source that failed
# looks the same as one with no older data (both return []), so this expires.
_FLOOR_TTL_SECONDS = 30 * 24 * 60 * 60


def _fill_older(ticker: str, start: date, earliest: date, source: str) -> None:
    """Fetch the part of [start, …] that is OLDER than the cache holds.

    The freshness check below only looks at the newest bar, so once a ticker
    had recent bars a window reaching further back was never fetched: SPY was
    stored from 18 Jul 2025 only, and a 2-year backtest compared two years of a
    stock with fifteen months of SPY. A ticker listed after `start` has nothing
    older; that is remembered (pricefloor:) so it isn't asked for on every load.
    """
    if (earliest - start).days <= _STALE_TOLERANCE_DAYS:
        return
    floor_key = f"pricefloor:{ticker}:{source}"
    floor = cache.get_value(floor_key, ttl_seconds=_FLOOR_TTL_SECONDS)
    if floor and date.fromisoformat(floor) >= earliest:
        return                                   # already asked: nothing older exists
    # Reaches a few days INTO the stored rows, so the older bars can be checked
    # against them (_store): after a split they come back on a new price basis.
    bars = _fetch_bars(ticker, start, earliest + timedelta(days=_OVERLAP_DAYS), source)
    _store(ticker, source, bars)
    if not bars or min(b["date"] for b in bars) - start > timedelta(days=_STALE_TOLERANCE_DAYS):
        cache.set_value(floor_key, min([earliest] + [b["date"] for b in bars]).isoformat())


# --------------------------------------------------------------------------
# Holes: trading days missing INSIDE the stored history.
# --------------------------------------------------------------------------
# Days either side of a fetched stretch that are fetched with it, so the new
# bars overlap stored ones and can be checked against them (_store).
_OVERLAP_DAYS = 10


def _holes(cached_dates: set, missing: set) -> list[tuple[date, date]]:
    """Runs of TWO OR MORE missing business days between stored days.

    One missing weekday is a market holiday (about 9 a year) and never fills.
    The exchange has not closed two weekdays running since 2012, so a longer
    run inside the history is a hole. Measured on production (2 Dec 2026, 993
    tickers back to 2020): 306 such runs, all on the four tickers whose history
    was built from 10-day look-ups (KO, MSFT, PLTR, VEEV), none anywhere else."""
    lo, hi = min(cached_dates), max(cached_dates)
    runs: list[list[date]] = []
    for day in sorted(d for d in missing if lo < d < hi):
        prev = runs[-1][1] if runs else None
        if prev and ((day - prev).days == 1 or (prev.weekday() == 4 and (day - prev).days == 3)):
            runs[-1][1] = day
        else:
            runs.append([day, day])
    return [(a, b) for a, b in runs if a != b]


def _fill_holes(ticker: str, cached_dates: set, missing: set, source: str) -> None:
    """Fetch the days missing inside the stored history.

    ensure_cached only compared the oldest and the newest stored day with the
    window, so a hole between them was never fetched: KO and MSFT were missing
    330 trading days in 2021-2025, PLTR and VEEV 203. One request covers every
    hole in the window. A hole that stays empty (a stock that really did not
    trade) is asked for again only after the retry interval."""
    holes = _holes(cached_dates, missing)
    if not holes:
        return
    first, last = holes[0][0], holes[-1][1]
    attempt_key = f"pricehole:{ticker}:{source}:{first.isoformat()}:{last.isoformat()}"
    if cache.get_value(attempt_key, ttl_seconds=_FETCH_RETRY_TTL_SECONDS) is not None:
        return
    cache.set_value(attempt_key, True)
    pad = timedelta(days=_OVERLAP_DAYS)
    _store(ticker, source, _fetch_bars(ticker, first - pad, last + pad, source))


# --------------------------------------------------------------------------
# A fetch is checked against the rows already stored before it is saved.
# --------------------------------------------------------------------------
# Two closes for the same day are "the same price" within this. Split-adjusted
# bars carry no dividend adjustment, so a stored day does not drift: 35,000
# stored rows compared with a fresh pull (2 Dec 2026) matched to 0.5%, apart
# from the rows this check exists for.
_SAME_PRICE = 0.01
# A bar saved on its own day (or the next) may have been saved mid-session, so
# it is not evidence of what the close was.
_SETTLED_AFTER_DAYS = 2
# The one-day move that marks an unapplied split (alpaca_client.SPLIT_CLIFF_MOVE).
_CLIFF_MOVE = 0.35


def _conflict_key(ticker: str, source: str) -> str:
    return f"price_conflict:{ticker.upper()}:{source}"


def conflict(ticker: str, source: str | None = None) -> dict | None:
    """The fetch that was held back for `ticker`, or None. Set when a fetch
    disagrees with the stored rows and is not clearly the right one; cleared by
    the next fetch that is saved."""
    return cache.get_value(_conflict_key(ticker, source or canonical_source()))


def _settled(ticker: str, source: str, start: date | None = None,
             end: date | None = None) -> dict[date, float]:
    """Stored closes that were final when saved."""
    return {day: float(close) for day, close, fetched_at
            in cache.get_stored_closes(ticker, source, start, end)
            if close and (fetched_at.date() - day).days >= _SETTLED_AFTER_DAYS}


def _differs(bars: list[dict], stored: dict[date, float]) -> dict[date, float]:
    """{day: fetched close / stored close} where the two are not the same price."""
    out = {}
    for bar in bars:
        was = stored.get(bar["date"])
        if was and bar["close"] and abs(bar["close"] / was - 1.0) > _SAME_PRICE:
            out[bar["date"]] = bar["close"] / was
    return out


def _judge(bars: list[dict], stored: dict[date, float]) -> str:
    """Which series is right where a re-read of the whole history disagrees
    with the stored rows: "fetch", "stored" or "unclear".

    Both describe the same days, so they can only differ by a factor, and the
    factor only changes where one of them has a one-day jump the other lacks.
    The one WITHOUT the jump is the continuous series (the rule
    alpaca_client.get_bars_and_mode uses between raw and split-adjusted):

      * the same factor on every day: a split since the rows were stored, so
        the fetch is right and replaces them all (SNDK, 8-for-1);
      * the jump is in the stored rows: they were saved before a split was
        applied, so the fetch is right;
      * the jump is in the fetch: it came back unadjusted (DD, KLAC), so the
        stored rows stay;
      * anything else is unclear, and nothing is saved."""
    fetched = {b["date"]: float(b["close"]) for b in bars if b["close"]}
    days = sorted(d for d in stored if d in fetched)
    if not days:
        return "unclear"
    factor = {d: fetched[d] / stored[d] for d in days}
    steps = [(a, b) for a, b in zip(days, days[1:]) if abs(factor[b] / factor[a] - 1.0) > _SAME_PRICE]
    if not steps:
        f = factor[days[0]]
        if abs(math.log(f)) > math.log(1.0 + _CLIFF_MOVE):
            # Every stored day is off by one factor, and the fetch ITSELF jumps
            # by that factor on a day the stored rows don't reach: that is an
            # unadjusted split inside the fetch, not a new price basis.
            every = sorted(fetched)
            for a, b in zip(every, every[1:]):
                if abs(math.log(fetched[b] / fetched[a] * f)) < abs(math.log(f)) / 2:
                    return "unclear"
        return "fetch"
    verdicts = set()
    for a, b in steps:
        in_fetch = abs(math.log(fetched[b] / fetched[a]))
        in_stored = abs(math.log(stored[b] / stored[a]))
        if in_stored >= 2 * in_fetch:
            verdicts.add("fetch")
        elif in_fetch >= 2 * in_stored:
            verdicts.add("stored")
        else:
            return "unclear"
    return verdicts.pop() if len(verdicts) == 1 else "unclear"


def _store(ticker: str, source: str, bars: list[dict]) -> int:
    """Save fetched bars, unless they disagree with the rows already stored.
    Returns the number of bars saved.

    Each fetch used to be written straight over whatever was there, and only
    over the days it covered. Two things went wrong that way (production,
    measured 2 Dec 2026):

      * SNDK split 8-for-1 on 20 Nov 2026. The nightly job re-reads 400 days,
        so the 169 older rows kept their pre-split price: an 87.5% one-day fall.
      * One weekly fetch of KLAC (15 Nov) and one of DD (29 Nov) came back from
        Alpaca unadjusted and replaced good rows; DD scored momentum 100 on it.

    So: when a fetch and the settled rows it overlaps are the same prices, it is
    saved as before. When they are not, the whole stored history is read again
    in one request and judged (_judge). If the fetch is right it replaces every
    stored row, which is what carries a split back past the window. If the
    stored rows are right, or it can't be told, nothing is saved and the ticker
    is flagged (`conflict`) and logged as an error."""
    if not bars:
        return 0
    ticker = ticker.upper()
    days = [b["date"] for b in bars]
    off = _differs(bars, _settled(ticker, source, min(days), max(days)))
    if off:
        stored = _settled(ticker, source)
        bars = _fetch_bars(ticker, min(min(stored), min(days)), max(max(stored), max(days)), source)
        verdict = _judge(bars, stored)
        if verdict != "fetch":
            ratios = sorted(off.values())
            message = (f"{ticker}: fetched prices for {min(off)}..{max(off)} are x{ratios[len(ratios) // 2]:.3f} "
                       f"of the {len(off)} stored rows for those days, and "
                       + ("the fetch has a one-day jump the stored rows don't (unadjusted?)"
                          if verdict == "stored" else "it is not clear which is right")
                       + ". Nothing was saved; the stored rows are unchanged.")
            logger.error("price conflict: %s", message)
            cache.set_value(_conflict_key(ticker, source),
                            {"message": message, "days": len(off), "verdict": verdict})
            return 0
        logger.warning("prices: %s re-read in full (%d bars): %d stored rows were on another price basis",
                       ticker, len(bars), len(off))
    cache.save_price_bars(ticker, source, bars)
    if cache.get_value(_conflict_key(ticker, source)) is not None:
        cache.set_value(_conflict_key(ticker, source), None)
    return len(bars)


def refresh(ticker: str, start: date, end: date, source: str | None = None) -> int:
    """Fetch [start, end] and cache it **unconditionally**, bypassing the
    ensure_cached freshness/holiday guard. For the scheduled warm job (which
    *wants* the day's new bar) and any forced refresh. Returns bars saved: 0
    when the fetch disagreed with the stored rows and was held back (_store)."""
    if cache.is_stored_only():
        return 0        # a read-only viewer never fetches
    source = source or canonical_source()
    return _store(ticker.upper(), source, _fetch_bars(ticker.upper(), start, end, source))


def get_history_df(ticker: str, start: date, end: date, source: str | None = None) -> pd.DataFrame:
    """Returns a DataFrame indexed by date with open/high/low/close/volume
    columns, calling ensure_cached() first. Empty DataFrame if nothing's
    available (bad ticker, no network, etc) - callers should treat that as
    'no data', not an error."""
    source = source or canonical_source()
    ensure_cached(ticker, start, end, source)
    history = cache.get_price_history(ticker, source, start, end)
    if not history:
        return pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    df = pd.DataFrame(history).set_index("date").sort_index()
    return df


def window(df: pd.DataFrame, start: date, end: date) -> pd.DataFrame:
    """Slice an already-loaded history frame to [start, end] — no DB round trip.

    The point is egress. A walk-forward scores one ticker at ~57 monthly dates
    and each date wants a 400-day momentum window, so consecutive dates overlap
    by ~93%. Re-querying per date pulled the same rows out of Postgres a dozen
    times over (~8M rows a run across the S&P 500); fetching the span once and
    slicing it here reads ~630k instead."""
    if df is None or df.empty:
        return df
    return df[[start <= d <= end for d in df.index]]


def close_on_or_before(ticker: str, day: date, source: str | None = None,
                       df: pd.DataFrame | None = None) -> float | None:
    """The last close at or before `day`, or None if there isn't one.

    The 10-day lookback covers weekends, holidays and — when `day` is today —
    the fact that today's bar doesn't exist until the close. Used anywhere a
    price has to be pinned to a calendar date the market may not have traded on
    (validation's forward returns, the watchlist's since-added baseline).

    Pass `df` to answer from a frame the caller already holds; `ticker` is then
    only used if that frame turns out to be empty."""
    if df is None:
        df = get_history_df(ticker, day - timedelta(days=10), day, source=source)
    if df is None or df.empty or "close" not in df.columns:
        return None
    closes = df[[d <= day for d in df.index]]["close"]
    return float(closes.iloc[-1]) if len(closes) else None


MARKET_CALENDAR_TICKER = "SPY"


def trading_days(start: date, end: date, source: str | None = None) -> list[date]:
    """The days the market traded in [start, end]: the dates SPY has a bar for.

    Weekdays are not trading days — about 9 a year are holidays, and today has
    no bar until the close. Anything that annualises over 252 trading days, or
    reads daily returns, should run on these rather than pd.bdate_range, which
    turns each holiday into a flat day. Empty when SPY can't be read; callers
    then fall back to weekdays."""
    try:
        source = source or canonical_source()
        ensure_cached(MARKET_CALENDAR_TICKER, start, end, source)
        days = sorted({b["date"] for b in cache.get_price_history(MARKET_CALENDAR_TICKER, source, start, end)})
    except Exception:
        return []
    # A calendar that starts or stops well inside the window would quietly
    # shorten it — a 2Y Health view measured over 15 months. Weekdays instead.
    if not days or (days[0] - start).days > 7 or (end - days[-1]).days > 7:
        return []
    return days


def price_series(ticker: str, start: date, end: date, business_days, source: str | None = None) -> pd.Series:
    """Close prices reindexed onto `business_days`, forward/back-filled to
    cover gaps (weekends already excluded by using business days; holidays
    and short histories are covered by the fill). Returns 0.0 throughout if
    nothing's available."""
    source = source or canonical_source()
    ensure_cached(ticker, start, end, source)
    history = cache.get_price_history(ticker, source, start, end)
    if not history:
        return pd.Series(0.0, index=business_days)
    price_by_date = {h["date"]: h["close"] for h in history}
    series = pd.Series([price_by_date.get(d) for d in business_days], index=business_days, dtype="float64")
    return series.ffill().bfill().fillna(0.0)
