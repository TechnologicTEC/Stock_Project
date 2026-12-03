"""
Forward returns that cope with a name that stops trading.

The engine's forward_return_pct (screener_validation.py:80) is right for a name
that trades throughout. Handed a frame, it takes "the last close at or before"
each end with no limit on how old that close is. For a name that was taken over
or failed, that prices the entry off a stale close and cannot say the name went.

The rule here is the registered one (WS00-U4): the entry must be a recent close;
a name with no bar in the last five trading days of the horizon is gone, and its
return runs to its last traded close.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import pytest

from engine import screener_validation as validation
from research.lab0 import returns

DAYS = list(pd.bdate_range("2023-01-02", "2023-12-29").date)


def _frame(days, start=100.0, step=0.5):
    return pd.DataFrame({"close": [start + step * i for i in range(len(days))]}, index=days)


def test_a_name_that_trades_throughout_gets_the_engines_own_return():
    prices = _frame(DAYS)
    for as_of in (date(2023, 2, 1), date(2023, 3, 4), date(2023, 6, 30)):   # 4 Mar is a Saturday
        got = returns.forward_return(prices, as_of, 91, DAYS)

        assert got["return_pct"] == pytest.approx(validation.forward_return_pct("X", as_of, 91, prices))
        assert got["gone"] is False


def test_a_name_taken_over_inside_the_horizon_returns_to_its_last_close_and_is_marked_gone():
    last = date(2023, 3, 15)
    prices = _frame([d for d in DAYS if d <= last])
    as_of = date(2023, 2, 1)

    got = returns.forward_return(prices, as_of, 91, DAYS)

    entry, exit_ = prices["close"][as_of], prices["close"][last]
    assert got == {"return_pct": pytest.approx((exit_ / entry - 1) * 100), "gone": True, "last_trade": last}


def test_a_name_that_stops_within_the_last_five_trading_days_is_not_gone():
    as_of = date(2023, 2, 1)
    end = as_of + timedelta(days=91)                       # 3 May 2023
    horizon_days = [d for d in DAYS if d <= end]
    prices = _frame([d for d in DAYS if d <= horizon_days[-5]])   # last bar: 5th-last trading day

    assert returns.forward_return(prices, as_of, 91, DAYS)["gone"] is False

    prices = _frame([d for d in DAYS if d <= horizon_days[-6]])   # one day earlier: no bar in the last 5
    assert returns.forward_return(prices, as_of, 91, DAYS)["gone"] is True


def test_no_return_when_the_entry_price_is_stale():
    prices = _frame([d for d in DAYS if d <= date(2023, 3, 15)])

    got = returns.forward_return(prices, date(2023, 4, 3), 91, DAYS)   # 19 days after the last bar

    assert got == {"return_pct": None, "gone": True, "last_trade": date(2023, 3, 15)}


def test_no_return_before_the_name_has_any_price():
    prices = _frame([d for d in DAYS if d >= date(2023, 6, 1)])

    assert returns.forward_return(prices, date(2023, 2, 1), 91, DAYS)["return_pct"] is None


def test_no_return_from_an_empty_frame():
    empty = pd.DataFrame(columns=["open", "high", "low", "close", "volume"])

    assert returns.forward_return(empty, date(2023, 2, 1), 91, DAYS) == {
        "return_pct": None, "gone": False, "last_trade": None}


def test_no_return_when_the_horizon_has_not_finished():
    prices = _frame(DAYS)

    # the market's own calendar ends 29 Dec 2023; a horizon running past it is unfinished,
    # which is not the same thing as the name having gone
    got = returns.forward_return(prices, date(2023, 11, 1), 91, DAYS)

    assert got["return_pct"] is None and got["gone"] is False


# --- the monthly grid: trading-day horizons from the first trading day --------

def test_month_starts_pairs_the_prior_close_with_the_first_trading_day():
    got = returns.month_starts(DAYS, date(2023, 2, 1), date(2023, 6, 30))

    # (information as of, entered at the close of). The information date must be in the window:
    # 31 Jan is before it, so February's entry is left out; 30 June is the last one in.
    assert got == [(date(2023, 2, 28), date(2023, 3, 1)), (date(2023, 3, 31), date(2023, 4, 3)),
                   (date(2023, 4, 28), date(2023, 5, 1)), (date(2023, 5, 31), date(2023, 6, 1)),
                   (date(2023, 6, 30), date(2023, 7, 3))]


def test_a_trading_day_horizon_runs_from_the_entry_close_to_the_close_n_trading_days_on():
    prices = _frame(DAYS)
    entry = date(2023, 3, 1)
    exit_day = DAYS[DAYS.index(entry) + 21]

    got = returns.forward_return_td(prices, entry, 21, DAYS)

    assert got == {"return_pct": pytest.approx((prices["close"][exit_day] / prices["close"][entry] - 1) * 100),
                   "gone": False, "last_trade": DAYS[-1]}


def test_a_trading_day_horizon_past_the_calendar_is_unfinished_not_gone():
    got = returns.forward_return_td(_frame(DAYS), DAYS[-10], 21, DAYS)

    assert got["return_pct"] is None and got["gone"] is False


def test_a_name_that_stops_inside_a_trading_day_horizon_returns_to_its_last_close():
    last = date(2023, 3, 15)
    prices = _frame([d for d in DAYS if d <= last])

    got = returns.forward_return_td(prices, date(2023, 3, 1), 21, DAYS)

    assert got == {"return_pct": pytest.approx((prices["close"][last] / prices["close"][date(2023, 3, 1)] - 1) * 100),
                   "gone": True, "last_trade": last}


def test_a_trading_day_horizon_needs_a_recent_entry_close():
    prices = _frame([d for d in DAYS if d <= date(2023, 2, 10)])

    assert returns.forward_return_td(prices, date(2023, 3, 1), 21, DAYS)["return_pct"] is None


def test_the_entry_day_must_be_a_trading_day():
    with pytest.raises(ValueError, match="not a trading day"):
        returns.forward_return_td(_frame(DAYS), date(2023, 3, 4), 21, DAYS)     # a Saturday
