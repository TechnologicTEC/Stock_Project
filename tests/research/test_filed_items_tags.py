"""
Whether the tags listed for one item mean the same thing (research/workstreams/phase_2/filed_items_tags.py): how two tags
are held to each other, on made-up facts. No data file is read here.
"""
from __future__ import annotations

import pytest

from research.workstreams.phase_2 import filed_items_tags as tags


def _flow(start, end, val, filed):
    return {"start": start, "end": end, "val": val, "filed": filed, "form": "10-Q", "accn": "a"}


def _balance(end, val, filed):
    return {"end": end, "val": val, "filed": filed, "form": "10-Q", "accn": "a"}


def test_a_period_is_its_start_and_its_end_and_keeps_its_first_filed_value():
    rows = [_flow("2020-01-01", "2020-12-31", 90.0, "2022-02-01"), _flow("2020-01-01", "2020-12-31", 100.0, "2021-02-01"),
            _flow("2020-10-01", "2020-12-31", 30.0, "2021-02-01")]

    assert tags.first_filed(rows, flow=True) == {("2020-01-01", "2020-12-31"): 100.0, ("2020-10-01", "2020-12-31"): 30.0}


def test_a_balance_is_told_by_its_day_alone():
    assert tags.first_filed([_balance("2020-12-31", 5.0, "2021-02-01")], flow=False) == {(None, "2020-12-31"): 5.0}


def test_a_length_no_twelve_months_is_made_from_is_left_out():
    """One month and two years are left out; a quarter, a part of a year and a year stay."""
    rows = [_flow("2020-12-01", "2020-12-31", 1.0, "2021-02-01"), _flow("2019-01-01", "2020-12-31", 2.0, "2021-02-01"),
            _flow("2020-10-01", "2020-12-31", 3.0, "2021-02-01"), _flow("2020-01-01", "2020-09-30", 4.0, "2021-02-01"),
            _flow("2020-01-01", "2020-12-31", 5.0, "2021-02-01")]

    assert sorted(tags.first_filed(rows, flow=True).values()) == [3.0, 4.0, 5.0]


def test_a_fact_filed_outside_the_window_is_left_out():
    rows = [_balance("2014-09-30", 1.0, "2014-11-01"), _balance("2020-12-31", 2.0, "2021-02-01"), _balance("2024-06-30", 3.0, "2024-08-01")]

    assert tags.first_filed(rows, flow=False) == {(None, "2020-12-31"): 2.0}


def test_only_the_same_period_is_compared():
    first = {("2020-01-01", "2020-12-31"): 100.0, ("2021-01-01", "2021-12-31"): 100.0}
    other = {("2020-01-01", "2020-12-31"): 125.0, ("2020-10-01", "2020-12-31"): 30.0}

    assert tags.differences(first, other) == [pytest.approx(0.2)]           # a share of the larger; above 0: the other is larger


def test_the_sign_says_which_is_larger_and_two_zeros_agree():
    assert tags.differences({"a": 100.0}, {"a": 80.0}) == [pytest.approx(-0.2)]
    assert tags.differences({"a": 0.0}, {"a": 0.0}) == [0.0]
    assert tags.differences({"a": 0.0}, {"a": 5.0}) == [1.0]
    assert tags.differences({"a": 100.0}, {}) == []


def test_a_loss_beside_a_smaller_loss_is_the_smaller_number():
    assert tags.differences({"a": -80.0}, {"a": -100.0}) == [pytest.approx(-0.2)]


def test_the_tally_counts_periods_and_companies():
    got = tags.tally({"one": [0.0, 0.005, 0.0], "two": [0.5, 0.02, 0.0], "three": []})

    assert got == {"companies": 2, "periods": 6, "off_by_over_1_percent": 33.3, "off_by_over_10_percent": 16.7, "other_is_larger": 33.3,
                   "other_is_smaller": 0.0, "companies_mostly_off": 1}


def test_a_tally_of_nothing_says_nothing():
    got = tags.tally({"one": []})

    assert got["companies"] == 0 and got["periods"] == 0 and got["off_by_over_1_percent"] is None


@pytest.mark.parametrize("companies, off, expected", [(20, 5.1, "differ"), (20, 5.0, "agree"), (19, 60.0, "too few to say"), (0, None, "too few to say")])
def test_the_flag_is_the_rule_as_written(companies, off, expected):
    assert tags.flagged({"companies": companies, "off_by_over_1_percent": off}) == expected


def test_a_made_figure_is_of_one_period_or_is_not_made():
    revenue = {("2020-01-01", "2020-12-31"): 100.0, ("2020-10-01", "2020-12-31"): 30.0}
    cost = {("2020-01-01", "2020-12-31"): 60.0, ("2020-07-01", "2020-12-31"): 35.0}

    assert tags.less(revenue, cost) == {("2020-01-01", "2020-12-31"): 40.0}


def test_a_change_of_tag_is_counted_between_months_that_both_have_one():
    assert tags.tag_changes([0, 0, 1, 1, None, 0]) == (1, 3)                # one change in three pairs of months with a tag in both
    assert tags.tag_changes([None, None]) == (0, 0)
