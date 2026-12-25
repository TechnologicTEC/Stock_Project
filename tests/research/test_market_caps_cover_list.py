"""
Ruling L's list (26 Dec 2026): what was read by hand beside the method's own word, each reading held to the figures (research/workstreams/phase_2/market_caps_cover_list.py).
The committed list must be what the script makes of the committed result and the committed readings. No file of data is read and no call is made.
"""
from __future__ import annotations

import pytest

from research.workstreams.phase_2 import market_caps_cover_list as cover_list


def line(**more):
    return {"index": "sp400", "key": "A", "cik": "1", "months": ["2020-01-31", "2020-02-28"], "in_the_test_window": 2, "form": "10-Q", "filed": "2020-01-20", "accn": "x", "cover_on": "2020-01-10",
            "cover": 100.0, "balance_sheet_on": "2019-12-31", "balance_sheet": 150.0, "off_by": -0.3333, "ruling_j_has_it": False, "issued": None, "treasury": None, "by_issued": None,
            "next_whole_quarters_average": None, "next_balance_sheet": None, "cover_before": None, "cover_after": None, "deals_reported_between": [], "looks_right": "cannot say", **more}


def at(value):
    return {"value": value, "sides": None}


@pytest.mark.parametrize("shown_by, fits, does_not", [
    ("treasury", line(treasury=51.0), line(treasury=30.0)),
    ("issued less treasury", line(issued=140.0, treasury=40.0), line(issued=140.0, treasury=30.0)),
    ("scale", line(balance_sheet=0.1), line(balance_sheet=0.11)),
    ("average", line(next_whole_quarters_average=at(97.0)), line(next_whole_quarters_average=at(110.0))),
    ("between", line(balance_sheet=80.0, next_balance_sheet=at(120.0)), line(balance_sheet=80.0, next_balance_sheet=at(90.0))),
    ("cover is issued", line(issued=100.0, next_balance_sheet=at(151.0)), line(issued=150.0, next_balance_sheet=at(151.0))),
    ("neighbours", line(cover_before=at(149.0), cover_after=at(151.0), next_whole_quarters_average=at(150.0)), line(cover_before=at(149.0), cover_after=at(101.0), next_whole_quarters_average=at(150.0))),
    ("ruling J", line(ruling_j_has_it=True), line()),
    ("nothing later", line(), line(next_balance_sheet=at(1.0))),
    ("deal read", line(deals_reported_between=["2020-01-05"]), line())])
def test_each_reading_is_held_to_the_figures(shown_by, fits, does_not):
    assert cover_list.holds(shown_by, fits) and not cover_list.holds(shown_by, does_not)


def test_the_shares_issued_in_thousands_are_still_the_shares_issued():
    assert cover_list.holds("cover is issued", line(cover=208.08e6, issued=208.08e3, balance_sheet=189.7e3, next_balance_sheet=at(189.8e3)))


def reading(**more):
    return {"index": "sp400", "key": "A", "first_as_of": "2020-01-31", "last_as_of": "2020-03-31", "looks_right": "cover", "shown_by": "treasury", "note": "why", **more}


def test_a_line_the_method_settles_keeps_its_word_and_the_others_take_the_reading():
    said, read = cover_list.listed([line(looks_right="cover", next_whole_quarters_average={"value": 100.0, "sides": "cover"}), line(key="B", treasury=51.0)], [reading(key="B")])
    assert (said["looks_right"], said["shown_by"], said["the_method_says"]) == ("cover", "the next whole quarter's average", "cover")
    assert (read["looks_right"], read["shown_by"], read["the_method_says"], read["note"]) == ("cover", "treasury", "cannot say", "why")
    assert (read["first_as_of"], read["last_as_of"], read["months"]) == ("2020-01-31", "2020-02-28", 2)


def test_a_line_nobody_read_a_reading_that_does_not_hold_and_one_that_opens_nothing_stop_it():
    for lines, readings in (([line()], []), ([line(treasury=30.0)], [reading()]), ([line(treasury=51.0)], [reading(), reading(key="B")]), ([line(treasury=51.0)], [reading(), reading()])):
        with pytest.raises(SystemExit):
            cover_list.listed(lines, readings)


def test_the_committed_list_is_what_the_script_makes():
    assert cover_list.LIST.read_text(encoding="utf-8").splitlines() == cover_list.text(cover_list.made()).splitlines()
