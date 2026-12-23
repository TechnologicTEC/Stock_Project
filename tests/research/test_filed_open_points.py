"""
The measure of what the checks of the filed figures left open (research/workstreams/phase_2/filed_open_points.py), on made-up
facts. No data file is read here.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.workstreams.phase_2 import filed_open_points as points

D = date.fromisoformat


def flow(*rows):
    return [{"start": start, "end": end, "val": val, "filed": day, "accn": day, "form": "10-Q"} for start, end, val, day in rows]


def facts(**tags):
    return {"facts": {"us-gaap": {tag: {"units": {"USD": rows}} for tag, rows in tags.items()}}}


def test_a_part_given_again_at_another_size_beside_the_year_to_date_is_two_bases():
    """Erie Indemnity's shape: the nine months are 4,583 as first filed and 1,149 in the filing that gives the next nine."""
    year = ("2015-01-01", "2015-12-31", 1506.0, "2016-02-25")
    first, again = ("2015-01-01", "2015-09-30", 4583.0, "2015-10-29"), ("2015-01-01", "2015-09-30", 1149.0, "2016-10-27")
    now = ("2016-01-01", "2016-09-30", 1217.0, "2016-10-27")

    got = points.two_bases(flow(year, first, again, now), {})

    assert got == {D("2016-09-30"): (4583.0, 1149.0, -1860.0)}
    assert points.apart(4583.0, 1149.0) == pytest.approx(0.749, abs=0.001)
    assert points.two_bases(flow(year, first, now), {}) == {}                                    # not given again: nothing to hold it to


def test_the_same_part_given_again_unchanged_is_one_basis():
    rows = flow(("2015-01-01", "2015-12-31", 100.0, "2016-02-25"), ("2015-01-01", "2015-09-30", 70.0, "2015-10-29"),
                ("2015-01-01", "2015-09-30", 70.0, "2016-10-27"), ("2016-01-01", "2016-09-30", 80.0, "2016-10-27"))

    assert points.two_bases(rows, {}) == {D("2016-09-30"): (70.0, 70.0, 110.0)} and points.apart(70.0, 70.0) == 0.0


def test_a_fact_for_a_period_not_over_when_it_was_filed_is_taken_out_and_the_later_right_one_is_kept():
    wrong = {"end": "2021-09-30", "val": 1.0, "filed": "2021-08-09", "accn": "a", "form": "10-Q"}
    right = {**wrong, "val": 2.0, "filed": "2021-11-05", "accn": "b"}

    got = points.without_the_impossible(facts(Assets=[wrong, right]), {})

    assert got["facts"]["us-gaap"]["Assets"]["units"]["USD"] == [right]
