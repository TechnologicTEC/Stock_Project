"""
A figure below zero in a line that can never be is blank (the owner, 24 Dec 2026, ruling A on report 02b, Section 6): how the lab's table
is made and read, on made-up facts. The list is research/plans/filed-figures-items.md, Section 6. No data file is read here. Beside each
figure that must go blank is a control that stays.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

from research.lab import calendar, filed_figures
from research.lab.features import filed, interface

D = date.fromisoformat
AS_OF = D("2022-05-31")
OCF, SOLD, BOUGHT = "NetCashProvidedByUsedInOperatingActivities", "ProceedsFromIssuanceOfCommonStock", "PaymentsForRepurchaseOfCommonStock"


def fact(start, end, val, filed_on, accn=None):
    return {**({"start": start} if start else {}), "end": end, "val": val, "filed": filed_on, "accn": accn or filed_on, "form": "10-Q"}


def facts(**tags):
    return {"facts": {"us-gaap": {tag: {"units": {"shares" if "Shares" in tag else "USD": rows}} for tag, rows in tags.items()}}}


def three(year=100.0, first=20.0, part=26.0):
    return [fact("2021-01-01", "2021-12-31", year, "2022-02-20"), fact("2021-01-01", "2021-03-31", first, "2021-05-01"), fact("2022-01-01", "2022-03-31", part, "2022-05-01")]


def balance(val, day="2022-05-01", end="2022-03-31"):
    return fact(None, end, val, day)


def made(item, **tags):
    """[(period end, kind, value or None)] of one item."""
    return [(row["period_end"].isoformat(), row["kind"], None if row["value"] != row["value"] else row["value"])
            for row in filed_figures.figures_of(facts(**tags), {}) if row["item"] == item]


BLANK = filed_figures.BELOW


# --- the list --------------------------------------------------------------------------------------------------

def test_the_list_is_the_one_committed_before_it_was_built():
    text = (Path(__file__).resolve().parents[2] / "research" / "plans" / "filed-figures-items.md").read_text(encoding="utf-8")
    section = text.split("## 6. The lines that can never be below zero", 1)[1]
    on, off = (set(re.findall(r"[a-z]+(?:_[a-z]+)*", " ".join(row.split("|")[1] for row in part.splitlines() if row.startswith("| ") and "Items" not in row)))
               for part in section.split("**How it is read**")[0].split("**Not on it"))

    assert filed_figures.NEVER_BELOW_ZERO == on and set(filed_figures.ITEMS) - on == off and (len(on), len(off)) == (23, 17)


def test_none_of_the_lines_the_owner_named_is_on_it():
    assert not filed_figures.NEVER_BELOW_ZERO & {"revenue", "gross_profit", "operating_income", "pretax_income", "net_income", "income_tax", "operating_cash_flow", "equity",
                                                 "retained_earnings"}


# --- the table --------------------------------------------------------------------------------------------------

def test_a_year_filed_below_zero_is_blank_in_a_line_on_the_list_and_stays_in_one_that_is_not():
    year = three()[:1]
    below = [{**year[0], "val": -100.0}]

    assert made("buybacks", **{BOUGHT: below}) == [("2021-12-31", BLANK, None)] and made("buybacks", **{BOUGHT: year}) == [("2021-12-31", "full year", 100.0)]
    assert made("net_income", NetIncomeLoss=below) == [("2021-12-31", "full year", -100.0)]


def test_twelve_months_that_add_up_below_zero_are_blank():
    """Wynn's shape: the year says 4.7 and its own first part 841.9."""
    assert made("shares_sold", **{SOLD: three(4.7, 841.9, 0.0)})[-1] == ("2022-03-31", BLANK, None)
    assert made("shares_sold", **{SOLD: three(841.9, 841.9, 0.0)})[-1] == ("2022-03-31", "twelve months", 0.0)              # nothing is not below nothing
    assert made("operating_cash_flow", **{OCF: three(4.7, 841.9, 0.0)})[-1][1] == "twelve months"


@pytest.mark.parametrize("pieces", [(-100.0, 20.0, 260.0), (100.0, -20.0, 26.0), (100.0, 20.0, -26.0)])
def test_twelve_months_made_from_a_piece_below_zero_are_blank_whatever_they_add_up_to(pieces):
    assert pieces[0] + pieces[2] - pieces[1] > 0
    assert made("buybacks", **{BOUGHT: three(*pieces)})[-1] == ("2022-03-31", BLANK, None)
    assert made("net_income", NetIncomeLoss=three(*pieces))[-1][1] == "twelve months"


def test_a_balance_and_a_share_count_below_zero_are_blank_and_a_later_right_one_does_not_undo_it():
    assert made("long_term_debt_total", LongTermDebt=[balance(-5.0), balance(5.0, "2022-08-01")]) == [("2022-03-31", BLANK, None)]
    assert made("shares_engine_tag", CommonStockSharesOutstanding=[balance(-5.0)]) == [("2022-03-31", BLANK, None)]
    assert made("retained_earnings", RetainedEarningsAccumulatedDeficit=[balance(-5.0)]) == [("2022-03-31", "balance", -5.0)]
    assert made("debt_due_in_a_year", LongTermDebtCurrent=[balance(-5.0)]) == [("2022-03-31", "balance", -5.0)]


def test_a_figure_made_from_a_blanked_one_is_blank_and_one_made_below_zero_is_too():
    """Assets below zero blank the liabilities made from them. A parent's equity below zero does not: it is not on the list."""
    assert made("liabilities", Assets=[balance(-100.0)], StockholdersEquity=[balance(-140.0)]) == [("2022-03-31", BLANK, None)]                 # adds up to 40
    assert made("liabilities", Assets=[balance(100.0)], StockholdersEquity=[balance(-40.0)]) == [("2022-03-31", "balance", 140.0)]
    assert made("long_term_debt", LongTermDebt=[balance(5.0)], LongTermDebtCurrent=[balance(7.0)]) == [("2022-03-31", BLANK, None)]
    assert made("gross_profit", Revenues=three()[:1], CostOfRevenue=three(150.0)[:1]) == [("2021-12-31", "full year", -50.0)]


def test_two_bases_keep_their_own_name_where_both_hold():
    pieces = three(4.7, 841.9, 0.0) + [fact("2021-01-01", "2021-03-31", 5.0, "2022-05-01", "again")]

    assert made("shares_sold", **{SOLD: pieces})[-1][1] == filed_figures.BLANKED


# --- what a feature is handed --------------------------------------------------------------------------------------

def view(companies: dict):
    rows = [{**row, "filings": name} for name, tags in companies.items() for row in filed_figures.table_rows(facts(**tags), {})]
    month, keys = calendar.Month("2022-06", AS_OF, D("2022-06-01")), list(companies)
    tables = {"filed_figures": pd.DataFrame(rows, columns=list(filed_figures.COLUMNS)),
              "filed_for": pd.DataFrame([{"date": AS_OF, "key": key, "filings": key} for key in keys], columns=["date", "key", "filings"])}
    source = SimpleNamespace(name=lambda key, day, entry: SimpleNamespace(splits=()))
    return interface.Panel(source, [month], {"2022-06": keys}, universe="sp500", tables=tables).at(AS_OF)


def test_nothing_fills_the_blank_and_it_is_never_a_zero():
    """A's second tag and its older balance have figures, and neither is used. B's first tag is there, and its second is blanked."""
    sold = three(4.7, 841.9, 0.0)
    got = filed.figures(view({"A": {SOLD: sold, "ProceedsFromIssuanceOrSaleOfEquity": three(), OCF: three()}, "B": {SOLD: three(), "ProceedsFromIssuanceOrSaleOfEquity": sold}}), "shares_sold")

    assert pd.isna(got.loc["A", "value"]) and not got.loc["A", "may_be_zero"] and got.loc["B", "value"] == 106.0
    old = filed.figures(view({"A": {"Assets": [balance(9.0, "2022-02-20", "2021-12-31"), balance(-9.0)]}}), "assets")
    assert pd.isna(old.loc["A", "value"])


def test_the_figure_a_year_before_that_is_blanked_is_blank():
    now, then = balance(5.0), [balance(val, "2021-05-01", "2021-03-31") for val in (-4.0, 4.0)]
    got = filed.figures(view({"A": {"Assets": [now, then[0]]}, "B": {"Assets": [now, then[1]]}}), "assets")

    assert list(got["value"]) == [5.0, 5.0] and pd.isna(got.loc["A", "before"]) and got.loc["B", "before"] == 4.0
