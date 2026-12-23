"""
What the filed figures cover (research/workstreams/phase_2/filings_coverage.py): how a figure is found as of a day, on
made-up facts. No data file is read here.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.workstreams.phase_2 import filings_coverage as cover


def _fact(start, end, val, filed, form="10-Q", accn="a"):
    return {"start": start, "end": end, "val": val, "filed": filed, "form": form, "accn": accn}


CASH_FLOW = [                                            # a 10-Q gives a cash flow for the year to date only
    _fact("2021-01-01", "2021-12-31", 100.0, "2022-02-20", "10-K"),
    _fact("2021-01-01", "2021-03-31", 20.0, "2021-05-01"),
    _fact("2022-01-01", "2022-03-31", 26.0, "2022-05-01"),
    _fact("2021-01-01", "2021-06-30", 45.0, "2021-08-01"),
    _fact("2022-01-01", "2022-06-30", 60.0, "2022-08-01"),
]


def _at(steps, day):
    return cover.known(steps, date.fromisoformat(day))


def test_twelve_months_are_the_year_plus_the_year_to_date_less_the_same_part_of_the_year_before():
    steps = cover.twelve_months(CASH_FLOW)

    assert _at(steps, "2022-02-19") is None                                           # the annual report is not filed yet
    assert _at(steps, "2022-02-20") == (date(2021, 12, 31), 100.0)
    assert _at(steps, "2022-04-30") == (date(2021, 12, 31), 100.0)
    assert _at(steps, "2022-05-01") == (date(2022, 3, 31), 106.0)
    assert _at(steps, "2022-08-01") == (date(2022, 6, 30), 115.0)


def test_a_part_of_the_year_with_no_match_a_year_before_gives_no_twelve_months():
    steps = cover.twelve_months([fact for fact in CASH_FLOW if fact["end"] != "2021-03-31"])

    assert _at(steps, "2022-05-01") == (date(2021, 12, 31), 100.0)


def test_a_53_week_year_still_finds_its_match():
    facts = [_fact("2021-01-03", "2022-01-01", 100.0, "2022-02-20", "10-K"), _fact("2021-01-03", "2021-04-03", 20.0, "2021-05-01"),
             _fact("2022-01-02", "2022-04-02", 26.0, "2022-05-01")]

    assert _at(cover.twelve_months(facts), "2022-05-01") == (date(2022, 4, 2), 106.0)


def test_a_period_keeps_its_first_filed_value_whatever_is_filed_later():
    facts = CASH_FLOW + [_fact("2021-01-01", "2021-12-31", 90.0, "2023-02-20", "10-K")]

    assert _at(cover.twelve_months(facts), "2023-03-01") == (date(2022, 6, 30), 115.0)


def test_a_balance_is_the_newest_day_filed_by_then():
    steps = cover.balances([{"end": "2022-03-31", "val": 5.0, "filed": "2022-05-01", "form": "10-Q", "accn": "a"},
                            {"end": "2021-12-31", "val": 4.0, "filed": "2022-02-20", "form": "10-K", "accn": "b"},
                            {"end": "2021-12-31", "val": 4.5, "filed": "2022-05-01", "form": "10-Q", "accn": "a"}])

    assert _at(steps, "2022-02-19") is None
    assert _at(steps, "2022-03-01") == (date(2021, 12, 31), 4.0)
    assert _at(steps, "2022-06-01") == (date(2022, 3, 31), 5.0)


def test_only_periodic_reports_are_read():
    facts = {"facts": {"us-gaap": {"Assets": {"units": {"USD": [
        {"end": "2022-03-31", "val": 5.0, "filed": "2022-05-01", "form": "8-K", "accn": "a"},
        {"end": "2022-03-31", "val": 6.0, "filed": "2022-05-02", "form": "10-Q/A", "accn": "b"}]}}}}}

    assert [row["val"] for row in cover.rows_of(facts, "us-gaap", "Assets", "USD")] == [6.0]


def test_the_first_tag_of_the_list_with_a_figure_in_date_is_used_and_tags_are_never_mixed():
    old = {"end": "2015-12-31", "val": 1.0, "filed": "2016-02-01", "form": "10-K", "accn": "a"}
    new = {"end": "2022-03-31", "val": 2.0, "filed": "2022-05-01", "form": "10-Q", "accn": "b"}
    by_tag = [cover.balances([old]), cover.balances([new])]

    assert cover.newest(by_tag, date(2022, 5, 31), max_age=200) == (1, date(2022, 3, 31), 2.0)
    assert cover.newest(by_tag, date(2016, 3, 1), max_age=200) == (0, date(2015, 12, 31), 1.0)
    assert cover.newest(by_tag, date(2020, 3, 1), max_age=200) is None


def test_a_filings_public_day_is_read_from_its_acceptance_in_new_york():
    """SEC gives the time in UTC: 00:30 on the 2nd is still the evening of the 1st in New York."""
    assert cover.accepted_on("2022-05-02T00:30:00.000Z") == (date(2022, 5, 1), "20:30")


def test_every_combined_signal_names_items_that_exist():
    known = set(cover.FLOWS) | set(cover.BALANCES) | {"market_cap"}

    for name, groups in cover.SIGNALS.items():
        for group in groups:
            for way in group:
                assert set(way) <= known, (name, way)


@pytest.mark.parametrize("have, expected", [({"gross_profit", "assets"}, True), ({"revenue", "cost_of_revenue", "assets"}, True),
                                            ({"revenue", "assets"}, False)])
def test_a_signal_is_covered_when_each_input_is_there_one_way_or_another(have, expected):
    assert cover.covered(cover.SIGNALS["gross profit over assets"], have) is expected
