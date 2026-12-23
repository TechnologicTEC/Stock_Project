"""
Share counts from a company's SEC filings, as they stood on a day (plan task
2.10: measure what other filing tags and a maximum age would cover; the owner picks
the rule).

The engine reads one tag, CommonStockSharesOutstanding, however old. Walmart's
last fact under it is dated January 2012, so its market cap on 1 June 2024 was
made from a 2012 count (Phase 0 report, Section 4.5). These are the neutral
building blocks for measuring what else the filings hold: a tag's counts as
first filed, the count as of a day, how old it is, and a choice between
sources. No rule is chosen here.
"""
from __future__ import annotations

from datetime import date

from research.lab import share_counts


def _point(end, value, filed, form="10-Q"):
    return {"end": end, "val": value, "filed": filed, "form": form}


def _average(start, end, value, filed, form="10-Q"):
    return {"start": start, "end": end, "val": value, "filed": filed, "form": form}


def _facts(taxonomy, tag, rows, unit="shares"):
    return {"facts": {taxonomy: {tag: {"units": {unit: rows}}}}}


def _count(on, value, filed):
    return {"on": date.fromisoformat(on), "filed": date.fromisoformat(filed), "value": float(value)}


# --- a tag's counts, as first filed -----------------------------------------------------------

def test_a_tags_counts_are_read_with_the_day_each_describes_and_the_day_it_was_filed():
    facts = _facts("dei", "EntityCommonStockSharesOutstanding",
                   [_point("2024-05-29", 8043000000, "2024-06-07"), _point("2024-03-13", 8057000000, "2024-03-15", "10-K")])

    got = share_counts.point_series(facts, "dei", "EntityCommonStockSharesOutstanding")

    assert got == [_count("2024-03-13", 8057000000, "2024-03-15"), _count("2024-05-29", 8043000000, "2024-06-07")]


def test_the_first_filed_value_for_a_day_is_the_one_kept():
    # A later report repeats last year's balance sheet, sometimes restated for a split.
    facts = _facts("us-gaap", "CommonStockSharesOutstanding",
                   [_point("2019-12-31", 200, "2021-02-20", "10-K"), _point("2019-12-31", 100, "2020-02-20", "10-K")])

    got = share_counts.point_series(facts, "us-gaap", "CommonStockSharesOutstanding")

    assert got == [_count("2019-12-31", 100, "2020-02-20")]


def test_only_annual_and_quarterly_reports_are_read_amendments_included():
    facts = _facts("us-gaap", "CommonStockSharesOutstanding",
                   [_point("2019-12-31", 100, "2020-02-20", "8-K"), _point("2020-03-31", 110, "2020-05-01", "10-Q/A"),
                    _point("2020-06-30", 120, "2020-08-01", "S-1")])

    got = share_counts.point_series(facts, "us-gaap", "CommonStockSharesOutstanding")

    assert [c["on"] for c in got] == [date(2020, 3, 31)]


def test_a_tag_the_company_never_used_gives_no_counts():
    assert share_counts.point_series({"facts": {"us-gaap": {}}}, "us-gaap", "CommonStockSharesOutstanding") == []
    assert share_counts.point_series({}, "dei", "EntityCommonStockSharesOutstanding") == []


def test_a_fact_that_is_not_in_shares_is_not_a_count():
    facts = _facts("us-gaap", "CommonStockSharesOutstanding", [_point("2019-12-31", 100, "2020-02-20", "10-K")], unit="USD")

    assert share_counts.point_series(facts, "us-gaap", "CommonStockSharesOutstanding") == []


# --- an average over a period (the count earnings per share is worked on) -----------------------

def test_an_average_is_dated_at_its_periods_end_and_the_shortest_period_ending_there_is_kept():
    # A second-quarter report gives the average for the quarter and for the half year. The quarter is
    # the nearer to a count on the day.
    facts = _facts("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic",
                   [_average("2024-01-01", "2024-06-30", 1010, "2024-08-01"), _average("2024-04-01", "2024-06-30", 1000, "2024-08-01")])

    got = share_counts.average_series(facts, "us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic")

    assert got == [{**_count("2024-06-30", 1000, "2024-08-01"), "days": 91}]


def test_a_years_average_stands_where_no_quarters_is_filed():
    # Most annual reports give the year's average and no fourth-quarter one.
    facts = _facts("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic",
                   [_average("2023-01-01", "2023-12-31", 990, "2024-02-20", "10-K")])

    got = share_counts.average_series(facts, "us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic")

    assert [(c["on"], c["value"], c["days"]) for c in got] == [(date(2023, 12, 31), 990.0, 365)]


def test_the_first_filed_average_of_a_period_is_the_one_kept():
    facts = _facts("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic",
                   [_average("2024-04-01", "2024-06-30", 4000, "2025-08-01"), _average("2024-04-01", "2024-06-30", 1000, "2024-08-01")])

    got = share_counts.average_series(facts, "us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic")

    assert [(c["value"], c["filed"]) for c in got] == [(1000.0, date(2024, 8, 1))]


# --- the count as of a day ----------------------------------------------------------------------

def test_a_count_filed_after_the_day_is_not_seen():
    series = [_count("2024-03-31", 100, "2024-05-02"), _count("2024-06-30", 110, "2024-08-01")]

    assert share_counts.as_of(series, date(2024, 7, 31))["value"] == 100
    assert share_counts.as_of(series, date(2024, 8, 1))["value"] == 110
    assert share_counts.as_of(series, date(2024, 5, 1)) is None


def test_the_count_as_of_a_day_is_the_one_that_describes_the_latest_day_not_the_one_filed_last():
    # An amended report filed late restates an old quarter. It is not the newest count.
    series = [_count("2023-12-31", 90, "2024-06-15"), _count("2024-03-31", 100, "2024-05-02")]

    assert share_counts.as_of(series, date(2024, 7, 1))["value"] == 100


def test_the_count_says_how_old_it_is_on_the_day():
    series = [_count("2024-03-31", 100, "2024-05-02")]

    assert share_counts.as_of(series, date(2024, 6, 1))["age_days"] == 62


def test_a_count_older_than_the_maximum_age_is_no_count():
    # Walmart, 1 June 2024: the newest count under the engine's tag describes 31 January 2012.
    series = [_count("2012-01-31", 3418000000, "2012-03-27")]

    assert share_counts.as_of(series, date(2024, 6, 1))["value"] == 3418000000
    assert share_counts.as_of(series, date(2024, 6, 1), max_age=400) is None


def test_an_old_count_is_not_passed_over_for_an_older_one():
    series = [_count("2012-01-31", 90, "2012-03-27"), _count("2023-01-31", 100, "2023-03-20")]

    assert share_counts.as_of(series, date(2024, 6, 1), max_age=400) is None
    assert share_counts.as_of(series, date(2024, 3, 1), max_age=400)["value"] == 100


# --- a choice between sources -------------------------------------------------------------------

def test_the_first_source_in_the_order_that_has_a_count_in_age_is_used():
    old_tag = [_count("2012-01-31", 3418000000, "2012-03-27")]
    cover = [_count("2024-05-29", 8043000000, "2024-06-07"), _count("2024-03-13", 8057000000, "2024-03-15")]
    order = [("balance sheet", old_tag), ("cover page", cover)]

    got = share_counts.first_of(order, date(2024, 6, 1), max_age=400)
    no_limit = share_counts.first_of(order, date(2024, 6, 1))

    assert (got["source"], got["value"], got["on"]) == ("cover page", 8057000000, date(2024, 3, 13))
    assert (no_limit["source"], no_limit["value"]) == ("balance sheet", 3418000000)


def test_no_source_with_a_count_in_age_gives_none():
    order = [("balance sheet", [_count("2012-01-31", 100, "2012-03-27")]), ("cover page", [])]

    assert share_counts.first_of(order, date(2024, 6, 1), max_age=400) is None


def test_the_newest_of_several_sources_is_the_one_describing_the_latest_day():
    balance = [_count("2024-03-31", 100, "2024-05-02")]
    cover = [_count("2024-04-26", 101, "2024-05-02")]

    got = share_counts.newest_of([("balance sheet", balance), ("cover page", cover)], date(2024, 6, 1))

    assert (got["source"], got["value"], got["age_days"]) == ("cover page", 101, 36)


def test_on_a_tie_the_newest_is_the_earlier_in_the_order():
    balance = [_count("2024-03-31", 100, "2024-05-02")]
    average = [_count("2024-03-31", 99, "2024-05-02")]

    got = share_counts.newest_of([("balance sheet", balance), ("average", average)], date(2024, 6, 1))

    assert got["source"] == "balance sheet"
