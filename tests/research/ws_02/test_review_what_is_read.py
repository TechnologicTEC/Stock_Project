"""The checker's direct look at what WS-02's features read (research/reviews/ws_02/what_is_read.py) and its naming of each
difference's cause (differences.py), on made-up filings put through the lab's own maker of the table. No return is read."""
from __future__ import annotations

from datetime import date

import pandas as pd

from research.lab.features import filed
from research.reviews.ws_02 import compare, differences, what_is_read
from research.reviews.ws_02 import own_version as own
from tests.research.ws_02 import made_up

D = date.fromisoformat


class OneMonth:
    """A panel of the one made-up month."""

    def __init__(self, view):
        self.view = view

    def at(self, as_of):
        assert as_of == made_up.AS_OF
        return self.view

    def forget(self, as_of):
        pass


def read(companies: dict, codes: dict | None = None) -> dict:
    view = made_up.view(companies, codes)
    codes = {name: "3571" for name in companies} | (codes or {})
    label = made_up.MONTH.label
    tables = own.Tables(view.table("filed_figures"), view.table("filed_for"),
                        pd.DataFrame([(label, made_up.AS_OF, name) for name in companies], columns=["month", "as_of", "key"]),
                        pd.DataFrame([(label, name, code) for name, code in codes.items() if code], columns=["month", "key", "sic"]))
    features, _ = compare.the_workstreams()
    return what_is_read.read([made_up.MONTH], OneMonth(view), tables, features)


def test_a_plain_company_has_all_seven_and_breaks_no_rule():
    got = read({"A": made_up.company(), "BANK": made_up.company(times=3)}, {"BANK": "6021"})
    assert got["values"] == {entry: 1 for entry in what_is_read.LINES}
    assert got["names_that_could_have_a_value_by_year"] == {"2022": 1}                 # the bank is not counted
    assert all(got["the_rules"].values())
    assert got["the_day"]["oldest_figure_in_days"] == (made_up.AS_OF - D("2021-12-31")).days
    # a year before is read in 12 places: 2 in DGPA, 2 in INVCH, 1 in NOA and 7 in ACCR (assets, four lines and the two parts of the debt)
    assert got["a_year_before"]["days_apart"] == {"365": 12} and got["a_year_before"]["a_before_of_another_day_than_assets_before"] == 0
    assert got["how_noa_is_made"]["debt: figure"] == 1 and got["how_accr_is_made"]["debt: its two parts"] == 1
    assert all(not found["differences"] for found in got["the_differences"].values())


def never_and_had() -> dict:
    never = made_up.company(without=("short_term_investments",))
    had_some = made_up.company(short_term_investments=(None, 40.0))                   # 40 a year before, and no line this year
    return {"NEVER": never, "HAD": had_some}


def test_a_line_with_a_figure_a_year_before_is_not_read_as_zero():
    """Since the ruling of 24 Dec 2026 a balance's mark reaches back to last year's: HAD is blank, and its zero is not a wrong one."""
    got = read(never_and_had())
    assert got["values"]["WS02-NOA"] == got["values"]["WS02-ACCR"] == 1
    assert got["read_as_zero"]["WS02-NOA"]["short_term_investments"] == got["read_as_zero"]["WS02-ACCR"]["short_term_investments"] == 1
    assert got["the_year_before_was_not_zero"]["short_term_investments"]["a_figure_other_than_zero_a_year_before"] == 0


def test_a_line_read_as_zero_is_counted_and_so_is_a_year_before_that_was_not_zero(monkeypatch):
    """The control: with the mark as it was when the check was made, the look still finds what it was written to find."""
    monkeypatch.setattr(filed, "LAST_YEARS_BALANCE", filed.A_YEAR_OF_DAYS)
    got = read(never_and_had())
    assert got["read_as_zero"]["WS02-NOA"]["short_term_investments"] == 2
    assert got["read_as_zero"]["WS02-ACCR"]["short_term_investments"] == 2
    found = got["the_year_before_was_not_zero"]["short_term_investments"]
    assert found["read_as_zero"] == 2 and found["a_figure_other_than_zero_a_year_before"] == 1
    assert found["largest_size_beside_average_assets"] == 40.0 / 1900 and found["first"][0]["key"] == "HAD"
    assert found["over_0.01_of_average_assets"] == 1 and found["over_0.05_of_average_assets"] == 0


def test_why_a_name_has_no_value_is_the_first_line_that_is_blank():
    got = read({"A": made_up.company(), "NO_STOCK": made_up.company(without=("inventory",)), "NEW": made_up.company(inventory=(150.0, None)),
                "NO_GROSS": made_up.company(without=("gross_profit",))})
    assert got["why_no_value"]["WS02-INVCH"] == {"inventory: no figure": 1, "inventory: no figure a year before": 1}
    assert got["why_no_value"]["WS02-GPA"] == {"gross_profit: no figure": 1}
    assert got["values"]["WS02-INVCH"] == 2 and got["values"]["WS02-CFOA"] == 4


def reading(kind, tag="T", value=1.0, end="2021-12-31", before=float("nan"), before_end=None):
    return differences.Reading(kind, tag, value, D(end), before, None if before_end is None else D(before_end))


def cause(item, zero, needs_before, mine, theirs, day_before="2020-12-31", company=None):
    return differences.cause_of_line(item, zero, needs_before, mine, theirs, D(day_before), company, made_up.AS_OF, D("2021-12-31"))


def test_the_same_reading_has_no_cause():
    same = reading("figure", before=2.0, before_end="2020-12-31")
    assert cause("inventory", False, True, same, same) is None
    assert cause("cash", False, False, reading("figure"), reading("figure")) is None
    assert cause("short_term_investments", True, False, reading("zero"), reading("zero")) is None


def test_each_cause_is_named():
    made = cause("gross_profit", False, False, reading("another day"), reading("figure", tag="Revenues less CostOfRevenue"))
    assert made.startswith("gross_profit: made")
    earlier = cause("minority_interest", True, False, reading("zero"), reading("another day", value=0.0))
    assert earlier.startswith("minority_interest: earlier") and "is zero" in earlier
    window = cause("inventory", False, True, reading("figure", before=2.0, before_end="2020-12-19"), reading("figure"), day_before="2020-12-19")
    assert window == "inventory: window (a year before 377 days earlier)"
    two_days = cause("current_debt_all", False, True, reading("figure", before=2.0, before_end="2021-01-01"), reading("figure", before=2.0, before_end="2021-01-01"))
    assert two_days.startswith("current_debt_all: two days")
    other = cause("cash", False, False, reading("no figure"), reading("figure", tag="CashAndCashEquivalentsAtCarryingValue"))
    assert other == "cash: the checker no figure, the helper figure"


def test_a_mark_just_inside_a_year_is_named():
    rows = [(D("2021-02-20"), "short_term_borrowings", "ShortTermBorrowings", D("2021-01-02"), "filed, not zero", float("nan"))]
    company = own.Company(pd.DataFrame(rows, columns=["date", "item", "tag", "period_end", "kind", "value"]))
    said = cause("short_term_borrowings", True, False, reading("zero"), reading("no figure"), company=company)
    assert said.startswith("short_term_borrowings: mark") and "363 to 363 days" in said
