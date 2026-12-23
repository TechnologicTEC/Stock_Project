"""
The five points of report 02b, Section 5, as the owner settled them (24 Dec 2026): how the lab's table of filed figures is made
(research/lab/filed_figures.py) and read (research/lab/features/filed.py), on made-up facts. No data file is read here. Beside
each figure that must go blank is a control that stays.
"""
from __future__ import annotations

from datetime import date
from types import SimpleNamespace

import pandas as pd
import pytest

from research.lab import calendar, filed_figures
from research.lab.features import filed, interface

D = date.fromisoformat
AS_OF = D("2022-05-31")
OCF = "NetCashProvidedByUsedInOperatingActivities"


def fact(start, end, val, filed_on, accn=None):
    return {**({"start": start} if start else {}), "end": end, "val": val, "filed": filed_on, "accn": accn or filed_on, "form": "10-Q"}


def facts(**tags):
    return {"facts": {"us-gaap": {tag: {"units": {"USD": rows}} for tag, rows in tags.items()}}}


def rows(made, item, tag=None):
    return [one for one in made if one["item"] == item and (tag is None or one["tag"] == tag)]


def three(again=None, again_on="2022-05-01", *, first=20.0, year=100.0, part=26.0):
    """The year 2021, its first quarter as first filed, the first quarter of 2022; and the earlier quarter given again."""
    out = [fact("2021-01-01", "2021-12-31", year, "2022-02-20"), fact("2021-01-01", "2021-03-31", first, "2021-05-01"),
           fact("2022-01-01", "2022-03-31", part, "2022-05-01")]
    return out + ([fact("2021-01-01", "2021-03-31", again, again_on)] if again is not None else [])


def the_twelve(found, item="net_income"):
    """(kind, value or None, day) of the item's one figure for the twelve months to March 2022."""
    (one,) = [row for row in rows(filed_figures.figures_of(found, {}), item) if row["period_end"] == D("2022-03-31")]
    return one["kind"], None if one["value"] != one["value"] else one["value"], one["date"]


# --- point 1: two bases, in the table ------------------------------------------------------------------

@pytest.mark.parametrize("again, kind, value", [(20.0, "twelve months", 106.0), (18.0, "twelve months", 106.0), (17.9, "two bases", None),
                                                (22.2, "twelve months", 106.0), (22.3, "two bases", None), (-20.0, "two bases", None)])
def test_twelve_months_are_blank_where_the_earlier_part_was_given_again_over_10_percent_apart(again, kind, value):
    """10% of the larger of the two: 18.0 against 20.0 is just 10% and stays."""
    assert the_twelve(facts(NetIncomeLoss=three(again))) == (kind, value, D("2022-05-01"))


def test_a_version_filed_after_the_figures_day_never_blanks_it():
    """The same version a day later than the figure's own day, beside the control on the day."""
    assert the_twelve(facts(NetIncomeLoss=three(5.0, "2022-05-02")))[:2] == ("twelve months", 106.0)
    assert the_twelve(facts(NetIncomeLoss=three(5.0, "2022-05-01")))[:2] == ("two bases", None)


def test_a_version_waits_for_its_acceptance_day_like_any_other_figure():
    found = facts(NetIncomeLoss=three() + [fact("2021-01-01", "2021-03-31", 5.0, "2022-04-30", "late")])

    kinds = [[row["kind"] for row in filed_figures.figures_of(found, accepted) if row["period_end"] == D("2022-03-31")]
             for accepted in ({"late": D("2022-05-02")}, {"late": D("2022-05-01")})]
    assert kinds == [["twelve months"], ["two bases"]]


def test_every_version_public_by_the_day_is_compared_and_not_the_newest_alone():
    found = three(5.0, "2021-08-01") + [fact("2021-01-01", "2021-03-31", 20.0, "2022-05-01", "again")]

    assert the_twelve(facts(NetIncomeLoss=found))[0] == "two bases"


def test_a_figure_says_whether_there_was_a_second_version_to_compare():
    said = [rows(filed_figures.figures_of(facts(NetIncomeLoss=found), {}), "net_income")[-1]["second_version"]
            for found in (three(), three(20.0), three(20.0, "2022-05-02"))]

    assert said == [False, True, False]


def test_a_figure_made_from_a_blanked_one_is_blank_and_a_full_year_never_is():
    cost = three(10.0, first=10.0, year=50.0, part=13.0)
    made = filed_figures.figures_of(facts(Revenues=three(5.0), CostOfRevenue=cost), {})
    whole = filed_figures.figures_of(facts(Revenues=three(20.0), CostOfRevenue=cost), {})

    assert [(row["period_end"], row["kind"]) for row in rows(made, "gross_profit")] == [(D("2021-12-31"), "full year"), (D("2022-03-31"), "two bases")]
    assert rows(whole, "gross_profit")[-1]["value"] == 53.0


def test_of_two_ways_to_put_twelve_months_together_the_one_first_public_is_kept():
    """The year is given again two days off, years later. Whichever comes first in SEC's list, the figure of May 2022 stands."""
    later = fact("2021-01-03", "2021-12-31", 90.0, "2024-02-20")

    for found in ([later] + three(), three() + [later]):
        assert the_twelve(facts(NetIncomeLoss=found)) == ("twelve months", 106.0, D("2022-05-01"))


# --- point 2: a period not yet over ----------------------------------------------------------------------

def test_a_period_that_ends_after_the_day_it_became_public_is_not_read_and_the_later_right_one_is():
    wrong, right = fact(None, "2021-09-30", 1.0, "2021-08-09"), fact(None, "2021-09-30", 2.0, "2021-11-05")

    assert [(row["date"], row["value"]) for row in rows(filed_figures.figures_of(facts(Assets=[wrong, right]), {}), "assets")] == [(D("2021-11-05"), 2.0)]


def test_a_period_that_ends_on_the_day_it_became_public_is_read():
    on, before = fact(None, "2021-09-30", 1.0, "2021-09-30"), fact(None, "2021-09-30", 1.0, "2021-09-29", "x")

    assert len(rows(filed_figures.figures_of(facts(Assets=[on]), {}), "assets")) == 1
    assert rows(filed_figures.figures_of(facts(Assets=[before]), {}), "assets") == []
    assert len(rows(filed_figures.figures_of(facts(Assets=[before]), {"x": D("2021-09-30")}), "assets")) == 1       # accepted a day later


# --- point 4: the marks ------------------------------------------------------------------------------------

def marks(found, accepted=None):
    return [(one["item"], one["period_end"], one["date"]) for one in filed_figures.marks_of(found, accepted or {})]


def test_a_period_is_marked_on_the_first_day_a_figure_other_than_zero_was_filed_for_the_line():
    zero = fact("2021-01-01", "2021-12-31", 0.0, "2022-02-20")
    then = fact("2021-01-01", "2021-12-31", 3.0, "2023-02-20")

    assert marks(facts(PaymentsForRepurchaseOfCommonStock=[zero])) == []
    assert marks(facts(PaymentsForRepurchaseOfCommonStock=[zero, then])) == [("buybacks", D("2021-12-31"), D("2023-02-20"))]


def test_a_dropped_tag_marks_its_line_and_a_strange_tag_does_not():
    options = [fact("2021-01-01", "2021-03-31", 3.0, "2021-05-01")]

    assert marks(facts(ProceedsFromStockOptionsExercised=options)) == [("shares_sold", D("2021-03-31"), D("2021-05-01"))]
    assert marks(facts(ProceedsFromSomethingElse=options)) == []


def test_a_mark_waits_for_the_acceptance_day_and_reads_no_period_that_is_not_over():
    late = facts(Assets=[fact(None, "2021-12-31", 5.0, "2022-02-20", "late")])

    assert marks(late, {"late": D("2022-03-04")}) == [("assets", D("2021-12-31"), D("2022-03-04"))]
    assert marks(facts(Assets=[fact(None, "2021-12-31", 5.0, "2021-11-20")])) == []


def test_the_dropped_tags_are_the_old_lists_less_the_approved_ones():
    from research.workstreams.phase_2 import filings_coverage as cover

    old = {**cover.FLOWS, **cover.BALANCES}
    gone = {item: tuple(tag for tag in old[item] if tag not in filed_figures.ITEMS[item].tags) for item in old}

    assert {item: tags for item, tags in filed_figures.DROPPED.items() if tags} == {item: tags for item, tags in gone.items() if tags}


# --- what a feature is handed ------------------------------------------------------------------------------

def view(companies: dict, *, as_of=AS_OF):
    made = [{**row, "filings": name} for name, tags in companies.items() for row in filed_figures.table_rows(facts(**tags), {})]
    month = calendar.Month("2022-06", as_of, D("2022-06-01"))
    keys = list(companies)
    tables = {"filed_figures": pd.DataFrame(made, columns=list(filed_figures.COLUMNS)),
              "filed_for": pd.DataFrame([{"date": as_of, "key": key, "filings": key} for key in keys], columns=["date", "key", "filings"])}
    source = SimpleNamespace(name=lambda key, day, entry: SimpleNamespace(splits=()))
    return interface.Panel(source, [month], {"2022-06": keys}, universe="sp500", tables=tables).at(as_of)


def test_a_blanked_figure_is_blank_and_no_later_tag_and_no_older_period_fills_it():
    """The control's first tag has nothing at all, and its second is used."""
    got = filed.figures(view({"A": {"NetIncomeLoss": three(5.0), "ProfitLoss": three(20.0)}, "B": {"ProfitLoss": three(20.0)}}), "net_income")

    assert pd.isna(got.loc["A", "value"]) and got.loc["A", "tag"] is None and got.loc["B", "value"] == 106.0


def test_a_first_tag_with_a_figure_is_used_though_a_later_tag_is_blanked():
    got = filed.figures(view({"A": {"NetIncomeLoss": three(20.0), "ProfitLoss": three(5.0)}}), "net_income")

    assert (got.loc["A", "tag"], got.loc["A", "value"]) == ("NetIncomeLoss", 106.0)


def test_a_blanked_revenue_takes_its_last_full_year_from_the_same_tag_alone():
    """A's second tag has a figure and another year, and neither is used. B's last full year is older than 200 days."""
    pieces = three(5.0)
    no_year = [fact("2020-10-01", "2021-09-30", 95.0, "2021-11-20"), fact("2020-10-01", "2020-12-31", 20.0, "2021-02-01"),
               fact("2021-10-01", "2021-12-31", 26.0, "2022-02-01"), fact("2020-10-01", "2020-12-31", 5.0, "2022-02-01", "again")]
    companies = {"A": {"Revenues": pieces, "SalesRevenueNet": three(20.0, year=200.0)}, "B": {"Revenues": no_year}}

    got = filed.figures(view(companies), "revenue")

    assert (got.loc["A", "value"], got.loc["A", "tag"], got.loc["A", "period_end"], bool(got.loc["A", "stands_in"])) == (100.0, "Revenues", D("2021-12-31"), True)
    assert (got.loc["B", "value"], got.loc["B", "period_end"], bool(got.loc["B", "stands_in"])) == (95.0, D("2021-09-30"), True)


def test_a_blanked_revenue_with_no_full_year_in_400_days_is_blank():
    old_year = [fact("2020-01-01", "2020-12-31", 80.0, "2021-02-20"), fact("2020-01-01", "2020-09-30", 60.0, "2020-11-01"),
                fact("2021-01-01", "2021-09-30", 75.0, "2021-11-01"), fact("2020-01-01", "2020-09-30", 5.0, "2021-11-01", "again")]
    late = D("2022-02-05")                                                                             # 401 days after 2020 ended

    assert pd.isna(filed.figures(view({"A": {"Revenues": old_year, "SalesRevenueNet": old_year[:3]}}, as_of=late), "revenue").loc["A", "value"])
    assert filed.figures(view({"A": {"Revenues": old_year}}, as_of=D("2022-02-04")), "revenue").loc["A", "value"] == 80.0


def test_only_revenue_has_the_way_out_and_gross_profit_does_not_follow_it():
    """Revenue alone may use its last full year: the gross profit put together from it is blank."""
    lines = {"Revenues": three(5.0), "CostOfRevenue": three(10.0, first=10.0, year=50.0, part=13.0)}
    got = view({"A": lines, "B": {**lines, "Revenues": three(20.0)}})

    assert bool(filed.figures(got, "revenue").loc["A", "stands_in"])
    assert pd.isna(filed.figures(got, "gross_profit").loc["A", "value"]) and filed.figures(got, "gross_profit").loc["B", "value"] == 53.0
    assert pd.isna(filed.figures(view({"A": {"NetIncomeLoss": three(5.0)}}), "net_income").loc["A", "value"])


def test_a_figure_a_year_before_that_was_blanked_is_blank():
    now = [fact("2022-01-01", "2022-12-31", 110.0, "2023-02-20"), fact("2023-01-01", "2023-03-31", 30.0, "2023-05-01")]
    when = D("2023-05-31")

    got = filed.figures(view({"A": {"NetIncomeLoss": three(5.0) + now}, "B": {"NetIncomeLoss": three(20.0) + now}}, as_of=when), "net_income")

    assert list(got["value"]) == [114.0, 114.0] and pd.isna(got.loc["A", "before"]) and got.loc["B", "before"] == 106.0
    assert got.loc["A", "before_period_end"] is None and got.loc["B", "before_period_end"] == D("2022-03-31")


# --- reading a blank as zero ---------------------------------------------------------------------------------

BOUGHT = "PaymentsForRepurchaseOfCommonStock"


def may_be_zero(lines, item="buybacks", as_of=AS_OF):
    return bool(filed.figures(view({"A": lines}, as_of=as_of), item).loc["A", "may_be_zero"])


def test_a_blank_may_be_zero_only_beside_an_operating_cash_flow_and_without_a_mark():
    a_quarter = [fact("2021-07-01", "2021-09-30", 3.0, "2021-11-01")]

    assert may_be_zero({OCF: three()})
    assert not may_be_zero({"NetIncomeLoss": three()})                              # no operating cash flow
    assert not may_be_zero({OCF: three(), BOUGHT: a_quarter})                       # filed, and no twelve months can be made
    assert not may_be_zero({OCF: three(), "PaymentsForRepurchaseOfEquity": a_quarter})             # under a dropped tag
    assert not may_be_zero({OCF: three(), BOUGHT: three()})                         # a figure is there


def test_the_mark_uses_only_what_was_public_by_the_day():
    after = {OCF: three(), BOUGHT: [fact("2021-07-01", "2021-09-30", 3.0, "2022-06-01")]}
    on = {OCF: three(), BOUGHT: [fact("2021-07-01", "2021-09-30", 3.0, "2022-05-31")]}

    assert may_be_zero(after) and not may_be_zero(on)


@pytest.mark.parametrize("start, end, expected", [("2021-01-01", "2021-03-31", True), ("2021-01-02", "2021-04-01", False), ("2022-01-01", "2022-03-31", False)])
def test_the_mark_looks_at_the_twelve_months_of_the_operating_cash_flow(start, end, expected):
    """The cash flow is the twelve months to 31 March 2022: a figure for a period that ended on 31 March 2021 is before them."""
    assert may_be_zero({OCF: three(), BOUGHT: [fact(start, end, 3.0, "2022-05-01")]}) is expected


def test_a_figure_blanked_for_two_bases_is_never_a_zero_and_nor_is_a_blanked_cash_flow_a_reason():
    assert not may_be_zero({OCF: three(), BOUGHT: three(5.0)})
    assert not may_be_zero({OCF: three(5.0)})


def test_a_name_with_no_facts_has_nothing_that_may_be_zero():
    got = filed.figures(view({"A": {}, "B": {OCF: three()}}), "buybacks")

    assert list(got["may_be_zero"]) == [False, True] and list(got["value"].isna()) == [True, True]
