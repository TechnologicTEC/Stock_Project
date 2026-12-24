"""
The second reader of the filed figures with rules 14, 15 and 17 to 19 in it (research/workstreams/phase_2/filed_second_reader.py),
held to the words it was written from: research/plans/filed-figures-design.md, those rules, and
filed-figures-items.md, Sections 7 and 8. Every company here is made up. Nothing is read from disk.
"""
from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta

import pytest

from research.lab.filed_other_tags import OF_TWO_FIGURES, OTHER_TAGS
from research.reviews.filed_figures import own_reader as R
from research.workstreams.phase_2 import filed_second_reader as S

D = date.fromisoformat
GROUP = "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
BOTH = pytest.mark.parametrize("choices", [R.COMMITTED, R.THE_LABS], ids=["own", "lab"])

SIXTEEN = {"buybacks", "dividends_paid", "shares_sold", "debt_raised", "debt_repaid", "long_term_debt", "debt_due_in_a_year",
           "short_term_borrowings", "current_debt_all", "long_term_debt_total", "short_term_investments", "minority_interest",
           "preferred_stock", "goodwill", "inventory", "research_and_development"}
FIVE = {"long_term_debt", "debt_due_in_a_year", "short_term_borrowings", "current_debt_all", "long_term_debt_total"}


def row(end, val, filed, start=None, accn="a-1", form="10-Q"):
    out = {"end": end, "val": val, "accn": accn, "form": form, "filed": filed}
    if start:
        out["start"] = start
    return out


def facts(tags, unit="USD", taxonomy="us-gaap"):
    return {"cik": 1, "entityName": "Made Up Inc", "facts": {taxonomy: {tag: {"units": {unit: rows}} for tag, rows in tags.items()}}}


def company(tags, choices=R.COMMITTED, unit="USD", taxonomy="us-gaap", **more):
    return S.RuledCompany([(facts(tags, unit, taxonomy), None)], {}, choices, **more)


def cash_flow(**more):
    """An operating cash flow for the year 2018, public on 20 February 2019, and the tags given."""
    return {"NetCashProvidedByUsedInOperatingActivities": [row("2018-12-31", 50, "2019-02-20", start="2018-01-01", form="10-K")], **more}


def may_be_zero(one, day="2019-03-31"):
    return {name for name, got in one.handed(D(day)).items() if got.may_be_zero}


def a_year(val, end="2018-12-31", filed="2019-02-20", start="2018-01-01"):
    return row(end, val, filed, start=start, form="10-K")


def balances(*again, first=1000):
    """Assets at 31 March 2018 (first filed 1 May 2018) and a year on; `again`: (value, day) of the first one filed again."""
    return {"Assets": [row("2018-03-31", first, "2018-05-01"), row("2019-03-31", 2000, "2019-05-01")]
            + [row("2018-03-31", value, day) for value, day in again]}


YEAR, QUARTER, PART = ("2018-01-01", "2018-12-31"), ("2019-01-01", "2019-03-31"), ("2018-01-01", "2018-03-31")


def flows(*again, year=1000, quarter=300, part=250, tag="NetIncomeLoss"):
    """Twelve months to 31 March 2019, known on 1 May 2019 (year + quarter - part), and those to 31 March 2020, known on
    1 May 2020. `again`: (piece, value, day) of a piece of the first one filed again."""
    rows = [row("2018-03-31", part, "2018-05-02", start="2018-01-01"), a_year(year),
            row("2019-03-31", quarter, "2019-05-01", start="2019-01-01"),
            a_year(5000, "2019-12-31", "2020-02-20", "2019-01-01"), row("2020-03-31", quarter, "2020-05-01", start="2020-01-01")]
    return {tag: rows + [row(end, value, day, start=start) for (start, end), value, day in again]}


def before(one, name, day):
    return one.handed(D(day))[name].year_before


# --- rule 14: the sixteen items ------------------------------------------------------------------------------

@BOTH
def test_a_blank_may_be_zero_for_the_sixteen_items_and_no_other(choices):
    one = company(cash_flow(), choices)

    assert one.handed(D("2019-03-31"))["revenue"].value is None
    assert may_be_zero(one) == SIXTEEN
    assert S.MAY_BE_NONE == SIXTEEN and set(S.DEBT_ITEMS) == FIVE


def test_an_item_of_the_sixteen_still_needs_the_cash_flow_and_no_mark():
    marked = company(cash_flow(PaymentsForRepurchaseOfEquity=[a_year(12)]))

    assert may_be_zero(marked) == SIXTEEN - {"buybacks"}
    assert may_be_zero(company({"Assets": [row("2018-12-31", 400, "2019-02-20")]})) == set()


# --- rule 14: the five debt items beside an interest cost ----------------------------------------------------

@BOTH
@pytest.mark.parametrize("tag", R.ITEMS["interest_expense"].tags)
def test_no_debt_item_may_be_zero_beside_an_interest_cost_above_zero(choices, tag):
    assert may_be_zero(company(cash_flow(**{tag: [a_year(5)]}), choices)) == SIXTEEN - FIVE


@pytest.mark.parametrize("cost", [0, -5])
def test_an_interest_cost_of_zero_or_below_takes_nothing_away(cost):
    assert may_be_zero(company(cash_flow(InterestExpense=[a_year(cost)]))) == SIXTEEN
    assert may_be_zero(company(cash_flow(InterestExpense=[a_year(5)]))) == SIXTEEN - FIVE          # the same with a cost above zero


@pytest.mark.parametrize("read_causes", [True, False])
def test_an_interest_cost_counts_with_no_start_day_and_where_no_twelve_months_can_be_made_of_it(read_causes):
    on_a_day = company(cash_flow(InterestExpense=[row("2018-12-31", 5, "2019-02-20")]), read_causes=read_causes)
    one_quarter = company(cash_flow(InterestExpense=[row("2018-06-30", 5, "2018-08-01", start="2018-04-01")]), read_causes=read_causes)

    assert one_quarter.handed(D("2019-03-31"))["interest_expense"].value is None
    assert may_be_zero(on_a_day) == may_be_zero(one_quarter) == SIXTEEN - FIVE


@pytest.mark.parametrize("end, counts", [("2017-12-31", False), ("2018-01-01", True), ("2018-12-31", True), ("2019-01-01", False)])
def test_the_interest_cost_is_of_the_365_days_up_to_the_cash_flows_last_day(end, counts):
    one = company(cash_flow(InterestExpense=[row(end, 5, "2019-02-20", start="2017-11-01")]))

    assert may_be_zero(one) == (SIXTEEN - FIVE if counts else SIXTEEN)


def test_an_interest_cost_counts_from_the_day_it_is_public():
    one = company(cash_flow(InterestExpense=[a_year(5, filed="2019-03-15")]))

    assert may_be_zero(one, "2019-03-14") == SIXTEEN
    assert may_be_zero(one, "2019-03-15") == SIXTEEN - FIVE


def test_where_one_debt_item_is_there_the_others_are_judged_by_their_own_marks():
    tags = cash_flow(InterestExpense=[a_year(5)], LongTermDebtNoncurrent=[row("2018-12-31", 700, "2019-02-20")])
    marked = dict(tags, ShortTermBorrowings=[row("2018-12-30", 9, "2019-02-20"), row("2018-12-31", 0, "2019-02-20")])

    long = {"long_term_debt", "long_term_debt_total"}                                             # the one is there, and is another tag of the other
    assert may_be_zero(company(tags)) == SIXTEEN - long
    # short-term borrowings are there, at zero: 9 the day before is a mark for the two lines that have or had that tag
    assert may_be_zero(company(marked, R.THE_LABS)) == SIXTEEN - long - {"short_term_borrowings", "debt_due_in_a_year", "current_debt_all"}


def test_a_debt_figure_blanked_by_a_ruling_counts_as_blank():
    below = {"LongTermDebtNoncurrent": [row("2018-12-31", -5, "2019-02-20")]}

    assert may_be_zero(company(cash_flow(**below, InterestExpense=[a_year(5)]))) == SIXTEEN - FIVE
    assert may_be_zero(company(cash_flow(**below))) == SIXTEEN - {"long_term_debt", "long_term_debt_total"}


# --- rule 17: another tag for the same line ------------------------------------------------------------------

PAIRS = [(item, tag) for item, tags in OTHER_TAGS.items() for tag in tags]


def test_the_lists_are_of_the_sixteen_items():
    assert set(OTHER_TAGS) == SIXTEEN and set(OF_TWO_FIGURES) == {"minority_interest", "short_term_investments"} and len(PAIRS) > 350


@BOTH
@pytest.mark.parametrize("start", [None, "2018-01-01"])
def test_a_figure_other_than_zero_under_any_other_tag_of_the_line_leaves_the_mark_and_gives_no_figure(choices, start):
    for item, tag in PAIRS:
        got = {value: company(cash_flow(**{tag: [row("2018-12-31", value, "2019-02-20", start=start)]}), choices).handed(D("2019-03-31"))[item]
               for value in (7, -7, 0)}
        assert [got[value].may_be_zero for value in (7, -7, 0)] == [False, False, True], (item, tag)
        assert all(one.value is None and one.year_before is None for one in got.values()), (item, tag)


def test_another_tags_mark_is_for_its_own_lines_alone():
    assert may_be_zero(company(cash_flow(GoodwillGross=[row("2018-12-31", 7, "2019-02-20")]))) == SIXTEEN - {"goodwill"}
    assert may_be_zero(company(cash_flow(ProceedsFromRepaymentsOfDebt=[a_year(7)]))) == SIXTEEN - {"debt_raised", "debt_repaid"}
    assert may_be_zero(company(cash_flow(MarketableSecurities=[row("2018-12-31", 7, "2019-02-20")]))) == SIXTEEN      # on no list


def test_another_tags_mark_holds_from_the_first_day_it_was_public():
    rows = [row("2018-12-31", 0, "2019-02-20"), row("2018-12-31", 7, "2019-03-10"), row("2018-12-31", 9, "2019-03-20"), row("2018-12-31", 0, "2019-03-25")]
    one = company(cash_flow(InventoryGross=rows))

    assert may_be_zero(one, "2019-03-09") == SIXTEEN
    assert may_be_zero(one, "2019-03-10") == may_be_zero(one, "2019-03-31") == SIXTEEN - {"inventory"}


def test_the_other_tags_are_read_by_the_readers_own_rules():
    def left(form="10-Q", filed="2019-02-20", accn="a-1", unit="USD", until=None, choices=R.COMMITTED, day="2019-03-31"):
        other = facts({"InventoryGross": [row("2018-12-31", 7, filed, form=form, accn=accn)]}, unit=unit)
        one = S.RuledCompany([(facts(cash_flow()), None), (other, until)], {"late": "2019-03-15T15:00:00.000Z"}, choices)
        return "inventory" not in may_be_zero(one, day)

    assert left() and left(form="10-K/A") and left(form="8-K")
    assert not left(form="10-KT") and not left(form="8-K", choices=R.Choices(forms="periodic")) and left(choices=R.Choices(forms="periodic"))
    assert not left(filed="2018-12-30") and left(filed="2018-12-31") and not left(unit="EUR")     # a period that ends after its day; not in dollars
    assert not left(accn="late", day="2019-03-14") and left(accn="late", day="2019-03-15")        # the acceptance day
    assert not left(until=D("2019-02-19")) and left(until=D("2019-02-20"))                        # a joined set reads up to its day


# --- rule 17: the two marks made from two figures ------------------------------------------------------------

def on_a_day(*values, end="2018-12-31"):
    return [row(end, value, day) for value, day in values]


@BOTH
@pytest.mark.parametrize("group, parent, marked", [(130, 100, True), (90, 100, True), (100, 100, False)])
def test_the_groups_equity_apart_from_the_parents_is_a_mark_for_minority_interest(choices, group, parent, marked):
    one = company(cash_flow(**{GROUP: on_a_day((group, "2019-02-20")), "StockholdersEquity": on_a_day((parent, "2019-02-20"))}), choices)

    assert may_be_zero(one) == SIXTEEN - ({"minority_interest"} if marked else set())
    assert one.handed(D("2019-03-31"))["minority_interest"].value is None


TOGETHER, CASH, RESTRICTED = "CashCashEquivalentsAndShortTermInvestments", "CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"


@BOTH
@pytest.mark.parametrize("cash, restricted, marked", [(80, None, True), (90, None, False), (95, None, False), (None, 80, True), (None, 95, False),
                                                      (90, 80, True), (80, 95, True), (90, 95, False), (None, None, False)])
def test_cash_with_investments_above_cash_is_a_mark_for_short_term_investments(choices, cash, restricted, marked):
    tags = {tag: on_a_day((value, "2019-02-20")) for tag, value in ((TOGETHER, 90), (CASH, cash), (RESTRICTED, restricted)) if value is not None}

    assert may_be_zero(company(cash_flow(**tags), choices)) == SIXTEEN - ({"short_term_investments"} if marked else set())


def test_a_mark_of_two_figures_is_of_one_day_as_first_filed_and_dated_the_later():
    later = company(cash_flow(**{GROUP: on_a_day((130, "2019-02-20")), "StockholdersEquity": on_a_day((100, "2019-03-15"))}))
    two_days = company(cash_flow(**{GROUP: on_a_day((130, "2019-02-20")), "StockholdersEquity": on_a_day((100, "2019-02-20"), end="2018-12-30")}))
    changed = company(cash_flow(**{GROUP: on_a_day((100, "2019-02-20"), (130, "2019-03-01")), "StockholdersEquity": on_a_day((100, "2019-02-20"))}))
    put_right = company(cash_flow(**{GROUP: on_a_day((130, "2019-02-20"), (100, "2019-03-01")), "StockholdersEquity": on_a_day((100, "2019-02-20"))}))

    assert may_be_zero(later, "2019-03-14") == SIXTEEN and may_be_zero(later, "2019-03-15") == SIXTEEN - {"minority_interest"}
    assert may_be_zero(two_days) == may_be_zero(changed) == SIXTEEN
    assert may_be_zero(put_right) == SIXTEEN - {"minority_interest"}


# --- rule 18: the tag that failed its test --------------------------------------------------------------------

@BOTH
def test_nothing_is_read_from_the_tag_of_investments_that_failed_its_test(choices):
    failed = company(cash_flow(AvailableForSaleSecuritiesCurrent=on_a_day((7, "2019-02-20"))), choices).handed(D("2019-03-31"))["short_term_investments"]
    own = company(cash_flow(MarketableSecuritiesCurrent=on_a_day((7, "2019-02-20"))), choices).handed(D("2019-03-31"))["short_term_investments"]

    assert (failed.value, failed.may_be_zero) == (None, False)
    assert own.value == 7


# --- rule 19: how far back a mark counts ----------------------------------------------------------------------

@BOTH
@pytest.mark.parametrize("tag", ["Goodwill", "GoodwillGross"])
@pytest.mark.parametrize("end, counts", [("2017-12-21", False), ("2017-12-22", True), ("2017-12-31", True), ("2018-12-31", True), ("2019-01-01", False)])
def test_a_balances_mark_counts_to_374_days_before_the_cash_flows_last_day(choices, tag, end, counts):
    rows = [row(end, 7, "2019-02-20")] if end != "2018-12-31" or tag != "Goodwill" else [row(end, -7, "2019-02-20")]      # below zero: blank, and a mark
    one = company(cash_flow(**{tag: rows}), choices)

    if end == "2019-01-01" and tag == "Goodwill":
        assert one.handed(D("2019-03-31"))["goodwill"].value == 7                                 # a figure in date is no blank
    else:
        assert may_be_zero(one) == (SIXTEEN - {"goodwill"} if counts else SIXTEEN)


@pytest.mark.parametrize("tag", ["PaymentsForRepurchaseOfEquity", "StockRepurchasedDuringPeriodValue"])
@pytest.mark.parametrize("end, twelve, at_the_end", [("2017-12-31", False, False), ("2018-01-01", True, False), ("2018-12-31", True, True), ("2019-01-01", False, False)])
def test_a_line_of_twelve_months_keeps_the_readers_window(tag, end, twelve, at_the_end):
    tags = cash_flow(**{tag: [row(end, 7, "2019-02-20", start="2017-10-01")]})

    assert may_be_zero(company(tags, R.THE_LABS)) == (SIXTEEN - {"buybacks"} if twelve else SIXTEEN)
    assert may_be_zero(company(tags)) == (SIXTEEN - {"buybacks"} if at_the_end else SIXTEEN)


# --- rule 15: a balance, or a year as filed ------------------------------------------------------------------

@BOTH
@pytest.mark.parametrize("first, again, goes", [(1000, 900, False), (1000, 899, True), (900, 1000, False), (899, 1000, True),
                                                (1000, 1111, False), (1000, 1112, True), (1000, 1000, False), (0, 0, False), (0, 1, True)])
def test_a_balance_a_year_before_is_blank_where_it_was_filed_again_over_a_tenth_of_the_larger_away(choices, first, again, goes):
    one = company(balances((again, "2019-05-01"), first=first), choices)

    got = one.handed(D("2019-05-31"))["assets"]

    assert got.year_before == (None if goes else first)
    assert (got.value, got.period_end) == (2000, D("2019-03-31"))                                 # the figure itself is not touched
    assert one.why_blank_before("assets", D("2019-05-31")) == ("filed again" if goes else None)


@BOTH
def test_a_version_filed_the_day_after_does_not_blank_and_once_blank_it_stays_blank(choices):
    one = company(balances((500, "2019-06-10"), (1000, "2019-07-10")), choices)

    assert before(one, "assets", "2019-06-09") == 1000
    assert before(one, "assets", "2019-06-10") is None
    assert before(one, "assets", "2019-07-31") is None                                            # put back a month later: still blank
    assert before(one, "assets", "2019-06-09") == 1000                                            # and the earlier day is as it was


def test_the_figure_itself_is_handed_though_its_own_period_was_filed_again():
    tags = balances()
    tags["Assets"].append(row("2019-03-31", 1, "2019-05-20"))

    got = company(tags).handed(D("2019-05-31"))["assets"]

    assert (got.value, got.year_before) == (2000, 1000)


@BOTH
def test_a_year_as_filed_is_held_to_its_own_later_versions_of_the_exact_same_period(choices):
    def made(**again):
        return company({"NetIncomeLoss": [a_year(1000), a_year(1500, "2019-12-31", "2020-02-20", "2019-01-01"),
                                          a_year(700, **{"filed": "2020-02-20", **again})]}, choices)

    assert before(made(), "net_income", "2020-03-31") is None
    assert before(made(start="2018-01-02"), "net_income", "2020-03-31") == 1000                   # a day off: not the same period
    assert before(made(filed="2020-04-01"), "net_income", "2020-03-31") == 1000


def test_a_version_from_a_form_that_is_not_read_is_no_version():
    tags = balances()
    tags["Assets"].append(row("2018-03-31", 1, "2019-05-01", form="8-K"))

    assert before(company(tags), "assets", "2019-05-31") is None
    assert before(company(tags, R.Choices(forms="periodic")), "assets", "2019-05-31") == 1000


# --- rule 15: twelve months put together from three pieces ---------------------------------------------------

@BOTH
@pytest.mark.parametrize("again, goes", [
    ([], False),
    ([(PART, 200, "2019-09-01")], False),                                       # the piece is a fifth away, the sum is 1,100
    ([(PART, 100, "2019-09-01")], True),                                        # 1,200
    ([(YEAR, 1200, "2020-02-20")], True),                                       # 1,250
    ([(QUARTER, 420, "2020-05-20")], True),                                     # 1,170: 120 is over a tenth of it
    ([(QUARTER, 416, "2020-05-20")], False),                                    # 1,166: 116 is not
    ([(YEAR, 1100, "2020-02-20")], False),                                      # 1,150
    ([(YEAR, 1100, "2020-02-20"), (QUARTER, 340, "2020-05-20")], True),         # 1,190: the newest version of every piece
    ([(YEAR, 1200, "2020-02-20"), (PART, 450, "2020-02-20")], False),           # both moved by 200: the sum is the same
    ([(YEAR, 1200, "2020-02-20"), (PART, 450, "2020-02-21")], True),            # for a day it was 1,250, and blank for good
    ([(YEAR, 1000, "2020-02-20"), (YEAR, 1200, "2020-02-20")], True),           # two versions on one day: each is tried
    ([(YEAR, 1200, "2020-02-20"), (YEAR, 1000, "2020-02-20")], True),
    ([(YEAR, 1200, "2020-06-01")], False),                                      # filed the day after
])
def test_twelve_months_are_made_again_from_the_newest_version_of_every_piece(choices, again, goes):
    one = company(flows(*again), choices)

    got = one.handed(D("2020-05-31"))["net_income"]

    assert (got.value, got.period_end) == (5000, D("2020-03-31"))                                 # the figure itself is not touched
    assert got.year_before == (None if goes else 1050)
    assert one.why_blank_before("net_income", D("2020-05-31")) == ("filed again" if goes else None)


@BOTH
@pytest.mark.parametrize("again, left", [(270, None), (285, 110)])
def test_a_piece_filed_again_on_the_very_day_the_figure_was_known_counts(choices, again, left):
    # 100 + 300 - 290 = 110. The part given again at 270 is within a tenth, so rule 10 hands the figure; the sum is then 130
    one = company(flows((PART, again, "2019-05-01"), year=100, part=290), choices)

    assert one.handed(D("2019-05-31"))["net_income"].value == 110
    assert before(one, "net_income", "2020-05-31") == left


@BOTH
def test_a_version_of_a_piece_that_was_replaced_before_the_figure_was_known_does_not_count(choices):
    put_back = company(flows((YEAR, 1300, "2019-03-01"), (YEAR, 1000, "2019-04-01")), choices)
    left_so = company(flows((YEAR, 1300, "2019-03-01")), choices)

    assert before(put_back, "net_income", "2020-05-31") == 1050
    assert before(left_so, "net_income", "2020-05-31") is None


# --- rule 15: a figure made from two others ------------------------------------------------------------------

@BOTH
@pytest.mark.parametrize("equity_again, day, goes", [(975, "2019-05-01", True), (979, "2019-05-01", False), (975, "2019-06-01", False)])
def test_a_figure_made_from_two_others_is_made_again_from_both(choices, equity_again, day, goes):
    tags = balances()
    tags[GROUP] = [row("2018-03-31", 980, "2018-05-01"), row("2019-03-31", 1500, "2019-05-01"), row("2018-03-31", equity_again, day)]
    one = company(tags, choices)

    got = one.handed(D("2019-05-31"))

    assert got["liabilities"].value == 500 and got["liabilities"].tag == f"Assets less {GROUP}"
    assert got["liabilities"].year_before == (None if goes else 20)                               # 20 at first; 25 or 21 again
    assert got["assets"].year_before == 1000
    assert one.why_blank_before("liabilities", D("2019-05-31")) == ("filed again" if goes else None)


@BOTH
@pytest.mark.parametrize("again, goes", [([], False), ([(YEAR, 680, "2020-02-20")], True), ([(YEAR, 610, "2020-02-20")], False)])
def test_a_figure_made_from_two_twelve_months_is_made_again_from_all_six_pieces(choices, again, goes):
    tags = flows(tag="Revenues") | flows(*again, year=600, quarter=200, part=150, tag="CostOfRevenue")   # 1,050 less 650
    one = company(tags, choices)

    got = one.handed(D("2020-05-31"))["gross_profit"]

    assert got.tag == "Revenues less CostOfRevenue" and got.year_before == (None if goes else 400)


# --- rule 15: what it does not cover, and how it is measured -------------------------------------------------

def test_share_counts_are_not_covered():
    engine = {"CommonStockSharesOutstanding": [row("2018-03-31", 100, "2018-05-01"), row("2019-03-31", 210, "2019-05-01"), row("2018-03-31", 200, "2019-05-01")]}
    cover = {"EntityCommonStockSharesOutstanding": engine["CommonStockSharesOutstanding"]}

    assert before(company(engine, unit="shares"), "shares_engine_tag", "2019-05-31") == 100
    assert before(company(cover, unit="shares", taxonomy="dei"), "shares_cover_page", "2019-05-31") == 100
    assert before(company({"Assets": engine["CommonStockSharesOutstanding"]}), "assets", "2019-05-31") is None       # the same in a balance


@pytest.mark.parametrize("tenth_of", ["first", "larger"])
def test_the_tenth_is_of_the_larger_whatever_the_switch_of_rule_ten_says(tenth_of):
    choices = R.Choices(tenth_of=tenth_of)

    assert before(company(balances((1111, "2019-05-01")), choices), "assets", "2019-05-31") == 1000
    assert before(company(balances((1112, "2019-05-01")), choices), "assets", "2019-05-31") is None


def test_the_cause_is_given_only_where_the_rule_is_what_blanks():
    one = company(balances((1, "2019-05-01")))

    assert one.why_blank_before("assets", D("2019-05-31")) == "filed again"
    assert one.why_blank_before("assets", D("2018-05-31")) is None                                # nothing a year before to blank
    assert one.why_blank_before("equity", D("2019-05-31")) is None
    assert one.why_blank_before("assets", D("2019-05-31")) == "filed again"                       # asked again after another day
    with pytest.raises(KeyError):
        one.why_blank_before("no such item", D("2019-05-31"))


# --- the two causes the review read --------------------------------------------------------------------------

def test_no_year_before_is_given_beside_a_blank_figure():
    tags = {"Assets": [row("2018-03-31", 450, "2018-05-01"), row("2019-03-31", -5, "2019-05-01")],
            "Goodwill": [row("2018-03-31", 40, "2018-05-01"), row("2019-03-31", 50, "2019-05-01")]}
    new, as_before = company(tags), company(tags, read_causes=False)

    assert before(new, "assets", "2019-05-31") is None and before(new, "goodwill", "2019-05-31") == 40
    assert new.why_blank_before("assets", D("2019-05-31")) is None                                # not rule 15's doing
    assert before(as_before, "assets", "2019-05-31") == 450


@BOTH
def test_a_fact_with_no_start_day_marks_a_flow_item_too(choices):
    tags = cash_flow(PaymentsForRepurchaseOfCommonStock=[row("2018-12-31", 12, "2019-02-20")], Goodwill=[a_year(3)])

    assert may_be_zero(company(tags, choices)) == SIXTEEN - {"buybacks"}                          # a balance's mark is as it was
    assert may_be_zero(company(tags, choices, read_causes=False)) == SIXTEEN
    tags["PaymentsForRepurchaseOfCommonStock"][0]["val"] = 0
    assert may_be_zero(company(tags, choices)) == SIXTEEN


# --- the reader it stands on ---------------------------------------------------------------------------------

def many(seed):
    """Six years of made-up quarters under a few tags, some periods given again with other values or with their days off."""
    rng, tags = random.Random(seed), {}
    for tag in ("NetIncomeLoss", "Revenues", "CostOfRevenue", "PaymentsForRepurchaseOfCommonStock", "Assets", GROUP, "InterestExpense"):
        rows = []
        for year in range(2013, 2019):
            for month, last in ((3, 31), (6, 30), (9, 30), (12, 31)):
                end = date(year, month, last)
                for late in (0, 365, 730):
                    if late and rng.random() < 0.4:
                        continue
                    off = timedelta(days=rng.choice((0, 0, 0, 0, 1, -2, 4)))
                    start = None if R.TAGS_READ[tag][0] is False else (date(year, 1, 1) + off).isoformat()
                    value = round(1000 * month / 12 * rng.uniform(0.9, 1.1) * (rng.choice((1, 1, 1, 2)) if late else 1), 1)
                    rows.append(row((end + off).isoformat(), value, (end + timedelta(days=late + rng.randint(30, 60))).isoformat(), start=start,
                                    form="10-K" if month == 12 else "10-Q"))
        tags[tag] = rows
    return tags


@BOTH
def test_but_for_the_new_rules_it_hands_what_the_reader_it_stands_on_hands(choices):
    blanked = kept = 0
    for seed in range(6):
        tags = many(seed)
        old, new = R.Company([(facts(tags), None)], {}, choices), company(tags, choices, read_causes=False)
        for months in range(0, 72, 2):
            day = date(2014 + months // 12, months % 12 + 1, 28)
            was, now = old.handed(day), new.handed(day)
            for name, got in now.items():
                gone = new.why_blank_before(name, day) == "filed again"
                assert got == replace(was[name], may_be_zero=got.may_be_zero, year_before=None if gone else was[name].year_before)
                assert not got.may_be_zero or was[name].may_be_zero
                blanked, kept = blanked + gone, kept + (got.year_before is not None)
    assert blanked > 50 and kept > 50


@BOTH
def test_rows_that_were_read_already_give_the_same(choices):
    tags = many(1)
    one = S.RuledCompany(None, None, choices, S.read_all_rows([(facts(tags), None)]))

    assert one.handed(D("2018-10-31")) == company(tags, choices).handed(D("2018-10-31"))
    assert one.why_blank_before("cost_of_revenue", D("2018-10-31")) == "filed again"


def test_rows_read_without_the_other_tags_are_an_error():
    sources = [(facts(cash_flow(GoodwillGross=[row("2018-12-31", 7, "2019-02-20")], Goodwill=[row("2016-12-31", 7, "2017-02-20")])), None)]
    without, whole = R.read_rows(sources), S.read_all_rows(sources)

    assert {tag: rows for tag, rows in whole.items() if tag in R.TAGS_READ} == without and "GoodwillGross" in whole
    assert may_be_zero(S.RuledCompany(None, None, rows=whole)) == SIXTEEN - {"goodwill"}
    with pytest.raises(ValueError, match="read_all_rows"):
        S.RuledCompany(None, None, rows=without)
    with pytest.raises(ValueError, match="read_all_rows"):
        S.RuledCompany(None, None, rows={tag: rows for tag, rows in whole.items() if tag != "InventoryGross"})


@BOTH
def test_pieces_that_do_not_add_up_to_the_figure_are_an_error(choices):
    one = company(flows(), choices)
    series = one.series["NetIncomeLoss"]
    wrong = {id(old): replace(old, value=old.value + 1) for old in series.rows if old.kind == R.TWELVE_MONTHS}
    series.by_end = {end: [wrong.get(id(old), old) for old in rows] for end, rows in series.by_end.items()}

    with pytest.raises(ValueError, match="pieces"):
        one.handed(D("2020-05-31"))
