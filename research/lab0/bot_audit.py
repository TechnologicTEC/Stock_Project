"""
Arithmetic for the live bot audit (WS00-BT part A). Pure functions: numbers and
dates in, numbers out. The audit script decides what to feed them.

Sign convention for a fill's cost, in basis points of the opening price:
POSITIVE means worse for the bot (a buy above the open, a sell below it).

"Open" and "closed" are judged on the New York clock, 9:30am to 4:00pm, on the
sessions of the broker's own calendar. Half days are treated as full days: an
order placed after an early close would be called "open" here. That is stated,
not handled; there was one half day in the window (27 Nov 2026).
"""
from __future__ import annotations

from datetime import date, datetime, time
from statistics import median, stdev
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
OPENING_BELL = time(9, 30)
CLOSING_BELL = time(16, 0)
TRADING_DAYS = 252


def fill_cost_bps(side: str, fill_price: float, open_price: float | None) -> float | None:
    """Cost of a fill against the session's open, in basis points; positive is
    worse for the bot. None when there is no open to compare with."""
    if not open_price:
        return None
    gap = (float(fill_price) / float(open_price) - 1.0) * 1e4
    return gap if side.lower() == "buy" else -gap


def session_of(moment: datetime) -> date:
    """The New York calendar date of a moment."""
    return moment.astimezone(NY).date()


def market_was_open(moment: datetime, sessions: set[date]) -> bool:
    """Was the regular session open at `moment`? Open at the opening bell,
    closed at the closing bell."""
    local = moment.astimezone(NY)
    return local.date() in sessions and OPENING_BELL <= local.time() < CLOSING_BELL


def seconds_after_open(moment: datetime) -> float:
    """Seconds between that New York day's 9:30am bell and `moment`."""
    local = moment.astimezone(NY)
    bell = datetime.combine(local.date(), OPENING_BELL, tzinfo=NY)
    return (local - bell).total_seconds()


def cost_summary(fills: list[dict]) -> dict:
    """Summary of graded fills, each {"bps", "dollars"}."""
    if not fills:
        return {"n": 0}
    bps = [f["bps"] for f in fills]
    dollars = [f["dollars"] for f in fills]
    return {
        "n": len(fills),
        "mean_bps": sum(bps) / len(bps),
        "median_bps": median(bps),
        "dollar_weighted_bps": sum(b * d for b, d in zip(bps, dollars)) / sum(dollars),
        "share_within_1bp": sum(1 for b in bps if abs(b) <= 1.0) / len(bps),
        "dollars_lost": sum(b / 1e4 * d for b, d in zip(bps, dollars)),
        "worst_bps": max(bps),
        "best_bps": min(bps),
    }


def turnover(traded_dollars: list[float], equities: list[float]) -> float:
    """Dollars traded divided by average equity."""
    return sum(abs(d) for d in traded_dollars) / (sum(equities) / len(equities))


def annualised_volatility(values: list[float]) -> float:
    """Standard deviation of daily returns, scaled to a year."""
    daily = [values[i + 1] / values[i] - 1.0 for i in range(len(values) - 1)]
    if len(daily) < 2:
        return 0.0
    return stdev(daily) * TRADING_DAYS ** 0.5


def growth(series: dict, start: date, end: date) -> float:
    """Growth from the value on `start` to the value on `end`. Raises KeyError
    if either session is missing: a neighbouring day is a different question."""
    return float(series[end]) / float(series[start]) - 1.0
