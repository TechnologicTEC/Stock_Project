"""WS-18, the condition of ruling F15: a share count is held to the average count of the report that first gave it. Worked out by hand on made-up filings, for both versions.
No data file and no return is read here."""
from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from research.workstreams.ws_18 import count_averages as ca

D = date.fromisoformat
AVERAGE, ENGINE, COVER = "WeightedAverageNumberOfSharesOutstandingBasic", "CommonStockSharesOutstanding", "EntityCommonStockSharesOutstanding"


def average(start: str, end: str, value: float, report: str = "R2", filed: str = "2020-05-05", form: str = "10-Q") -> dict:
    return {"start": start, "end": end, "val": value, "accn": report, "filed": filed, "form": form}


def count(end: str, value: float, report: str = "R2", filed: str = "2020-05-05", form: str = "10-Q") -> dict:
    return {"end": end, "val": value, "accn": report, "filed": filed, "form": form}


def facts(averages=(), cover=(), engine=()) -> dict:
    return {"facts": {"dei": {COVER: {"units": {"shares": list(cover)}}}, "us-gaap": {ENGINE: {"units": {"shares": list(engine)}}, AVERAGE: {"units": {"shares": list(averages)}}}}}


QUARTER, HALF, OLD_QUARTER = average("2020-01-01", "2020-03-31", 100.0), average("2019-10-01", "2020-03-31", 104.0), average("2019-01-01", "2019-03-31", 120.0)
DAY = D("2020-04-28")


# --- which average ----------------------------------------------------------------------------------------

def test_the_period_that_ends_nearest_to_the_counts_day_and_of_those_the_shortest():
    got = ca.average_in(facts([OLD_QUARTER, HALF, QUARTER]), "R2", DAY)
    assert got == {"start": D("2020-01-01"), "end": D("2020-03-31"), "filed": D("2020-05-05"), "value": 100.0}
    assert ca.average_in(facts([OLD_QUARTER, HALF, QUARTER]), "R2", D("2019-04-10"))["value"] == 120.0


def test_a_report_with_only_the_years_average_gives_that():
    year = average("2019-01-01", "2019-12-31", 95.0, "R1", "2020-02-20", "10-K")
    assert ca.average_in(facts([year]), "R1", D("2020-02-10"))["start"] == D("2019-01-01")


def test_only_the_report_that_first_gave_the_count_is_read():
    other = average("2020-01-01", "2020-04-20", 55.0, "R3", "2020-08-05")
    assert ca.average_in(facts([other, QUARTER]), "R2", DAY)["value"] == 100.0
    assert ca.average_in(facts([other]), "R2", DAY) is None


def test_of_two_values_for_one_period_the_first_in_the_report_and_an_average_of_zero_is_none():
    again = average("2020-01-01", "2020-03-31", 70.0)
    assert ca.average_in(facts([QUARTER, again]), "R2", DAY)["value"] == 100.0
    nothing = average("2020-01-01", "2020-03-31", 0.0)
    assert ca.average_in(facts([nothing]), "R2", DAY) is None
    assert ca.average_in(facts([nothing, HALF]), "R2", DAY)["value"] == 104.0


def test_an_average_whose_period_ends_after_the_report_was_filed_is_not_read():
    mistyped = average("2020-02-01", "2020-05-30", 10.0)
    assert ca.average_in(facts([mistyped, QUARTER]), "R2", D("2020-05-04"))["value"] == 100.0


# --- the splits -------------------------------------------------------------------------------------------

THE_AVERAGE = {"start": D("2020-01-01"), "end": D("2020-03-31"), "filed": D("2020-05-05"), "value": 100.0}
BEFORE = [{"on": D("2019-12-31"), "filed": D("2020-02-20"), "value": 100.0, "days": 92}]


@pytest.mark.parametrize("split_day, value, what", [
    ("2020-04-15", 200.0, "in effect by the count's day: put in"),
    ("2020-04-28", 200.0, "in effect on the count's day itself: put in"),
    ("2020-04-29", 100.0, "after the count's day, though before the report: not put in"),
    ("2020-06-10", 100.0, "after the report: not put in"),
    ("2020-03-15", 100.0, "inside the average's own period: already in it")])
def test_only_splits_in_effect_by_the_counts_day_are_put_into_the_average(split_day, value, what):
    assert ca.on_the_counts_day(THE_AVERAGE, BEFORE, [(D(split_day), 2.0)], DAY) == value, what


def test_a_split_the_report_already_put_into_its_average_is_not_put_in_twice():
    restated = {**THE_AVERAGE, "value": 201.0}
    assert ca.on_the_counts_day(restated, BEFORE, [(D("2020-04-15"), 2.0)], DAY) == 201.0


# --- borne out or not -------------------------------------------------------------------------------------

@pytest.mark.parametrize("filed, mean, stands", [(115.0, 100.0, True), (100.0, 115.0, True), (115.1, 100.0, False), (100.0, 115.1, False), (100.0, 100.0, True),
                                                 (1150.0, 1000.0, True), (0.0, 100.0, False), (612e6, 325e6, False)])
def test_a_count_is_borne_out_up_to_fifteen_hundredths_apart_either_way(filed, mean, stands):
    assert ca.borne_out(filed, mean) is stands


def test_a_count_whose_report_gives_no_average_stands():
    assert ca.borne_out(612e6, None) is True


@pytest.mark.parametrize("deals, s4, found", [
    (["2020-02-10"], ["2019-11-01"], "2020-02-10"),
    (["2020-01-01"], ["2019-11-01"], "2020-01-01"),                                  # the period's first day
    (["2020-04-28"], ["2019-11-01"], "2020-04-28"),                                  # the count's day
    (["2019-12-31"], ["2019-11-01"], None),                                          # before the period
    (["2020-04-29"], ["2019-11-01"], None),                                          # after the count's day: nothing later is looked at
    (["2020-02-10"], [], None),                                                      # no S-4
    (["2020-02-10"], ["2018-02-10"], "2020-02-10"),                                  # the lab's own 730 days
    (["2020-02-10"], ["2018-02-09"], None),
    (["2020-02-10"], ["2020-02-11"], None)])                                         # an S-4 after it
def test_a_deal_with_an_s4_between_the_periods_first_day_and_the_counts_day(deals, s4, found):
    listed = {"deals": [D(day) for day in deals], "s4": [D(day) for day in s4]}
    assert ca.deal_between(listed, D("2020-01-01"), DAY) == (D(found) if found else None)


def test_no_filing_list_is_no_deal():
    assert ca.deal_between(None, D("2020-01-01"), DAY) is None


# --- the table --------------------------------------------------------------------------------------------

def test_a_companys_rows_are_one_for_each_count_dated_the_day_its_report_became_public():
    of = facts([QUARTER, average("2019-10-01", "2019-12-31", 98.0, "R1", "2020-02-20", "10-K")],
               cover=[count("2020-04-28", 160.0), count("2020-04-28", 999.0, "R9", "2020-08-05"), count("2015-12-31", 90.0, "R0", "2016-02-01")],
               engine=[count("2020-03-31", 101.0), count("2019-12-31", 99.0, "R1", "2020-02-20", "10-K"), count("2019-12-31", 77.0)])
    listed = {"R2": {"deals": [D("2020-04-01")], "s4": [D("2020-01-15")]}}
    got = {(row["item"], row["period_end"]): row for row in ca.rows_of(of, {"R2": D("2020-05-06")}, [], lambda report: listed.get(report))}
    assert sorted(got) == [("shares_cover_page", DAY), ("shares_engine_tag", D("2019-12-31")), ("shares_engine_tag", D("2020-03-31"))]
    cover = got["shares_cover_page", DAY]
    assert (cover["date"], cover["accession"], cover["count"], cover["average"], cover["deal"]) == (D("2020-05-06"), "R2", 160.0, 100.0, D("2020-04-01"))
    assert (cover["average_start"], cover["average_end"], cover["within"]) == (D("2020-01-01"), D("2020-03-31"), False)
    first = got["shares_engine_tag", D("2019-12-31")]
    assert (first["accession"], first["count"], first["average"], first["within"], first["deal"]) == ("R1", 99.0, 98.0, True, None)


def test_a_count_with_no_average_in_its_report_is_a_row_with_none():
    row, = ca.rows_of(facts(cover=[count("2020-04-28", 160.0)]), {}, [], lambda report: None)
    assert row["average"] is None and row["within"] is True and row["deal"] is None


def test_a_count_has_the_day_of_the_labs_own_table_and_one_that_differs_is_named():
    mine = [{"filings": "1", "item": "shares_cover_page", "period_end": DAY, "date": D("2022-02-24"), "count": 90.0}, {"filings": "1", "item": "shares_engine_tag", "period_end": DAY, "date": D("2020-05-05"), "count": 80.0}]
    labs = {("1", "shares_cover_page", DAY): (D("2020-06-01"), 90.0), ("1", "shares_engine_tag", DAY): (D("2020-05-05"), 80.0)}
    rows, moved = ca.on_the_labs_days(mine, labs)
    assert [row["date"] for row in rows] == [D("2020-06-01"), D("2020-05-05")]
    assert moved == [{"filings": "1", "item": "shares_cover_page", "period_end": "2020-04-28", "the lab's day": "2020-06-01", "the day by the lists on disk now": "2022-02-24"}]


@pytest.mark.parametrize("labs", [{("1", "shares_cover_page", DAY): (D("2020-06-01"), 91.0)}, {("2", "shares_cover_page", DAY): (D("2020-06-01"), 90.0)}])
def test_a_count_of_another_value_or_one_the_table_lacks_stops_the_run(labs):
    with pytest.raises(SystemExit, match="not the lab's own"):
        ca.on_the_labs_days([{"filings": "1", "item": "shares_cover_page", "period_end": DAY, "date": D("2020-06-01"), "count": 90.0}], labs)


# --- the entry's value with the condition -----------------------------------------------------------------

NOW, THEN = D("2020-04-28"), D("2019-04-30")


def value_row(key: str, value: float = 0.2, why: str | None = None, filings: str = "1") -> dict:
    return {"key": key, "filings": filings, "item": "shares_cover_page", "period_end": NOW, "before_period_end": THEN, "value": value, "why_blank": why, "month": "2020-06"}


def table(*each) -> pd.DataFrame:
    """(key, period_end, average, within, deal)."""
    return pd.DataFrame([{"key": key, "filings": "1", "item": "shares_cover_page", "period_end": end, "average": mean, "within": within, "deal": deal} for key, end, mean, within, deal in each])


def test_either_count_not_borne_out_blanks_the_value_and_a_deal_saves_it_in_version_2_alone():
    held = table(("GOOD", NOW, 1.0, True, None), ("GOOD", THEN, 1.0, True, None), ("LATE", NOW, 1.0, False, None), ("LATE", THEN, 1.0, True, None),
                 ("EARLY", NOW, 1.0, True, None), ("EARLY", THEN, 1.0, False, None), ("DEAL", NOW, 1.0, False, D("2020-02-10")), ("DEAL", THEN, 1.0, True, None),
                 ("ONE", NOW, 1.0, False, D("2020-02-10")), ("ONE", THEN, 1.0, False, None), ("GONE", NOW, 1.0, False, None), ("GONE", THEN, 1.0, True, None))
    rows = pd.DataFrame([value_row(key) for key in ("GOOD", "LATE", "EARLY", "DEAL", "ONE")] + [value_row("GONE", float("nan"), "a property trust")])
    one, two = (ca.with_the_condition(rows, held, version).set_index("key") for version in (1, 2))
    assert one["value"].notna().to_dict() == {"GOOD": True, "LATE": False, "EARLY": False, "DEAL": False, "ONE": False, "GONE": False}
    assert two["value"].notna().to_dict() == {"GOOD": True, "LATE": False, "EARLY": False, "DEAL": True, "ONE": False, "GONE": False}
    assert one.at["LATE", "why_blank"] == ca.NOT_BORNE_OUT and one.at["GONE", "why_blank"] == "a property trust" and one.at["GOOD", "why_blank"] is None
    assert one["value_before"].notna().to_dict()["LATE"]


def test_a_value_whose_count_is_in_no_row_of_the_table_is_an_error_and_not_a_blank():
    with pytest.raises(ValueError, match="in no row"):
        ca.with_the_condition(pd.DataFrame([value_row("AAA")]), table(("AAA", NOW, 1.0, True, None)), 1)


# --- which version ----------------------------------------------------------------------------------------

def sixty(right_1: int, right_2: int, wrong_1: int = 0, wrong_2: int = 0) -> dict:
    return {1: {"wrong_kept": wrong_1, "right_kept": right_1}, 2: {"wrong_kept": wrong_2, "right_kept": right_2}}


@pytest.mark.parametrize("measured, version", [
    (sixty(40, 50), 2), (sixty(50, 50), 1), (sixty(51, 50), 1),
    (sixty(40, 50, wrong_2=1), 1), (sixty(50, 40, wrong_1=1), 2), (sixty(55, 55, 1, 1), None)])
def test_the_version_that_blanks_all_five_and_keeps_the_most_and_if_equal_the_first(measured, version):
    assert ca.chosen(measured) == version


def test_the_blanked_are_counted_by_year_and_by_sign():
    rows = pd.DataFrame({"month": ["2018-01", "2018-02", "2019-01", "2019-02"], "value_before": [0.1, -0.1, 0.0, float("nan")], "value": [float("nan"), -0.1, 0.0, float("nan")]})
    got = ca.blanked(rows)
    assert got["all"] == {"values": 3, "blanked": 1, "percent": 33.33}
    assert got["by year"]["2018"] == {"values": 2, "blanked": 1, "percent": 50.0} and got["by year"]["2019"]["blanked"] == 0
    assert got["by sign"] == {"above zero": {"values": 1, "blanked": 1, "percent": 100.0}, "below zero": {"values": 1, "blanked": 0, "percent": 0.0},
                              "zero": {"values": 1, "blanked": 0, "percent": 0.0}}
