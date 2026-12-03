"""
Two repairs to the engine's reconstructed fundamentals, each tested against the
engine's unrepaired figure (registry WS00-S2, WS00-S3).

S3. The engine keeps a metric's quarterly facts and drops its annual ones
(edgar_fundamentals.py:142). Most companies file no separate fourth-quarter
figure, only the year. So the "last four quarters" the engine adds up are not
consecutive: the fourth quarter is missing and an older quarter stands in.
The repair derives the fourth quarter as the year minus the other three.

S2. EPS growth compares trailing EPS now with trailing EPS a year ago, each as
first filed. Across a split the older figures are on the old share basis.
The repair puts every EPS fact on the share basis of the as-of date.
"""
from __future__ import annotations

from datetime import date

import pytest

from engine import screener_history
from research.lab0 import fundamentals_fix as fix


def _fact(start, end, val, filed, form="10-Q"):
    return {"start": start, "end": end, "val": val, "filed": filed, "form": form, "fy": 2023, "fp": "Q1"}


FACTS = {"facts": {"us-gaap": {"Revenues": {"units": {"USD": [
    _fact("2023-01-01", "2023-03-31", 100.0, "2023-05-01"),
    _fact("2023-04-01", "2023-06-30", 110.0, "2023-08-01"),
    _fact("2023-01-01", "2023-06-30", 210.0, "2023-08-01"),                   # year to date: neither kind
    _fact("2023-07-01", "2023-09-30", 120.0, "2023-11-01"),
    _fact("2023-01-01", "2023-12-31", 470.0, "2024-02-15", form="10-K"),      # the year
    _fact("2023-01-01", "2023-12-31", 465.0, "2025-02-15", form="10-K"),      # restated a year later
    _fact("2022-01-01", "2022-12-31", 400.0, "2023-02-15", form="8-K"),       # not a form the engine reads
]}}, "NetIncomeLoss": {"units": {"USD": [
    _fact("2023-01-01", "2023-12-31", 50.0, "2024-02-15", form="10-K/A"),
]}}}}}


def test_annual_facts_are_read_with_the_engines_rules():
    annual = fix.annual_flow_series(FACTS)

    assert annual["revenue"] == [{"end": "2023-12-31", "filed": "2024-02-15", "value": 470.0, "currency": "USD"}]
    assert annual["net_income"] == [{"end": "2023-12-31", "filed": "2024-02-15", "value": 50.0, "currency": "USD"}]
    assert annual["eps_diluted"] == [] and "shares" not in annual and "equity" not in annual   # flows only


def _q(end, value, filed):
    return {"end": end, "filed": filed, "value": value, "currency": "USD"}


QUARTERS = [_q("2022-09-30", 90.0, "2022-11-01"), _q("2023-03-31", 100.0, "2023-05-01"),
            _q("2023-06-30", 110.0, "2023-08-01"), _q("2023-09-30", 120.0, "2023-11-01"),
            _q("2024-03-31", 130.0, "2024-05-01")]
YEAR = [_q("2023-12-31", 470.0, "2024-02-15")]


def test_the_fourth_quarter_is_the_year_minus_the_other_three():
    series, report = fix.add_fourth_quarters(QUARTERS, YEAR)

    assert _q("2023-12-31", 140.0, "2024-02-15") in series
    assert [f["end"] for f in series] == ["2022-09-30", "2023-03-31", "2023-06-30", "2023-09-30",
                                         "2023-12-31", "2024-03-31"]
    assert report == {"added": 1, "already_complete": 0, "not_fitting": 0}


def test_the_engines_trailing_sum_is_then_four_consecutive_quarters():
    as_of = date(2024, 6, 1)
    repaired, _ = fix.add_fourth_quarters(QUARTERS, YEAR)

    # unrepaired: 100 + 110 + 120 + 130, the March quarter of both years and no December quarter
    assert screener_history._ttm_sum(QUARTERS, as_of) == 460.0
    assert screener_history._ttm_sum(repaired, as_of) == 110.0 + 120.0 + 140.0 + 130.0


def test_the_derived_quarter_is_public_only_when_the_last_of_its_inputs_is():
    late_third = [_q("2023-03-31", 100.0, "2023-05-01"), _q("2023-06-30", 110.0, "2023-08-01"),
                  _q("2023-09-30", 120.0, "2024-03-20")]                       # filed after the annual report

    series, _ = fix.add_fourth_quarters(late_third, YEAR)

    assert series[-1] == _q("2023-12-31", 140.0, "2024-03-20")


def test_a_year_that_already_has_its_fourth_quarter_is_left_alone():
    complete = QUARTERS[:4] + [_q("2023-12-31", 139.0, "2024-02-15")]

    series, report = fix.add_fourth_quarters(complete, YEAR)

    assert series == complete and report == {"added": 0, "already_complete": 1, "not_fitting": 0}


def test_a_year_without_exactly_three_quarters_inside_it_is_left_alone_and_counted():
    two = [QUARTERS[1], QUARTERS[3]]

    series, report = fix.add_fourth_quarters(two, YEAR)

    assert series == two and report == {"added": 0, "already_complete": 0, "not_fitting": 1}


def test_quarter_ends_a_few_days_off_the_calendar_still_fit():
    # a 52/53-week year: quarters end on Saturdays
    quarters = [_q("2023-04-01", 100.0, "2023-05-05"), _q("2023-07-01", 110.0, "2023-08-04"),
                _q("2023-09-30", 120.0, "2023-11-03")]

    series, report = fix.add_fourth_quarters(quarters, [_q("2023-12-30", 470.0, "2024-02-02")])

    assert series[-1]["value"] == 140.0 and report["added"] == 1


def test_an_empty_or_annual_only_series_passes_through():
    assert fix.add_fourth_quarters([], YEAR) == ([], {"added": 0, "already_complete": 0, "not_fitting": 1})
    assert fix.add_fourth_quarters(QUARTERS, []) == (QUARTERS, {"added": 0, "already_complete": 0, "not_fitting": 0})


# --- S2: EPS growth on one share basis ----------------------------------------

def _eps(values_and_filed):
    ends = ["2022-03-31", "2022-06-30", "2022-09-30", "2022-12-31",
            "2023-03-31", "2023-06-30", "2023-09-30", "2023-12-31"]
    return [{"end": e, "filed": f, "value": v, "currency": "USD"} for e, (v, f) in zip(ends, values_and_filed)]


BEFORE = [(4.0, "2022-05-01"), (4.0, "2022-08-01"), (4.0, "2022-11-01"), (4.0, "2023-02-01")]
AFTER = [(1.1, "2023-05-01"), (1.1, "2023-08-01"), (1.1, "2023-11-01"), (1.1, "2024-02-01")]
SPLIT = [(date(2023, 3, 1), 4.0)]                                  # 4-for-1, between the two years' filings
AS_OF = date(2024, 3, 1)


def _engine_growth(series, as_of):
    return screener_history._pct_growth(screener_history._ttm_sum(series, as_of),
                                        screener_history._ttm_sum(series, as_of, quarters_back=4))


def test_with_no_split_the_growth_is_the_engines():
    series = _eps(BEFORE + AFTER)

    assert fix.eps_growth_on_one_basis(series, [], AS_OF) == _engine_growth(series, AS_OF)


def test_across_a_split_the_older_eps_is_put_on_the_new_share_basis():
    series = _eps(BEFORE + AFTER)

    assert _engine_growth(series, AS_OF) == pytest.approx(-72.5)           # 4.4 against 16: reads as a collapse
    assert fix.eps_growth_on_one_basis(series, SPLIT, AS_OF) == pytest.approx(10.0)   # 4.4 against 4.0


def test_a_split_after_the_as_of_date_changes_nothing():
    series = _eps(BEFORE + AFTER)

    assert fix.eps_growth_on_one_basis(series, [(date(2024, 6, 1), 4.0)], AS_OF) == _engine_growth(series, AS_OF)


def test_a_split_before_every_filing_changes_nothing():
    series = _eps(BEFORE + AFTER)

    assert fix.eps_growth_on_one_basis(series, [(date(2022, 1, 5), 4.0)], AS_OF) == _engine_growth(series, AS_OF)


def test_no_growth_when_the_engine_would_have_none():
    assert fix.eps_growth_on_one_basis(_eps(BEFORE), SPLIT, AS_OF) is None
    assert fix.eps_growth_on_one_basis([], SPLIT, AS_OF) is None
