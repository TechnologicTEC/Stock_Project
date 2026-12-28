"""The second half of the returns (28 Dec 2026): every key day held to part B's last save."""
import pandas as pd
import pytest

from research.workstreams.phase_2 import returns_d_same as same_days


def days(**changes):
    rows = [{"key": "A", "day": "d1", "returns": 1.01, "momentum": 1.0, "count": 1.0}, {"key": "A", "day": "d2", "returns": None, "momentum": 0.5, "count": 2.0}]
    return pd.DataFrame([{**rows[0], **changes}, rows[1]])


def test_the_same_days_hold_and_a_figure_missing_on_both_sides_is_the_same():
    got = same_days.same(days(), days())
    assert same_days.holds(got) and got["differ"] == {"returns": 0, "momentum": 0, "count": 0}


@pytest.mark.parametrize("figure", ["returns", "momentum", "count"])
def test_the_smallest_difference_is_a_difference(figure):
    old = days()
    got = same_days.same(old, days(**{figure: old.loc[0, figure] * (1 + 1e-15)}))
    assert not same_days.holds(got) and got["differ"][figure] == 1 and got["first"][0]["key"] == "A"


def test_a_figure_gone_and_a_day_gone_are_differences():
    assert not same_days.holds(same_days.same(days(), days(returns=None)))
    got = same_days.same(days(), days().iloc[:1])
    assert got["on_one_side_alone"] == 1 and not same_days.holds(got)
