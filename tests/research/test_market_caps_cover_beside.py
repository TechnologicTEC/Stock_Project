"""
Ruling L on the market caps (26 Dec 2026): the cover count in use beside the same report's own balance sheet
(research/workstreams/phase_2/market_caps_cover_beside.py). Made-up figures only: no file of data is read and no call is made.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.workstreams.phase_2 import market_caps_cover_beside as beside


def d(text):
    return date.fromisoformat(text)


def fact(end, val, accn, filed, form="10-Q"):
    return {"end": end, "val": val, "accn": accn, "filed": filed, "form": form}


def company(cover=(), outstanding=(), **others):
    tags = {"CommonStockSharesOutstanding": list(outstanding), **{tag: list(rows) for tag, rows in others.items()}}
    return {"facts": {"dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": list(cover)}}},
                      "us-gaap": {tag: {"units": {"USD" if tag in beside.DOLLARS else "shares": rows}} for tag, rows in tags.items()}}}


# --- the report a cover count comes from -----------------------------------------------------------------------------

def test_the_report_is_the_one_whose_value_stood_on_the_as_of_day():
    whole = company(cover=[fact("2023-05-08", 180, "a", "2023-05-10"), fact("2023-05-08", 119, "b", "2023-06-20", "10-Q/A"), fact("2023-05-08", 60, "c", "2023-08-01")])
    assert beside.cover_in_use(whole, d("2023-05-08"), d("2023-05-31"))["accn"] == "a"
    assert beside.cover_in_use(whole, d("2023-05-08"), d("2023-07-31"))["accn"] == "b"             # an amendment replaces it from its day; a later report does not
    assert beside.cover_in_use(whole, d("2023-05-08"), d("2023-09-29"))["accn"] == "b"
    assert beside.cover_in_use(whole, d("2023-05-09"), d("2023-09-29")) is None
    assert beside.cover_in_use(whole, d("2023-05-08"), d("2023-05-09")) is None


# --- the balance sheet of that report --------------------------------------------------------------------------------

ASSETS = [fact("2022-12-31", 5e9, "a", "2023-05-10"), fact("2023-03-31", 6e9, "a", "2023-05-10")]


def test_the_balance_sheets_count_is_the_same_reports_on_its_latest_day():
    whole = company(outstanding=[fact("2022-12-31", 117, "a", "2023-05-10"), fact("2023-03-31", 119, "a", "2023-05-10"), fact("2023-06-30", 130, "b", "2023-08-01")], Assets=ASSETS)
    assert beside.balance_sheet(whole, "a", 180) == {"on": d("2023-03-31"), "value": 119.0, "values": 1, "why_not": None}


def test_a_report_with_no_count_or_only_an_older_days_is_not_compared():
    assert beside.balance_sheet(company(outstanding=[fact("2023-03-31", 119, "b", "2023-05-10")], Assets=ASSETS), "a", 180)["why_not"] == beside.NO_COUNT
    assert beside.balance_sheet(company(outstanding=[fact("2023-03-31", 0, "a", "2023-05-10")], Assets=ASSETS), "a", 180)["why_not"] == beside.NO_COUNT
    assert beside.balance_sheet(company(outstanding=[fact("2022-12-31", 117, "a", "2023-05-10")], Assets=ASSETS), "a", 180)["why_not"] == beside.OLDER_DAY


def test_with_no_balance_sheet_day_filed_the_latest_count_is_taken():
    assert beside.balance_sheet(company(outstanding=[fact("2023-03-31", 119, "a", "2023-05-10")]), "a", 180)["value"] == 119.0


def test_of_two_values_for_one_day_the_one_nearer_the_cover_is_taken_and_both_are_counted():
    whole = company(outstanding=[fact("2023-03-31", 60, "a", "2023-05-10"), fact("2023-03-31", 119, "a", "2023-05-10")], Assets=ASSETS)
    assert (beside.balance_sheet(whole, "a", 121)["value"], beside.balance_sheet(whole, "a", 121)["values"]) == (119.0, 2)


# --- how far apart ----------------------------------------------------------------------------------------------------

def test_the_two_are_set_on_one_share_basis_whichever_side_of_a_split_each_stands():
    assert beside.ratio(210.0, 100.0, 2.0) == pytest.approx(1.05)              # the cover is after the split, the balance sheet before it
    assert beside.ratio(105.0, 100.0, 2.0) == pytest.approx(1.05)              # both restated
    assert beside.ratio(105.0, 200.0, 2.0) == pytest.approx(1.05)              # the balance sheet restated, the cover not
    assert beside.ratio(180.0, 120.0, 1.0) == pytest.approx(1.5)


@pytest.mark.parametrize("ratio, lines", [(1.05, []), (1.051, [0.05]), (0.94, [0.05]), (0.89, [0.05, 0.1]), (1.26, [0.05, 0.1, 0.25]), (1.25, [0.05, 0.1])])
def test_the_lines_a_difference_is_over(ratio, lines):
    assert beside.lines_over(ratio) == lines


def test_about_a_thousand_or_a_million_times_apart_is_told():
    assert beside.another_scale(1_020.0) and beside.another_scale(0.00000098) and not beside.another_scale(1.5) and not beside.another_scale(400.0)


# --- which looks right ------------------------------------------------------------------------------------------------

def test_a_later_figure_sides_with_the_one_it_is_within_five_percent_of():
    assert beside.sides(182.0, 180.0, 120.0) == beside.COVER and beside.sides(118.0, 180.0, 120.0) == beside.SHEET
    assert beside.sides(150.0, 180.0, 120.0) is None and beside.sides(None, 180.0, 120.0) is None
    assert beside.sides(104.5, 108.0, 100.0) == beside.COVER                                 # within both: the nearer
    assert beside.sides(101.0, 108.0, 100.0) == beside.SHEET


def test_the_reports_own_issued_and_treasury_shares_say_which_one_counts_the_shares_issued():
    assert beside.by_issued(122.85, 88.6, issued=122.85, treasury=34.2) == beside.SHEET          # the cover is the shares issued
    assert beside.by_issued(88.7, 122.8, issued=122.8, treasury=34.2) == beside.COVER            # the balance sheet's count is
    assert beside.by_issued(88.7, 122.8, issued=122.8, treasury=None) is None and beside.by_issued(88.7, 122.8, issued=None, treasury=3.0) is None
    assert beside.by_issued(150.0, 122.8, issued=122.8, treasury=0.0) is None


@pytest.mark.parametrize("issued, average, following, outside, expected", [
    ("cover", None, None, None, "cover"), ("cover", "balance sheet", "balance sheet", None, "cover"),          # the report's own words come first
    (None, "cover", None, None, "cover"), (None, None, "balance sheet", None, "balance sheet"), (None, "cover", "cover", None, "cover"),
    (None, "cover", "balance sheet", None, "cannot say"), (None, None, None, None, "cannot say"),
    (None, "balance sheet", "balance sheet", 0.2, "cannot say"), (None, "balance sheet", None, 0.04, "balance sheet"),          # it may be one class of two
    (None, "cover", "cover", 0.2, "cover"), ("balance sheet", None, None, 0.2, "balance sheet")])
def test_what_the_filings_on_disk_say(issued, average, following, outside, expected):
    assert beside.looks_right(issued, average, following, outside) == expected


def test_what_is_read_beside_a_difference():
    whole = company(cover=[fact("2023-05-08", 180, "a", "2023-05-10")],
                    outstanding=[fact("2023-03-31", 120, "a", "2023-05-10"), fact("2023-06-30", 121, "b", "2023-08-01")], Assets=ASSETS,
                    CommonStockSharesIssued=[fact("2023-03-31", 180, "a", "2023-05-10")], TreasuryStockCommonShares=[fact("2023-03-31", 60, "a", "2023-05-10")],
                    MinorityInterest=[fact("2023-03-31", 10, "a", "2023-05-10")],
                    StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest=[fact("2023-03-31", 100, "a", "2023-05-10")],
                    WeightedAverageNumberOfSharesOutstandingBasic=[{**fact("2023-09-30", 122, "c", "2023-11-01"), "start": "2023-07-01"}])
    found = beside.witnesses(whole, fact("2023-05-08", 180, "a", "2023-05-10"), {"on": d("2023-03-31"), "value": 120.0}, [])
    assert found["issued"] == 180.0 and found["treasury"] == 60.0 and found["held_by_others"] == pytest.approx(0.1)
    assert found["next_balance_sheet"] == {"on": d("2023-06-30"), "filed": d("2023-08-01"), "value": 121.0, "sides": beside.SHEET}
    assert found["next_whole_quarters_average"]["value"] == 122.0 and found["next_whole_quarters_average"]["sides"] == beside.SHEET
    assert found["looks_right"] == beside.SHEET


def test_a_later_figure_is_put_on_the_covers_share_basis():
    whole = company(outstanding=[fact("2023-06-30", 242, "b", "2023-08-01")])
    found = beside.witnesses(whole, fact("2023-05-08", 180, "a", "2023-05-10"), {"on": d("2023-03-31"), "value": 120.0}, [(d("2023-06-01"), 2.0)])
    assert found["next_balance_sheet"]["value"] == 121.0


# --- the months of one report, and the counts --------------------------------------------------------------------------

def month(as_of, ratio, accn="a", key="A", capped=True):
    return {"index": "sp400", "key": key, "cik": "1", "as_of": as_of, "accn": accn, "ratio": ratio, "has_a_market_cap": capped, "why_not": None}


def test_the_months_are_counted_in_all_and_in_the_test_window():
    got = beside.counted([month("2024-03-28", 1.06), month("2024-04-30", 1.3), month("2024-05-31", 1.3), month("2024-05-31", 1.0, key="B"),
                          {**month("2024-05-31", None, key="C"), "why_not": beside.NO_COUNT}])
    assert got["every month"] == {"on_a_cover_count": 5, "compared": 4, "not_compared": {beside.NO_COUNT: 1}, "over_5_percent": 3, "over_10_percent": 2, "over_25_percent": 2,
                                  "names_over_10_percent": 1, "of_them_a_thousand_or_a_million_times": 0}
    assert (got["in the test window"]["on_a_cover_count"], got["in the test window"]["over_5_percent"], got["in the test window"]["over_25_percent"]) == (2, 2, 1)


def test_the_months_over_ten_percent_are_one_line_a_report():
    groups = beside.by_report([month("2024-05-31", 1.3), month("2024-04-30", 1.3), month("2024-06-28", 1.2, accn="b"), month("2024-06-28", 1.09, accn="c", key="B")])
    assert [(key[1], key[3], [one["as_of"] for one in some]) for key, some in groups] == [("A", "a", ["2024-04-30", "2024-05-31"]), ("A", "b", ["2024-06-28"])]


def test_the_method_must_give_the_balance_sheet_counts_already_read_by_hand():
    known = [{"index": "sp400", "key": "A", "first_as_of": "2024-04-30", "last_as_of": "2024-05-31", "months": "2", "seventh_build": "120"},
             {"index": "sp400", "key": "B", "first_as_of": "2024-04-30", "last_as_of": "2024-05-31", "months": "2", "seventh_build": "blank"}]
    right = [{**month("2024-04-30", 1.5), "balance_sheet": 120.0}, {**month("2024-05-31", 1.5), "balance_sheet": 120.0}]
    assert beside.not_as_read(right, known) == []
    assert len(beside.not_as_read(right[:1], known)) == 1 and len(beside.not_as_read([right[0], {**right[1], "balance_sheet": 121.0}], known)) == 1
