"""
The red team's reader with the new rules set beside the lab (research/workstreams/phase_2/filed_second_compare.py), and the count of what each decision
blanks (filed_decisions_count.py), on made-up facts and rows. No data file is read here.
"""
from __future__ import annotations

from datetime import date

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


# --- the count ----------------------------------------------------------------------------------------------------

def rows(**changes):
    base = [("A", "assets", 9.0, 4.0, False), ("A", "gross_profit", None, None, True), ("A", "long_term_debt", None, None, True), ("A", "goodwill", None, None, True),
            ("JCI", "assets", 7.0, 3.0, False), ("JCI", "goodwill", None, None, True)]
    out = [dict(zip(("key", "item", "value", "before", "may_be_zero"), row), date=DAY) for row in base]
    for row in out:
        row.update(changes.get(f"{row['key']}_{row['item']}", {}))
    return pd.DataFrame(out).astype({"value": float, "before": float})


NOW = dict(A_assets={"before": None}, A_gross_profit={"may_be_zero": False}, A_long_term_debt={"may_be_zero": False}, JCI_assets={"value": None, "before": None},
           JCI_goodwill={"may_be_zero": False})


def test_each_loss_is_put_down_to_its_own_decision():
    got = count.losses(rows(), rows(**NOW), RULINGS)

    assert {(row["item"], row["decision"], row["what"]): row["lost"] for row in got["lost"]} == {
        ("assets", "15, the year before filed again", "the figure a year before"): 1, ("gross_profit", "14, not an item that may be zero", "may be zero"): 1,
        ("long_term_debt", "14, an interest cost beside no debt", "may be zero"): 1, ("assets", "16, another company's months", "the figure"): 1,
        ("assets", "16, another company's months", "the figure a year before"): 1, ("goodwill", "16, another company's months", "may be zero"): 1}
    assert got["not put down to a decision"] == 0 and next(row for row in got["lost"] if row["decision"].startswith("15"))["of"] == 2


@pytest.mark.parametrize("change", [{"A_assets": {"value": 9.5}}, {"A_assets": {"before": 5.0}}, {"A_assets": {"value": None, "before": None}}, {"A_goodwill": {"value": 1.0}},
                                    {"A_goodwill": {"may_be_zero": False}}, {"A_assets": {"may_be_zero": True}}])
def test_a_change_that_no_decision_makes_is_counted_and_not_hidden(change):
    """A goodwill that lost its flag: the item is on the list and is no debt."""
    assert count.losses(rows(), rows(**{**NOW, **{key: {**NOW.get(key, {}), **value} for key, value in change.items()}}), RULINGS)["not put down to a decision"] == 1


def test_what_loses_over_5_percent_is_brought_but_not_an_item_taken_off_the_list():
    lost = [{"item": "a", "decision": "15, x", "what": "the figure a year before", "lost": 6, "of": 100}, {"item": "b", "decision": "15, x", "what": "the figure a year before", "lost": 5, "of": 100},
            {"item": "c", "decision": count.OFF_THE_LIST, "what": "may be zero", "lost": 100, "of": 100}, {"item": "d", "decision": count.BESIDE_INTEREST, "what": "may be zero", "lost": 9, "of": 100}]

    assert [row["item"] for row in count.over_the_line(lost)] == ["a", "d"]


def test_two_sides_with_other_rows_are_an_error():
    with pytest.raises(ValueError, match="the same member months"):
        count.losses(rows(), rows().iloc[1:], RULINGS)
