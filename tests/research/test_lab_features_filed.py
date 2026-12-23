"""
How a feature reads the lab's filed figures (research/lab/features/filed.py): by the public names of a view, on made-up
facts put through the lab's own table maker. No data file is read here. Beside each refusal is a control that gets through.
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


def fact(start, end, val, filed_on):
    return {**({"start": start} if start else {}), "end": end, "val": val, "filed": filed_on, "accn": "a", "form": "10-Q"}


def year(n, val, filed_on):
    return fact(f"{n}-01-01", f"{n}-12-31", val, filed_on)


def quarter(n, val, filed_on):
    return fact(f"{n}-01-01", f"{n}-03-31", val, filed_on)


def view(companies: dict, *, as_of=AS_OF, whose=None, splits=(), caps=()):
    """A view of one month. companies: {filings: {tag: rows}}; whose: {key: filings}, each its own by default."""
    rows = [{**row, "filings": name} for name, tags in companies.items() for row in filed_figures.figures_of(
        {"facts": {"us-gaap": {tag: {"units": {"shares" if "Shares" in tag else "USD": found}} for tag, found in tags.items()}}}, {})]
    whose = {name: name for name in companies} if whose is None else whose
    keys = list(whose) + ["NONE"]                                          # a member the lab has no filings for
    month = calendar.Month("2022-06", as_of, D("2022-06-01"))
    source = SimpleNamespace(name=lambda key, day, entry: SimpleNamespace(splits=tuple(splits)))
    tables = {"filed_figures": pd.DataFrame(rows, columns=list(filed_figures.COLUMNS)),
              "filed_for": pd.DataFrame([{"date": as_of, "key": key, "filings": of} for key, of in whose.items()], columns=["date", "key", "filings"]),
              "market_caps": pd.DataFrame([{"date": as_of, "key": key, "market_cap": cap} for key, cap in caps], columns=["date", "key", "market_cap"])}
    return interface.Panel(source, [month], {"2022-06": keys}, universe="sp500", tables=tables).at(as_of)


def value(got, key="A"):
    return got.loc[key, "value"]


THREE = [year(2021, 100.0, "2022-02-20"), quarter(2021, 20.0, "2021-05-01"), quarter(2022, 26.0, "2022-05-01")]


def test_every_name_has_a_row_and_a_blank_is_not_a_zero():
    got = filed.figures(view({"A": {"NetIncomeLoss": THREE}}), "net_income")

    assert list(got.index) == ["A", "NONE"]
    assert value(got) == 106.0 and pd.isna(value(got, "NONE"))
    assert (got.loc["A", "tag"], got.loc["A", "period_end"], got.loc["A", "known_on"]) == ("NetIncomeLoss", D("2022-03-31"), D("2022-05-01"))
    assert list(got["stands_in"]) == [False, False]


def test_a_figure_filed_the_day_after_is_not_seen_and_one_filed_on_the_day_is():
    after, on = ({"A": {"Assets": [fact(None, "2022-03-31", 5.0, day)]}} for day in ("2022-06-01", "2022-05-31"))

    assert pd.isna(value(filed.figures(view(after), "assets")))
    assert value(filed.figures(view(on), "assets")) == 5.0


def test_a_figure_older_than_200_days_is_blank_and_one_of_200_is_there():
    old, there = ({"A": {"Assets": [fact(None, end, 5.0, "2021-12-20")]}} for end in ("2021-11-11", "2021-11-12"))

    assert pd.isna(value(filed.figures(view(old), "assets")))
    assert value(filed.figures(view(there), "assets")) == 5.0
    assert pd.isna(value(filed.figures(view(there), "assets", max_age=100)))


@pytest.mark.parametrize("age", [0, 201, 400])
def test_a_feature_may_ask_for_less_than_200_days_and_never_for_more(age):
    with pytest.raises(ValueError, match="200 days"):
        filed.figures(view({"A": {}}), "assets", max_age=age)


def test_an_item_the_table_does_not_have_is_an_error_that_names_the_ones_it_has():
    with pytest.raises(KeyError, match="net_income"):
        filed.figures(view({"A": {}}), "earnings")


def test_the_first_tag_in_date_is_used_though_a_later_one_is_newer():
    """Rule 3. The later tag is used where the first has nothing in date."""
    both = {"A": {"NetIncomeLoss": [year(2021, 100.0, "2022-02-20")], "ProfitLoss": THREE}, "B": {"NetIncomeLoss": [year(2020, 90.0, "2021-02-20")], "ProfitLoss": THREE}}

    got = filed.figures(view(both), "net_income")

    assert list(got["tag"][:2]) == ["NetIncomeLoss", "ProfitLoss"] and list(got["value"][:2]) == [100.0, 106.0]


# --- revenue -----------------------------------------------------------------------------------------

LAST_YEAR = [year(2020, 80.0, "2021-02-20")]
WHEN = D("2021-11-30")                                                      # 2020 ended 334 days before


def test_revenue_falls_back_to_the_last_full_year_and_the_row_is_marked():
    got = filed.figures(view({"A": {"Revenues": LAST_YEAR}}, as_of=WHEN), "revenue")

    assert value(got) == 80.0 and bool(got.loc["A", "stands_in"]) and got.loc["A", "period_end"] == D("2020-12-31")


def test_the_fallback_is_for_revenue_alone_and_ends_at_400_days():
    assert pd.isna(value(filed.figures(view({"A": {"NetIncomeLoss": LAST_YEAR}}, as_of=WHEN), "net_income")))
    assert value(filed.figures(view({"A": {"Revenues": LAST_YEAR}}, as_of=D("2022-02-04")), "revenue")) == 80.0
    assert pd.isna(value(filed.figures(view({"A": {"Revenues": LAST_YEAR}}, as_of=D("2022-02-05")), "revenue")))


def test_a_current_figure_from_any_tag_comes_before_a_full_year_that_stands_in():
    """`Revenues` is first on the list and has last year alone; the third tag has the twelve months to September."""
    nine = [fact("2020-01-01", "2020-09-30", 60.0, "2020-11-01"), fact("2021-01-01", "2021-09-30", 75.0, "2021-11-01"), year(2020, 81.0, "2021-02-20")]
    third = "RevenueFromContractWithCustomerIncludingAssessedTax"

    got = filed.figures(view({"A": {"Revenues": LAST_YEAR, third: nine}, "B": {"Revenues": LAST_YEAR}}, as_of=WHEN), "revenue")

    assert (value(got), got.loc["A", "tag"], bool(got.loc["A", "stands_in"])) == (96.0, third, False)
    assert bool(got.loc["B", "stands_in"])


def test_a_feature_that_asks_for_fresher_figures_is_not_given_an_older_one_as_a_stand_in():
    """A figure 151 days old is current by the rule, so nothing stands in for it."""
    got = filed.figures(view({"A": {"Revenues": [year(2021, 100.0, "2022-02-20")]}}), "revenue", max_age=100)

    assert pd.isna(value(got))


# --- figures made from two others --------------------------------------------------------------------

def test_an_items_own_tag_comes_before_a_made_figure():
    own = {"A": {"GrossProfit": [year(2021, 45.0, "2022-02-20")], "Revenues": THREE, "CostOfRevenue": [year(2021, 60.0, "2022-02-20")]}}

    assert value(filed.figures(view(own), "gross_profit")) == 45.0


def test_a_made_figure_is_at_the_newest_period_that_both_lines_have():
    """Revenue has the twelve months to March, the cost the year to December alone."""
    got = filed.figures(view({"A": {"Revenues": THREE, "CostOfRevenue": [year(2021, 60.0, "2022-02-20")]}}), "gross_profit")

    assert (value(got), got.loc["A", "period_end"], got.loc["A", "tag"]) == (40.0, D("2021-12-31"), "Revenues less CostOfRevenue")


def test_gross_profit_takes_the_cost_of_the_year_that_stands_in_for_revenue():
    lines = {"Revenues": LAST_YEAR, "CostOfRevenue": [year(2020, 50.0, "2021-02-20")]}

    got = filed.figures(view({"A": lines, "B": {**lines, "CostOfRevenue": [year(2019, 50.0, "2020-02-20")]}}, as_of=WHEN), "gross_profit")

    assert value(got) == 30.0 and bool(got.loc["A", "stands_in"])
    assert pd.isna(value(got, "B"))                                         # another year's cost


def test_a_current_revenue_with_an_old_cost_makes_no_gross_profit():
    """Revenue is not standing in, so nothing older than 200 days is read. The control's revenue stands in."""
    lines = {"CostOfRevenue": [year(2020, 50.0, "2021-02-20")]}
    current = LAST_YEAR + [fact("2020-01-01", "2020-09-30", 60.0, "2020-11-01"), fact("2021-01-01", "2021-09-30", 75.0, "2021-11-01")]

    got = filed.figures(view({"A": {**lines, "Revenues": current}, "B": {**lines, "Revenues": LAST_YEAR}}, as_of=WHEN), "gross_profit")

    assert pd.isna(value(got)) and value(got, "B") == 30.0


def test_liabilities_are_assets_less_the_whole_groups_equity_and_else_the_parents():
    group = "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
    balance = lambda val: [fact(None, "2022-03-31", val, "2022-05-01")]  # noqa: E731
    lines = {"Assets": balance(100.0), "StockholdersEquity": balance(40.0)}

    got = filed.figures(view({"A": {**lines, group: balance(45.0)}, "B": lines, "C": {**lines, "Liabilities": balance(54.0)}}), "liabilities")

    assert list(got["value"][:3]) == [55.0, 60.0, 54.0]


# --- the year before ---------------------------------------------------------------------------------

def test_the_figure_a_year_before_is_under_the_same_tag_or_blank():
    now, then = fact(None, "2022-03-31", 5.0, "2022-05-01"), fact(None, "2021-03-31", 4.0, "2021-05-01")

    got = filed.figures(view({"A": {"StockholdersEquity": [now, then]},
                              "B": {"StockholdersEquity": [now], "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest": [then]}}), "equity")

    assert (got.loc["A", "before"], got.loc["A", "before_period_end"]) == (4.0, D("2021-03-31"))
    assert pd.isna(got.loc["B", "before"]) and value(got, "B") == 5.0


def test_a_year_of_52_or_53_weeks_still_finds_the_year_before():
    got = filed.figures(view({"A": {"Assets": [fact(None, "2022-04-02", 5.0, "2022-05-01"), fact(None, "2021-04-03", 4.0, "2021-05-01"),
                                               fact(None, "2021-01-02", 3.0, "2021-03-01")]}}), "assets")

    assert got.loc["A", "before"] == 4.0


# --- whose filings, shares, market caps ---------------------------------------------------------------

def test_a_later_company_is_never_handed_an_earlier_ones_figures():
    """The ticker is the new company's this month. The old one's newer balance is on the table and is not read."""
    two = {"old": {"Assets": [fact(None, "2022-03-31", 9.0, "2022-05-01")]}, "new": {"Assets": [fact(None, "2021-12-31", 5.0, "2022-02-20")]}}

    assert value(filed.figures(view(two, whose={"A": "new"}), "assets")) == 5.0
    assert value(filed.figures(view(two, whose={"A": "old"}), "assets")) == 9.0


def test_share_counts_are_on_the_days_basis_a_split_since_put_in_once():
    """Two for one on 10 May 2022, after both counts were filed: both are doubled. A count is not put on it twice."""
    counts = {"A": {"CommonStockSharesOutstanding": [fact(None, "2022-03-31", 10.0, "2022-05-01"), fact(None, "2021-03-31", 9.0, "2021-05-01")]}}
    already = {"A": {"CommonStockSharesOutstanding": [fact(None, "2022-03-31", 20.0, "2022-05-12"), fact(None, "2021-03-31", 9.0, "2021-05-01")]}}
    split = ((D("2022-05-10"), 2.0),)

    for lines in (counts, already):
        got = filed.figures(view(lines, splits=split), "shares_engine_tag")
        assert (value(got), got.loc["A", "before"]) == (20.0, 18.0)
    assert value(filed.figures(view(counts), "shares_engine_tag")) == 10.0


def test_the_market_caps_are_the_months_own():
    got = filed.market_caps(view({"A": {}}, caps=[("A", 7.0)]))

    assert got["A"] == 7.0 and pd.isna(got["NONE"]) and list(got.index) == ["A", "NONE"]


def test_the_share_of_values_from_each_tag_leaves_the_blanks_out():
    tags = [pd.Series({"A": "InterestExpense", "B": None}), pd.Series({"A": "InterestExpense", "B": "InterestExpenseDebt", "C": "InterestExpense"})]

    assert filed.share_by_tag(tags) == {"InterestExpense": 75.0, "InterestExpenseDebt": 25.0}


def test_a_view_without_the_tables_says_which_is_missing():
    month = calendar.Month("2022-06", AS_OF, D("2022-06-01"))

    with pytest.raises(KeyError, match="filed_figures"):
        filed.figures(interface.Panel(None, [month], {"2022-06": ["A"]}, universe="sp500").at(AS_OF), "assets")
