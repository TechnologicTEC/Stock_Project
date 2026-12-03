"""research/lab0/bot_audit.py: the arithmetic behind the live bot audit (WS00-BT part A)."""
from datetime import date, datetime, timezone

import pytest

from research.lab0 import bot_audit

SESSIONS = {date(2026, 11, 2), date(2026, 11, 3), date(2026, 11, 4)}   # Mon-Wed


def utc(*args):
    return datetime(*args, tzinfo=timezone.utc)


# --- cost of a fill against the open ------------------------------------------

def test_a_buy_filled_above_the_open_is_a_cost():
    assert bot_audit.fill_cost_bps("buy", 100.10, 100.00) == pytest.approx(10.0)


def test_a_buy_filled_below_the_open_is_a_gain():
    assert bot_audit.fill_cost_bps("buy", 99.90, 100.00) == pytest.approx(-10.0)


def test_a_sell_filled_below_the_open_is_a_cost():
    assert bot_audit.fill_cost_bps("sell", 99.90, 100.00) == pytest.approx(10.0)


def test_a_sell_filled_above_the_open_is_a_gain():
    assert bot_audit.fill_cost_bps("sell", 100.10, 100.00) == pytest.approx(-10.0)


def test_fill_cost_refuses_an_open_that_is_missing_or_zero():
    assert bot_audit.fill_cost_bps("buy", 100.0, None) is None
    assert bot_audit.fill_cost_bps("buy", 100.0, 0.0) is None


# --- was the market open when the order was placed ----------------------------

def test_an_order_placed_after_the_close_was_placed_while_closed():
    # 21:45 UTC on 2 Nov 2026 is 4:45pm in New York (winter time).
    assert bot_audit.market_was_open(utc(2026, 11, 2, 21, 45), SESSIONS) is False


def test_an_order_placed_before_the_bell_was_placed_while_closed():
    # 12:30 UTC is 7:30am in New York.
    assert bot_audit.market_was_open(utc(2026, 11, 3, 12, 30), SESSIONS) is False


def test_an_order_placed_mid_session_was_placed_while_open():
    # 16:00 UTC is 11:00am in New York.
    assert bot_audit.market_was_open(utc(2026, 11, 3, 16, 0), SESSIONS) is True


def test_the_opening_bell_itself_counts_as_open_and_the_closing_bell_as_closed():
    assert bot_audit.market_was_open(utc(2026, 11, 3, 14, 30), SESSIONS) is True
    assert bot_audit.market_was_open(utc(2026, 11, 3, 21, 0), SESSIONS) is False


def test_a_weekday_that_is_not_a_session_is_closed_all_day():
    # Thursday 5 Nov is not in SESSIONS: a holiday as far as this calendar goes.
    assert bot_audit.market_was_open(utc(2026, 11, 5, 16, 0), SESSIONS) is False


def test_summer_time_is_followed():
    # 1 Sep 2026: New York is UTC-4, so 13:45 UTC is 9:45am, after the bell.
    assert bot_audit.market_was_open(utc(2026, 9, 1, 13, 45), {date(2026, 9, 1)}) is True


def test_the_session_of_a_fill_is_its_new_york_date():
    # 00:30 UTC on 4 Nov is still 3 Nov in New York.
    assert bot_audit.session_of(utc(2026, 11, 4, 0, 30)) == date(2026, 11, 3)


def test_seconds_after_the_bell():
    assert bot_audit.seconds_after_open(utc(2026, 11, 3, 14, 30, 45)) == pytest.approx(45.0)


# --- summaries ------------------------------------------------------------------

def test_cost_summary_weights_by_dollars_and_reports_the_share_within_a_basis_point():
    fills = [{"bps": 0.5, "dollars": 100.0}, {"bps": 20.0, "dollars": 300.0}]
    out = bot_audit.cost_summary(fills)
    assert out["n"] == 2
    assert out["mean_bps"] == pytest.approx(10.25)
    assert out["median_bps"] == pytest.approx(10.25)
    assert out["dollar_weighted_bps"] == pytest.approx((0.5 * 100 + 20 * 300) / 400)
    assert out["share_within_1bp"] == pytest.approx(0.5)
    assert out["dollars_lost"] == pytest.approx(0.5 / 1e4 * 100 + 20 / 1e4 * 300)


def test_cost_summary_of_nothing_says_so():
    assert bot_audit.cost_summary([]) == {"n": 0}


def test_turnover_is_dollars_traded_over_average_equity():
    assert bot_audit.turnover([1000.0, 500.0, 500.0], [10000.0, 10000.0]) == pytest.approx(0.2)


def test_annualised_volatility_of_a_flat_curve_is_zero():
    assert bot_audit.annualised_volatility([100.0, 100.0, 100.0]) == 0.0


def test_annualised_volatility_scales_daily_moves_by_root_252():
    values = [100.0, 101.0, 100.0, 101.0, 100.0]
    from statistics import stdev
    daily = [values[i + 1] / values[i] - 1 for i in range(4)]
    assert bot_audit.annualised_volatility(values) == pytest.approx(stdev(daily) * 252 ** 0.5)


def test_growth_between_two_sessions_uses_the_values_on_those_sessions():
    series = {date(2026, 9, 1): 100.0, date(2026, 9, 2): 110.0, date(2026, 9, 3): 121.0}
    assert bot_audit.growth(series, date(2026, 9, 1), date(2026, 9, 3)) == pytest.approx(0.21)


def test_growth_refuses_a_session_that_is_missing_rather_than_using_a_neighbour():
    series = {date(2026, 9, 1): 100.0, date(2026, 9, 3): 121.0}
    with pytest.raises(KeyError):
        bot_audit.growth(series, date(2026, 9, 2), date(2026, 9, 3))
