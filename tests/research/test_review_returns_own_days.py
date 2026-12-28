"""The review of the returns fixes: the reviewer's own arithmetic of a day (research/reviews/returns/own_days.py). It imports nothing of the lab's but its paths."""
from datetime import date

import pytest

from research.reviews.returns import own_days


def test_a_number_is_read_as_written_in_a_filing():
    assert own_days.number("1/3") == pytest.approx(1 / 3)
    assert own_days.number("2.02/1.03119") == pytest.approx(1.958902)
    assert own_days.number("0.8824") == 0.8824
    assert own_days.number("") == 0.0


def test_a_holders_day_is_what_one_old_share_became_over_the_close_before():
    # Pentair, 1 May 2018: one nVent share at 22.72 for each share; 67.28 the day before, 44.82 on the day
    assert own_days.holders_day(67.28, 44.82, handed=[(1.0, 22.72)]) == pytest.approx(67.54 / 67.28)
    # three old shares became one new one and one share of the company handed out
    assert own_days.holders_day(30.0, 75.0, new_shares=1 / 3, handed=[(1 / 3, 24.0)]) == pytest.approx(33.0 / 30.0)
    # cash for one old share
    assert own_days.holders_day(100.0, 60.0, cash=43.0) == pytest.approx(1.03)


def test_the_vendors_way_takes_the_dividend_out_of_the_close_before():
    assert own_days.vendors_day(100.0, 90.0, cash=10.0) == pytest.approx(1.0)
    assert own_days.vendors_day(100.0, 100.0, new_shares=1.05, cash=0.25) == pytest.approx(105.0 / 99.75)


def test_the_day_without_a_dividend_is_counted_back_from_the_record_day_by_the_rule_of_its_time():
    days = [date(2016, 12, d) for d in (1, 2, 5, 6, 7)]
    assert own_days.ex_day(date(2016, 12, 6), days) == date(2016, 12, 2)          # three days to settle: two trading days before
    later = [date(2017, 11, d) for d in (7, 8, 9, 10, 13)]
    assert own_days.ex_day(date(2017, 11, 10), later) == date(2017, 11, 9)        # two days to settle, from 5 Sep 2017
    now = [date(2024, 12, d) for d in (2, 3, 4)]
    assert own_days.ex_day(date(2024, 12, 3), now) == date(2024, 12, 3)           # one day to settle, from 28 May 2024


def test_a_move_against_the_market_is_in_points_of_the_days_middle_move():
    assert own_days.against(0.95, 1.01) == pytest.approx(-5.94, abs=0.01)
