"""
The market-cap correction (registry WS00-S1).

The engine's historical market cap is a split-adjusted close times a share count
as first reported (engine/screener_history.py:146). The two are on different
share bases whenever a split falls after the share count's date:

- a split AFTER the as-of date rewrites the adjusted close for that day (halves
  it, for a 2-for-1) while the share count is untouched, so market cap, P/E, P/B
  and P/S come out too low by the split factor. The engine could not have known
  about that split on the day: look-ahead.
- a split BETWEEN the share count's date and the as-of date leaves the count
  stale on the day itself. The split was public, so the count is scaled by it.

Corrected market cap = raw close on the as-of date x the share count x the
factor of any split after the count's date and on or before the as-of date.

`correction` returns k = corrected / engine. P/E, P/B and P/S are each market
cap over something, so each is corrected by multiplying by k (`scale`); nothing
else in the engine's reconstruction uses market cap.
"""
from __future__ import annotations

from datetime import date

from research.lab0 import splits

CAP_RATIOS = ("peTTM", "pbAnnual", "psTTM")


def correction(shares_series: list[dict], as_of: date, events: list[tuple[date, float]], *,
               raw_close: float | None, engine_close: float | None, share_date: str = "end") -> dict | None:
    """What to multiply the engine's market cap by on `as_of`, and why.

    shares_series  the name's first-filed share counts (pit["shares"])
    events         its splits, from splits.split_events
    raw_close      the unadjusted close on the engine's price day for `as_of`
    engine_close   the close the engine used that day
    share_date     which date the share count is taken to describe: its period
                   "end" (the registered rule) or the day it was "filed" (the
                   registered sensitivity)

    None when the engine had no share count or no price that day (it computed no
    market cap either)."""
    from engine import screener_history

    visible = screener_history._visible_quarters(shares_series or [], as_of)
    if not visible or not raw_close or not engine_close:
        return None
    fact = visible[-1]                                   # the one _latest_value returns
    counted_on = date.fromisoformat(fact[share_date])
    since = splits.factor_between(events, counted_on, as_of)
    return {
        "k": raw_close * since / engine_close,
        "split_after_as_of": splits.factor_after(events, as_of),
        "split_since_share_date": since,
        "shares": fact["value"],
        "share_end": date.fromisoformat(fact["end"]),
        "share_filed": date.fromisoformat(fact["filed"]),
    }


def scale(metrics: dict, k: float) -> dict:
    """A copy of `metrics` with the three market-cap ratios multiplied by `k`."""
    return {name: value * k if name in CAP_RATIOS else value for name, value in metrics.items()}
