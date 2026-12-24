"""
Check 1 of the filed figures on the decisions of 24 Dec 2026 on the red team's review (rules 14 and 15): its second way's own reading of the figure a
year before and of a blank that may be a zero, on made-up facts. And two things of the maker. No data file is read here. Beside each
refusal is a control that gets through.
"""
from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from research.lab import filed_figures as filed
from research.lab.filed_other_tags import OTHER_TAGS
from research.workstreams.phase_2 import filed_check_two_ways as two_ways
from research.workstreams.phase_2 import filed_figures_make as make

D = date.fromisoformat
WHEN = D("2023-05-31")
OCF = "NetCashProvidedByUsedInOperatingActivities"


def fact(start, end, val, day, accn=None):
    return {**({"start": start} if start else {}), "end": end, "val": val, "filed": day, "accn": accn or day, "form": "10-Q"}


def facts(**tags):
    return {"facts": {"us-gaap": {tag: {"units": {"shares" if "SharesOutstanding" in tag else "USD": rows}} for tag, rows in tags.items()}}}


def balance(val, end, day):
    return fact(None, end, val, day)


NOW, THEN = balance(9.0, "2023-03-31", "2023-05-01"), balance(4.0, "2022-03-31", "2022-05-01")
A_YEAR = [fact("2022-01-01", "2022-12-31", 120.0, "2023-02-20"), fact("2022-01-01", "2022-03-31", 26.0, "2022-05-01"), fact("2023-01-01", "2023-03-31", 30.0, "2023-05-01")]
THE_ONE_BEFORE = [fact("2021-01-01", "2021-12-31", 100.0, "2022-02-20"), fact("2021-01-01", "2021-03-31", 20.0, "2021-05-01")]


def before(item, day=WHEN, accepted=None, **tags):
    reading = two_ways.second_reading(facts(**tags), accepted)
    return two_ways.year_before(reading, item, day, two_ways.second_way(reading, item, day))


# --- the year before ------------------------------------------------------------------------------------------

def test_the_second_way_reads_the_year_before_under_the_same_tag_or_says_there_is_none():
    group = "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"

    assert before("equity", StockholdersEquity=[NOW, THEN]) == (4.0, None) and before("equity", StockholdersEquity=[NOW], **{group: [THEN]}) == (None, None)
    assert before("assets", Assets=[NOW, balance(3.0, "2022-04-11", "2022-05-01")]) == (None, None)                              # 354 days before
    assert before("assets", Assets=[NOW, balance(3.0, "2022-04-10", "2022-05-01")]) == (3.0, None)                               # 355
    assert before("assets", Assets=[NOW, balance(3.0, "2022-04-08", "2022-05-01"), THEN]) == (4.0, None)                          # of two, the nearer to 365


@pytest.mark.parametrize("val, day, expected", [(4.4, "2023-05-01", (4.0, None)), (4.45, "2023-05-01", (None, "filed again")), (8.0, "2023-05-31", (None, "filed again")),
                                                (8.0, "2023-06-01", (4.0, None))])
def test_the_second_way_blanks_a_year_before_filed_again_far_from_the_first_by_the_day(val, day, expected):
    assert before("assets", Assets=[NOW, THEN, balance(val, "2022-03-31", day)]) == expected


def test_the_second_way_waits_for_the_later_filings_acceptance_day_when_told_to():
    rows = [NOW, THEN, balance(8.0, "2022-03-31", "2023-05-20")]

    assert before("assets", Assets=rows)[0] is None and before("assets", accepted={"2023-05-20": D("2023-06-01")}, Assets=rows)[0] == 4.0


def test_a_later_return_to_the_first_value_does_not_undo_it():
    assert before("assets", Assets=[NOW, THEN, balance(8.0, "2022-03-31", "2022-08-01"), balance(4.0, "2022-03-31", "2023-05-01")]) == (None, "filed again")


@pytest.mark.parametrize("year, part, expected", [(None, None, 106.0), (95.0, None, 106.0), (89.0, None, None), (None, 27.0, 106.0), (None, 38.0, None), (95.0, 20.0, None)])
def test_the_second_way_makes_twelve_months_again_from_the_newest_of_each_piece(year, part, expected):
    again = ([fact("2021-01-01", "2021-12-31", year, "2023-02-20", "x")] if year else []) + ([fact("2022-01-01", "2022-03-31", part, "2023-05-01", "y")] if part else [])
    now = fact("2022-04-01", "2023-03-31", 130.0, "2023-05-01", "z")

    assert before("net_income", NetIncomeLoss=[now, *THE_ONE_BEFORE, A_YEAR[1], *again])[0] == expected


def test_a_made_figure_is_held_to_both_lines_and_a_share_count_is_not_covered_but_is_told():
    lines = {"Assets": [balance(100.0, "2023-03-31", "2023-05-01"), balance(90.0, "2022-03-31", "2022-05-01")],
             "StockholdersEquity": [balance(40.0, "2023-03-31", "2023-05-01"), balance(50.0, "2022-03-31", "2022-05-01")]}
    again = lines["StockholdersEquity"] + [balance(44.0, "2022-03-31", "2023-05-01")]
    counts = [NOW, THEN, balance(8.0, "2022-03-31", "2023-05-01")]

    assert before("liabilities", **lines) == (40.0, None) and before("liabilities", Assets=lines["Assets"], StockholdersEquity=again) == (None, "filed again")
    assert before("shares_engine_tag", CommonStockSharesOutstanding=counts) == (4.0, "a share count filed again")
    assert before("shares_engine_tag", CommonStockSharesOutstanding=counts[:2]) == (4.0, None)


def test_a_blanked_year_before_and_a_blank_figure_have_none():
    assert before("assets", Assets=[NOW, balance(-4.0, "2022-03-31", "2022-05-01")]) == (None, None)
    assert before("assets", Assets=[THEN]) == (None, None)


def test_what_the_check_compares_of_the_year_before():
    assert two_ways.same_before(None, None) and two_ways.same_before(5.0, 5.0) and two_ways.same_before(5e9, 5e9 + 1)
    assert not two_ways.same_before(5.0, None) and not two_ways.same_before(None, 5.0) and not two_ways.same_before(5.0, 5.1)


# --- the comparison ------------------------------------------------------------------------------------------------

HANDED = ("Assets", D("2023-03-31"), 9.0, False, 4.0)


def side(**changes):
    return {**two_ways.NOTHING, "plain": {**two_ways.NOTHING["plain"], "assets": HANDED[:4]}, "before": {"assets": 4.0}, **changes}


@pytest.mark.parametrize("handed, zeros, other, expected", [
    (HANDED, set(), side(), []),
    ((*HANDED[:4], None), set(), side(), [("assets", "the year before", False)]),
    ((*HANDED[:4], 5.0), set(), side(), [("assets", "the year before", False)]),
    ((*HANDED[:4], None), set(), side(**{"before, waiting": {"assets": None}}), [("assets", "the year before", True)]),
    ((*HANDED[:2], 9.1, False, 4.0), set(), side(), [("assets", "the figure", False)]),
    (HANDED, {"goodwill"}, side(), [("goodwill", "may be zero", False)]),
    (HANDED, {"goodwill"}, side(**{"may be zero, waiting": ["goodwill"]}), [("goodwill", "may be zero", True)])])
def test_a_difference_in_the_year_before_is_seen_like_any_other(handed, zeros, other, expected):
    """(the item, what differs, does rule 1 explain it). As the red team planted it: a year before that the second way does not have."""
    assert two_ways.differences({"assets": handed, "market_cap": True}, zeros, other) == expected


@pytest.mark.parametrize("what, lab, second", [("the figure", 9.0, None), ("the year before", 4.0, 3.0), ("may be zero", True, False)])
def test_a_difference_is_asked_for_by_its_own_two_values(what, lab, second):
    """What a case that was read (filed_cases_read.py) is held to."""
    mine, other = {"assets": ("Assets", WHEN, 9.0, False, 4.0)}, {"plain": {"assets": None}, "before": {"assets": 3.0}, "may be zero": []}

    assert two_ways.asked_of("sp400", (("0000000001", None),), WHEN, "assets", what, mine, {"assets"}, other) == dict(
        index="sp400", filings="0000000001", day=WHEN, item="assets", what=what, lab=lab, other=second)


def test_what_one_set_of_filings_gives_for_a_day(monkeypatch):
    lines = facts(Assets=[NOW, THEN, balance(8.0, "2022-03-31", "2023-05-20")], CommonStockSharesOutstanding=[NOW, THEN, balance(8.0, "2022-03-31", "2023-05-01")],
                  **{OCF: A_YEAR})
    monkeypatch.setattr(make, "read_parts", lambda parts: (lines, {"2023-05-20": D("2023-06-01")}))

    got = two_ways.one_set((("1", None), [WHEN]))[WHEN]
    assert (got["before"]["assets"], got["before, waiting"]["assets"], got["before"]["shares_engine_tag"]) == (None, 4.0, 4.0)
    assert (got["year before filed again"], got["share count filed again"]) == (["assets"], ["shares_engine_tag"]) and "goodwill" in got["may be zero"]


# --- a blank that may be a zero ---------------------------------------------------------------------------------

def zero(item, **tags):
    found = facts(**{OCF: A_YEAR, **tags})
    return two_ways.may_be_zero(two_ways.second_reading(found), two_ways.not_zero(found), item, WHEN)


def test_the_second_way_has_the_list_of_its_own_and_it_is_the_tables():
    assert {item for item in filed.ITEMS if zero(item)} == two_ways.CAN_HAVE_NONE == filed.MAY_BE_ZERO


@pytest.mark.parametrize("val, day, expected", [(3.0, "2022-11-01", False), (0.0, "2022-11-01", True), (-3.0, "2022-11-01", True), (3.0, "2023-06-01", True)])
def test_the_second_way_gives_no_debt_item_a_zero_beside_an_interest_cost(val, day, expected):
    paid = {"InterestExpenseDebt": [fact("2022-07-01", "2022-09-30", val, day)]}

    assert [zero(item, **paid) for item in two_ways.THE_DEBT] == [expected] * 5 and zero("buybacks", **paid)
    assert zero("current_debt_all", LongTermDebtNoncurrent=[balance(5.0, "2023-03-31", "2023-05-01")], **paid)


@pytest.mark.parametrize("item", sorted(OTHER_TAGS))
def test_the_second_way_sees_every_other_tag_of_a_line(item):
    start = "2022-10-01" if filed.ITEMS[item].flow else None

    said = [[zero(item, **{tag: [fact(start, "2022-12-31", val, "2023-02-20")]}) for val in (5.0, 0.0)] for tag in OTHER_TAGS[item]]
    assert said == [[False, True]] * len(OTHER_TAGS[item])


@pytest.mark.parametrize("end, day, balances, flows", [("2022-03-31", "2023-05-01", False, True), ("2022-03-22", "2023-05-01", False, True), ("2022-03-21", "2023-05-01", True, True),
                                                       ("2022-04-01", "2023-05-01", False, False), ("2022-12-31", "2023-06-01", True, True)])
def test_the_second_way_looks_back_374_days_for_a_balance_and_365_for_a_line_of_twelve_months(end, day, balances, flows):
    assert zero("short_term_borrowings", CommercialPaper=[balance(5.0, end, day)]) is balances
    assert zero("buybacks", StockRepurchasedDuringPeriodValue=[fact("2022-01-01", end, 5.0, day)]) is flows


@pytest.mark.parametrize("item, first, second", [("minority_interest", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "StockholdersEquity"),
                                                 ("short_term_investments", "CashCashEquivalentsAndShortTermInvestments", "CashAndCashEquivalentsAtCarryingValue"),
                                                 ("short_term_investments", "CashCashEquivalentsAndShortTermInvestments", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents")])
def test_the_second_way_makes_the_marks_of_two_figures(item, first, second):
    end, day = "2023-03-31", "2023-05-01"
    below = item == "short_term_investments"

    assert not zero(item, **{first: [balance(6.0, end, day)], second: [balance(5.0, end, day)]})
    assert zero(item, **{first: [balance(5.0, end, day)], second: [balance(5.0, end, day)]}) and zero(item, **{first: [balance(6.0, end, day)]})
    assert zero(item, **{first: [balance(4.0, end, day)], second: [balance(5.0, end, day)]}) is below
    assert zero(item, **{first: [balance(6.0, end, day)], second: [balance(5.0, end, "2023-06-01")]})                              # not public yet


# --- the maker ------------------------------------------------------------------------------------------------------

def test_a_word_that_is_not_the_labs_is_an_error_and_not_a_blank():
    row = {"date": WHEN, "filings": "1", "item": "assets", "tag": "Assets", "period_end": WHEN, "kind": filed.AGAIN, "value": 5.0}
    assert list(make.typed(pd.DataFrame([{**row, "kind": kind} for kind in filed.KINDS]))["kind"]) == list(filed.KINDS)                   # the control

    for change in ({"kind": "given again"}, {"item": "asset"}, {"tag": "Asset"}):
        with pytest.raises(ValueError, match="none of the lab's"):
            make.typed(pd.DataFrame([row, {**row, **change}]))
