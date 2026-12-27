"""
Which workstream next (research/workstreams/phase_2/next_workstream_chances.py): the arithmetic, on made-up figures,
and the shape of the committed table of ideas. No recorded report is read here.
"""
from __future__ import annotations

import math

import pytest

from research.workstreams.phase_2 import next_workstream_chances as nxt


def test_the_conversion_is_the_slope_through_zero_and_is_used_only_near_a_line():
    near = nxt.conversion([(0.01, 0.25), (0.02, 0.50), (-0.01, -0.25), (0.03, 0.75)])
    assert near["slope"] == pytest.approx(25.0) and near["used"] is True

    scattered = nxt.conversion([(0.01, 0.9), (0.02, -0.4), (-0.01, 0.3), (0.03, 0.1)])
    assert scattered["used"] is False


def test_a_spread_becomes_an_ic_by_its_grouping():
    """A tenths spread is 3.51 / 2.80 of a fifths spread; a flag's gap is weighed by the share flagged."""
    assert nxt.ic_of(0.50, "5", 25.0) == pytest.approx(0.02)
    assert nxt.ic_of(0.50, "10", 25.0) == pytest.approx(0.02 * 2.80 / 3.51)
    assert nxt.ic_of(0.50, "3", 25.0) == pytest.approx(0.02 * 2.80 / 2.18)
    across_stocks = 25.0 / 2.80
    assert nxt.ic_of(0.50, "flag:0.1", 25.0) == pytest.approx(0.50 * math.sqrt(0.1 * 0.9) / across_stocks)


def test_the_cases_follow_the_basis():
    row = {"spread": "1.00", "groups": "5", "basis": "large_before", "high_spread": "", "high_groups": ""}
    assert nxt.cases(row, 25.0, default=(0.01, 0.02)) == pytest.approx((0.015, 0.04))   # 0.04 cut by 58% is 0.0168, to the nearest 0.005

    assert nxt.cases({**row, "basis": "large_after"}, 25.0, default=(0.01, 0.02)) == pytest.approx((0.04, 0.04))
    assert nxt.cases({**row, "basis": "all_before"}, 25.0, default=(0.01, 0.02)) == pytest.approx((0.01, 0.02))
    assert nxt.cases({**row, "basis": "all_after"}, 25.0, default=(0.01, 0.02)) == pytest.approx((0.02, 0.02))


def test_the_cut_for_publication_falls_only_on_the_years_before_it():
    """The review's point 1: a figure whose years are mostly after publication was cut as if they were all before."""
    row = {"spread": "1.00", "groups": "5", "basis": "large_before", "high_spread": "", "high_groups": ""}
    assert nxt.cases(row, 25.0, default=(0.0, 0.0), before=0.0) == pytest.approx((0.04, 0.04))
    assert nxt.cases(row, 25.0, default=(0.0, 0.0), before=1.0) == pytest.approx((0.015, 0.04))
    # half of the years before: the figure is a mix of x and 0.42 x, so what is left after publication is 0.42 / 0.71 of it
    assert nxt.cases(row, 25.0, default=(0.0, 0.0), before=0.5) == pytest.approx((0.025, 0.04))
    assert nxt.share_before({"published": "1980", "sample_from": "1967", "sample_to": "2016"}) == pytest.approx(13 / 50)
    assert nxt.share_before({"published": "2020", "sample_from": "1967", "sample_to": "2016"}) == 1.0
    assert nxt.share_before(None) == 1.0


def test_an_idea_with_no_figure_takes_the_default_and_a_large_one_is_cut_to_the_cap():
    blank = {"spread": "", "groups": "", "basis": "none", "high_spread": "", "high_groups": ""}
    assert nxt.cases(blank, 25.0, default=(0.01, 0.02)) == (0.01, 0.02)

    large = {"spread": "2.00", "groups": "5", "basis": "large_after", "high_spread": "", "high_groups": ""}
    assert nxt.cases(large, 25.0, default=(0.01, 0.02))[0] == pytest.approx(0.05)


def test_the_first_papers_own_figure_can_be_the_high_case():
    row = {"spread": "0.00", "groups": "5", "basis": "large_after", "high_spread": "0.50", "high_groups": "5"}
    assert nxt.cases(row, 25.0, default=(0.01, 0.02)) == pytest.approx((0.0, 0.02))


def test_the_combination_gains_by_the_root_and_not_at_all_when_its_members_are_one():
    assert nxt.combined([0.01] * 4, 0.0) == pytest.approx(0.02)
    assert nxt.combined([0.01] * 4, 1.0) == pytest.approx(0.01)
    assert nxt.combined([0.01, 0.03], 0.5) == pytest.approx(0.04 / math.sqrt(3.0))


def test_the_floor_is_the_best_entry_and_the_ceiling_takes_them_as_independent():
    assert nxt.floor_and_ceiling([0.1, 0.2, 0.5]) == pytest.approx((0.5, 1 - 0.9 * 0.8 * 0.5))
    assert nxt.floor_and_ceiling([]) == (0.0, 0.0)


def test_the_ranking_is_by_the_ceiling_and_a_tie_goes_to_the_lower_chance_at_zero_then_the_data_then_fewer_tests():
    rows = [{"ws": "a", "ceiling": 0.30, "at_zero": 0.10, "data": "has", "tests": 5},
            {"ws": "b", "ceiling": 0.33, "at_zero": 0.12, "data": "has", "tests": 5},
            {"ws": "c", "ceiling": 0.60, "at_zero": 0.20, "data": "pull", "tests": 9},
            {"ws": "d", "ceiling": 0.29, "at_zero": 0.10, "data": "pull", "tests": 5},
            {"ws": "e", "ceiling": 0.285, "at_zero": 0.10, "data": "pull", "tests": 3}]
    # c is clear of the rest. Then the highest one left is b, and a, d and e are within five points of it: a, d and e
    # have the lower chance at zero, a has the data, and e has fewer tests than d. b is last of its tie.
    assert [row["ws"] for row in nxt.ranked(rows)] == ["c", "a", "e", "d", "b"]


def test_the_committed_table_of_ideas_is_well_formed():
    rows = nxt.ideas()
    assert len(rows) >= 40 and len({(row["ws"], row["idea"]) for row in rows}) == len(rows)
    for row in rows:
        where = f"{row['ws']} {row['idea']}"
        assert row["tier"] in "AB" and row["tier_note"] in "AB", where
        assert row["family"] in ("price", "filed", "other"), where
        assert row["data"] in nxt.DATA_ORDER and row["close"] in ("yes", "no") and row["counted"] in ("yes", "no"), where
        assert 0 <= int(row["months"]) <= 101, where
        assert row["basis"] in nxt.BASES, where
        assert (row["basis"] == "none") == (row["spread"] == ""), where
        if row["counted"] == "yes":
            assert int(row["months"]) > 0 and row["data"] != "none", where
        assert row["source"], where
