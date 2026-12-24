"""
The red team's reader with the new rules set beside the lab (research/workstreams/phase_2/filed_second_compare.py), and the count of what each decision
blanks (filed_decisions_count.py), on made-up facts and rows. No data file is read here.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import pytest

from research.workstreams.phase_2 import filed_decisions_count as count
from research.workstreams.phase_2 import filed_second_compare as beside

D = date.fromisoformat
DAY = D("2023-05-31")
RULINGS = {"JCI": [{"key": "JCI", "first_as_of": "2023-05-31", "last_as_of": "2023-05-31", "ruling": "blank", "cik": ""}]}


# --- the comparison ---------------------------------------------------------------------------------------------

def facts(again):
    rows = [("2023-03-31", 9.0, "2023-05-01"), ("2022-03-31", 4.0, "2022-05-01"), *([("2022-03-31", again, "2023-05-01")] if again else [])]
    return {"facts": {"us-gaap": {"Assets": {"units": {"USD": [{"end": end, "val": val, "filed": day, "accn": day, "form": "10-Q"} for end, val, day in rows]}}}}}


def lab(value, before, zero=False):
    """The lab's side of every item: blank, but for assets."""
    end, known = D("2023-03-31"), D("2023-05-01")
    return {(DAY, item): (value, before, zero, "Assets", end, known) if item == "assets" else (None, None, False, None, None, None) for item in beside.ITEMS}


@pytest.mark.parametrize("again, before, kind", [(8.0, None, "agree"), (8.0, 4.0, "a year before there, blank here"), (None, 4.0, "agree"), (4.2, None, "blank there, a year before here")])
def test_a_year_before_that_rule_15_blanks_is_a_difference_only_where_the_lab_still_hands_it(monkeypatch, again, before, kind):
    monkeypatch.setattr(beside.compare, "facts_of", lambda cik: facts(again))
    monkeypatch.setattr(beside.compare, "acceptance_of", lambda cik: {})

    counts, rows, days = beside.own_side(("0000000001", {DAY: 2}, lab(9.0, before)))
    of_assets = {key[3]: n for key, n in counts.items() if key[:2] == ("all five", "assets")}
    assert of_assets == {kind: 2} and sum(n for key, n in counts.items() if key[0] == "all five" and key[3] != "agree") == (0 if kind == "agree" else 2)
    assert (len(rows) == 1) is (kind != "agree") and days == {"the same day": 1}


def test_a_day_the_lab_knew_a_figure_before_it_was_public_is_counted(monkeypatch):
    monkeypatch.setattr(beside.compare, "facts_of", lambda cik: facts(None))
    monkeypatch.setattr(beside.compare, "acceptance_of", lambda cik: {"2023-05-01": "2023-05-03T15:00:00.000Z"})

    assert beside.own_side(("0000000001", {DAY: 1}, lab(9.0, 4.0)))[2] == {"the lab's day earlier": 1}


@pytest.mark.parametrize("kind, there, here, what, lab_has, reader_has", [
    ("a year before there, blank here", (9.0, 4.0, False), (9.0, None, False), "the year before", 4.0, None), ("a figure: two apart", (9.0, 4.0, False), (8.0, 4.0, False), "the figure", 9.0, 8.0),
    ("not there, may be zero here", (None, None, False), (None, None, True), "may be zero", False, True)])
def test_a_difference_is_asked_for_by_its_own_two_values(kind, there, here, what, lab_has, reader_has):
    """What a case that was read (filed_cases_read.py) is held to. The kind is the red team's word for the first of the three that differs."""
    assert beside.compare.kind_of(there, here) == kind
    row = {"filings": "0000000001", "day": DAY, "item": "assets", "kind": kind, "lab": there, "reader": [*here, "Assets"]}
    assert beside.asked_of("sp400", row) == dict(index="sp400", filings="0000000001", day=DAY, item="assets", what=what, lab=lab_has, other=reader_has)


def test_a_case_read_for_a_year_before_covers_no_row_whose_flag_differs_too():
    row = {"filings": "0000000001", "day": DAY, "item": "assets", "kind": "a year before there, blank here", "lab": (9.0, 4.0, True), "reader": [9.0, None, False]}

    assert beside.asked_of("sp400", row)["what"] == "more than one"


# --- the count ----------------------------------------------------------------------------------------------------

UNTIL = D("2023-03-31")                                                          # the last day of the operating cash flow
OF = {"A": "0000000001", "JCI": "0000000002"}


def rows(**changes):
    base = [("A", "assets", 9.0, 4.0, False), ("A", "gross_profit", None, None, True), ("A", "long_term_debt", None, None, True), ("A", "goodwill", None, None, True),
            ("A", "buybacks", None, None, True), ("A", "operating_cash_flow", 5.0, 5.0, False), ("JCI", "assets", 7.0, 3.0, False), ("JCI", "goodwill", None, None, True)]
    out = [dict(zip(("key", "item", "value", "before", "may_be_zero"), row), date=DAY, filings=OF[row[0]], period_end=UNTIL if row[2] else None) for row in base]
    for row in out:
        row.update(changes.get(f"{row['key']}_{row['item']}", {}))
    return pd.DataFrame(out).astype({"value": float, "before": float})


def table(*marks):
    """The table's rows of marks: (item, days before the cash flow's last day, the day it was public, and `interest` for an interest cost above zero)."""
    out = [{"date": D(known), "filings": OF["A"], "item": item, "period_end": UNTIL - timedelta(days=back), "kind": "filed, above zero" if item == "interest_expense" else "filed, not zero"}
           for item, back, known in marks]
    return pd.DataFrame(out, columns=["date", "filings", "item", "period_end", "kind"])


PUBLIC = "2023-05-01"
INTEREST = ("interest_expense", 0, PUBLIC)
NOW = dict(A_assets={"before": None}, A_gross_profit={"may_be_zero": False}, A_long_term_debt={"may_be_zero": False}, JCI_assets={"value": None, "before": None},
           JCI_goodwill={"may_be_zero": False})


def test_each_loss_is_put_down_to_its_own_decision():
    got = count.losses(rows(), rows(**NOW), RULINGS, table(INTEREST))

    assert {(row["item"], row["decision"], row["what"]): row["lost"] for row in got["lost"]} == {
        ("assets", "15, the year before filed again", "the figure a year before"): 1, ("gross_profit", "14, not an item that may be zero", "may be zero"): 1,
        ("long_term_debt", "14, an interest cost beside no debt", "may be zero"): 1, ("assets", "16, another company's months", "the figure"): 1,
        ("assets", "16, another company's months", "the figure a year before"): 1, ("goodwill", "16, another company's months", "may be zero"): 1}
    assert got["not put down to a decision"] == 0 and next(row for row in got["lost"] if row["decision"].startswith("15"))["of"] == 2


INTEREST_COST, OTHER_TAG, LAST_YEAR = "14, an interest cost beside no debt", "17, another tag for the same line", "19, last year's balance"


@pytest.mark.parametrize("item, marks, told", [
    ("goodwill", [("goodwill", 0, PUBLIC)], {OTHER_TAG}), ("goodwill", [("goodwill", 364, PUBLIC)], {OTHER_TAG}),
    ("goodwill", [("goodwill", 365, PUBLIC)], {LAST_YEAR}), ("goodwill", [("goodwill", 374, PUBLIC)], {LAST_YEAR}), ("goodwill", [("goodwill", 375, PUBLIC)], set()),
    ("goodwill", [("goodwill", -1, PUBLIC)], set()), ("goodwill", [("goodwill", 0, "2023-06-01")], set()), ("goodwill", [("inventory", 0, PUBLIC)], set()), ("goodwill", [INTEREST], set()),
    ("goodwill", [("goodwill", 0, PUBLIC), ("goodwill", 365, PUBLIC)], {OTHER_TAG, LAST_YEAR}),
    ("buybacks", [("buybacks", 364, PUBLIC)], {OTHER_TAG}), ("buybacks", [("buybacks", 365, PUBLIC)], set()),
    ("long_term_debt", [INTEREST], {INTEREST_COST}), ("long_term_debt", [("interest_expense", 365, PUBLIC)], set()), ("long_term_debt", [("interest_expense", 0, "2023-06-01")], set()),
    ("long_term_debt", [INTEREST, ("long_term_debt", 0, PUBLIC), ("long_term_debt", 370, PUBLIC)], {INTEREST_COST, OTHER_TAG, LAST_YEAR})])
def test_a_flag_lost_by_a_listed_item_is_put_down_to_every_rule_that_holds_it_back_and_counted_once_in_all(item, marks, told):
    now = rows(**{f"A_{item}": {"may_be_zero": False}})
    got = count.losses(rows(), now, {}, table(*marks))

    assert {row["decision"]: (row["item"], row["what"], row["lost"], row["of"]) for row in got["lost"]} == {one: (item, "may be zero", 1, 2 if item == "goodwill" else 1) for one in told}
    assert got["zeros held back"] == [{"item": item, "held back": 1, "of": 2 if item == "goodwill" else 1, "still may be zero": 1 if item == "goodwill" else 0}]
    assert got["not put down to a decision"] == (0 if told else 1)


def test_an_interest_cost_takes_no_flag_where_one_of_the_debt_items_is_there():
    there = {"value": 2.0, "may_be_zero": False}
    more = [frame.assign(item=frame["item"].replace({"gross_profit": "debt_due_in_a_year"})) for frame in (rows(A_gross_profit=there), rows(A_gross_profit=there, A_long_term_debt={"may_be_zero": False}))]

    got = count.losses(*more, {}, table(INTEREST))
    assert got["lost"] == [] and got["not put down to a decision"] == 1


@pytest.mark.parametrize("change", [{"A_assets": {"value": 9.5}}, {"A_assets": {"before": 5.0}}, {"A_assets": {"value": None, "before": None}}, {"A_goodwill": {"value": 1.0}},
                                    {"A_goodwill": {"may_be_zero": False}}, {"A_assets": {"may_be_zero": True}}])
def test_a_change_that_no_decision_makes_is_counted_and_not_hidden(change):
    """A goodwill that lost its flag with no mark of its own: nothing tells why."""
    now = rows(**{**NOW, **{key: {**NOW.get(key, {}), **value} for key, value in change.items()}})
    assert count.losses(rows(), now, RULINGS, table(INTEREST))["not put down to a decision"] == 1


def test_only_figures_and_years_before_are_brought_an_items_losses_to_every_decision_together():
    before, again, another = "the figure a year before", "15, x", "16, x"
    lost = [{"item": "a", "decision": again, "what": before, "lost": 6, "of": 100}, {"item": "b", "decision": again, "what": before, "lost": 5, "of": 100},
            {"item": "c", "decision": count.OFF_THE_LIST, "what": "may be zero", "lost": 100, "of": 100}, {"item": "d", "decision": count.BESIDE_INTEREST, "what": "may be zero", "lost": 9, "of": 100},
            {"item": "e", "decision": again, "what": before, "lost": 3, "of": 100}, {"item": "e", "decision": another, "what": before, "lost": 3, "of": 100},
            {"item": "f", "decision": again, "what": before, "lost": 3, "of": 100}, {"item": "f", "decision": another, "what": "the figure", "lost": 3, "of": 100}]

    assert count.over_the_line(lost) == [{"item": "a", "what": before, "lost": 6, "of": 100}, {"item": "e", "what": before, "lost": 6, "of": 100}]


def test_two_sides_with_other_rows_are_an_error():
    with pytest.raises(ValueError, match="the same member months"):
        count.losses(rows(), rows().iloc[1:], RULINGS, table())
