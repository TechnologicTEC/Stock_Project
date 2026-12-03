"""
Forward returns that cope with a name that stops trading.

For a name that trades throughout, this is the engine's own number
(screener_validation.forward_return_pct): last close at or before the as-of
date, to last close at or before the end of the horizon.

The engine's function, handed a frame, puts no limit on how old "the last
close" may be. For a past index member that was taken over or failed, that
would price the entry off a stale close and could not say the name had gone. So
here (registry WS00-U4):

- the entry must be a close within `max_entry_gap_days` up to the as-of date,
  or there is no return;
- a name with no bar in the last `gone_after_trading_days` trading days of the
  horizon is gone, and its return runs to its last traded close;
- a horizon that runs past the end of the market calendar is unfinished: no
  return, and the name is not called gone.

Two horizons: calendar days from an as-of date (`forward_return`, the stored
validation's convention) and trading days from an entry day
(`forward_return_td`, the monthly grid from `month_starts`).
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from datetime import date, timedelta

# A horizon may end on a weekend or holiday just after the calendar's last day.
_CALENDAR_END_SLACK_DAYS = 3


def forward_return(prices, as_of: date, horizon_days: int, trading_days: list[date], *,
                   max_entry_gap_days: int = 10, gone_after_trading_days: int = 5) -> dict:
    """{"return_pct", "gone", "last_trade"} for one name over `horizon_days`
    calendar days from `as_of`.

    prices        daily bars indexed by date with a `close` column (may be empty)
    trading_days  the market's own trading days, covering the horizon (SPY's bars)
    """
    end = as_of + timedelta(days=horizon_days)
    unfinished = end > trading_days[-1] + timedelta(days=_CALENDAR_END_SLACK_DAYS)
    return _between(prices, as_of, end, trading_days, unfinished, max_entry_gap_days, gone_after_trading_days)


def forward_return_td(prices, entry_day: date, n_trading_days: int, trading_days: list[date], *,
                      max_entry_gap_days: int = 10, gone_after_trading_days: int = 5) -> dict:
    """The same, from the close of `entry_day` to the close `n_trading_days`
    trading days later. `entry_day` must be one of `trading_days`."""
    i = bisect_left(trading_days, entry_day)
    if i == len(trading_days) or trading_days[i] != entry_day:
        raise ValueError(f"{entry_day} is not a trading day")
    unfinished = i + n_trading_days >= len(trading_days)
    end = trading_days[i + n_trading_days] if not unfinished else trading_days[-1]
    return _between(prices, entry_day, end, trading_days, unfinished, max_entry_gap_days, gone_after_trading_days)


def month_starts(trading_days: list[date], start: date, end: date) -> list[tuple[date, date]]:
    """[(information date, entry day)] for the monthly grid: the entry day is the
    first trading day of a month and the information date is the trading day
    before it. Only pairs whose information date is inside [start, end]."""
    out = []
    for before, day in zip(trading_days, trading_days[1:]):
        if (day.year, day.month) != (before.year, before.month) and start <= before <= end:
            out.append((before, day))
    return out


def _between(prices, entry_day: date, end: date, trading_days: list[date], unfinished: bool,
             max_entry_gap_days: int, gone_after_trading_days: int) -> dict:
    if prices is None or prices.empty or "close" not in prices.columns:
        return {"return_pct": None, "gone": False, "last_trade": None}
    closes = prices["close"].dropna().sort_index()
    days = list(closes.index)
    last_trade = days[-1]
    if unfinished:
        return {"return_pct": None, "gone": False, "last_trade": last_trade}

    at_entry = bisect_right(days, entry_day)
    if not at_entry or days[at_entry - 1] < entry_day - timedelta(days=max_entry_gap_days):
        return {"return_pct": None, "gone": last_trade < entry_day, "last_trade": last_trade}

    first = bisect_right(trading_days, entry_day)
    final_days = trading_days[first:bisect_right(trading_days, end)][-gone_after_trading_days:]
    gone = bool(final_days) and last_trade < final_days[0]

    entry = float(closes.iloc[at_entry - 1])
    exit_ = float(closes.iloc[bisect_right(days, end) - 1])
    if not entry or not exit_:
        return {"return_pct": None, "gone": gone, "last_trade": last_trade}
    return {"return_pct": (exit_ / entry - 1.0) * 100.0, "gone": gone, "last_trade": last_trade}
