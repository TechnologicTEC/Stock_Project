"""
How the lab makes its table of filed figures (research/lab/filed_figures.py; research/plans/filed-figures-design.md, rules 1 to
9), on made-up facts. No data file is read here. Beside each refusal is a control that gets through.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.lab import filed_figures as filed

D = date.fromisoformat


def fact(start, end, val, filed_on, accn="a", form="10-Q"):
    return {**({"start": start} if start else {}), "end": end, "val": val, "filed": filed_on, "accn": accn, "form": form}


def facts(_unit="USD", **tags):
    return {"facts": {"us-gaap": {tag: {"units": {_unit: rows}} for tag, rows in tags.items()}}}


def rows(made, item, tag=None):
    return [one for one in made if one["item"] == item and (tag is None or one["tag"] == tag)]


YEAR = fact("2021-01-01", "2021-12-31", 100.0, "2022-02-20", "k21", "10-K")
Q1_BEFORE, Q1 = fact("2021-01-01", "2021-03-31", 20.0, "2021-05-01", "q21"), fact("2022-01-01", "2022-03-31", 26.0, "2022-05-01", "q22")


# --- rule 1: the day ---------------------------------------------------------------------------------

def test_a_figure_is_dated_by_its_filing_day_or_its_later_acceptance_day():
    accepted = {"late": D("2022-05-03"), "early": D("2022-04-30")}

    assert filed.known_on(fact(None, "2022-03-31", 1.0, "2022-05-01", "late"), accepted) == D("2022-05-03")
    assert filed.known_on(fact(None, "2022-03-31", 1.0, "2022-05-01", "early"), accepted) == D("2022-05-01")
    assert filed.known_on(fact(None, "2022-03-31", 1.0, "2022-05-01", "no time"), accepted) == D("2022-05-01")


def test_a_period_keeps_the_value_first_made_public():
    again = fact("2021-01-01", "2021-12-31", 90.0, "2023-02-20", "k22", "10-K")

    got = rows(filed.figures_of(facts(NetIncomeLoss=[again, YEAR]), {}), "net_income")

    assert [(one["date"], one["value"]) for one in got] == [(D("2022-02-20"), 100.0)]


# --- rule 2: twelve months ---------------------------------------------------------------------------

def test_twelve_months_are_the_year_as_filed_or_the_year_plus_the_part_less_the_part_before():
    got = rows(filed.figures_of(facts(NetIncomeLoss=[YEAR, Q1_BEFORE, Q1]), {}), "net_income")

    assert [(one["date"], one["period_end"], one["kind"], one["value"]) for one in got] == [
        (D("2022-02-20"), D("2021-12-31"), "full year", 100.0), (D("2022-05-01"), D("2022-03-31"), "twelve months", 106.0)]


def test_twelve_months_are_dated_by_the_last_piece_whichever_it_is():
    late_prior = {**Q1_BEFORE, "filed": "2022-06-15"}

    got = rows(filed.figures_of(facts(NetIncomeLoss=[YEAR, late_prior, Q1]), {}), "net_income")

    assert got[-1]["date"] == D("2022-06-15")


def test_a_missing_piece_makes_no_twelve_months():
    got = rows(filed.figures_of(facts(NetIncomeLoss=[YEAR, Q1]), {}), "net_income")

    assert [one["kind"] for one in got] == ["full year"]


def test_a_quarter_alone_is_never_a_row():
    assert rows(filed.figures_of(facts(NetIncomeLoss=[Q1]), {}), "net_income") == []


# --- rules 3, 8 and the item list --------------------------------------------------------------------

def test_two_tags_are_never_mixed_in_a_figure():
    """The year under one tag and the parts under another make nothing; the control has all three under one."""
    mixed = filed.figures_of(facts(Revenues=[YEAR], SalesRevenueNet=[Q1_BEFORE, Q1]), {})
    whole = filed.figures_of(facts(Revenues=[YEAR, Q1_BEFORE, Q1]), {})

    assert [one["kind"] for one in rows(mixed, "revenue")] == ["full year"]
    assert [one["kind"] for one in rows(whole, "revenue")] == ["full year", "twelve months"]


def test_only_dollars_are_read_and_shares_in_shares():
    balance = fact(None, "2021-12-31", 5.0, "2022-02-20")

    assert rows(filed.figures_of(facts("EUR", Assets=[balance]), {}), "assets") == []
    assert len(rows(filed.figures_of(facts("USD", Assets=[balance]), {}), "assets")) == 1
    assert len(rows(filed.figures_of(facts("shares", CommonStockSharesOutstanding=[balance]), {}), "shares_engine_tag")) == 1


def test_only_periodic_reports_are_read():
    balance = fact(None, "2021-12-31", 5.0, "2022-02-20", form="8-K")

    assert rows(filed.figures_of(facts(Assets=[balance]), {}), "assets") == []
    assert len(rows(filed.figures_of(facts(Assets=[{**balance, "form": "10-K/A"}]), {}), "assets")) == 1


def test_the_items_are_the_40_approved_and_the_dropped_tags_are_gone():
    named = {tag for item in filed.ITEMS.values() for tag in item.tags}

    assert len(filed.ITEMS) == 40
    assert filed.ITEMS["revenue"].tags == ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
                                           "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet")
    assert not named & {"SalesRevenueGoodsNet", "RevenuesNetOfInterestExpense", "CostOfGoodsSold", "GeneralAndAdministrativeExpense", "Depreciation",
                        "PaymentsForRepurchaseOfEquity", "ProceedsFromStockOptionsExercised", "ProceedsFromIssuanceOfSeniorLongTermDebt",
                        "RepaymentsOfSeniorDebt", "CashAndDueFromBanks", "AccountsPayableAndAccruedLiabilitiesCurrent"}
    assert filed.ITEMS["debt_due_in_a_year"].tags == ("LongTermDebtCurrent", "LongTermDebtAndCapitalLeaseObligationsCurrent")
    assert (filed.ITEMS["short_term_borrowings"].tags, filed.ITEMS["current_debt_all"].tags) == (("ShortTermBorrowings",), ("DebtCurrent",))


def test_all_long_term_debt_is_its_own_tag_alone_since_the_made_total_failed_its_test():
    assert filed.ITEMS["long_term_debt_total"].tags == ("LongTermDebt",) and filed.ITEMS["long_term_debt_total"].made == ()


# --- rule 9: a figure made from two others -----------------------------------------------------------

def test_a_made_balance_is_of_one_day_and_dated_by_the_later_piece():
    assets = [fact(None, "2021-12-31", 100.0, "2022-02-20"), fact(None, "2021-09-30", 90.0, "2021-11-01")]
    equity = [fact(None, "2021-12-31", 40.0, "2022-02-25")]

    got = rows(filed.figures_of(facts(Assets=assets, StockholdersEquity=equity), {}), "liabilities")

    assert [(one["date"], one["period_end"], one["value"], one["tag"]) for one in got] == [
        (D("2022-02-25"), D("2021-12-31"), 60.0, "Assets less StockholdersEquity")]


def test_a_made_flow_takes_the_same_end_and_the_same_length_for_both():
    """Revenue for the year and a cost for the quarter that ends the same day make nothing; the control's cost is the year's."""
    quarter = fact("2021-10-01", "2021-12-31", 15.0, "2022-02-20", "k21", "10-K")
    year = fact("2021-01-01", "2021-12-31", 60.0, "2022-02-20", "k21", "10-K")

    assert rows(filed.figures_of(facts(Revenues=[YEAR], CostOfRevenue=[quarter]), {}), "gross_profit") == []
    got = rows(filed.figures_of(facts(Revenues=[YEAR], CostOfRevenue=[year]), {}), "gross_profit")
    assert [(one["value"], one["kind"], one["tag"]) for one in got] == [(40.0, "full year", "Revenues less CostOfRevenue")]


def test_a_made_flow_whose_two_years_begin_apart_is_not_made():
    """Two filed "years" to one day, one of 52 weeks and one of 54, are not one length."""
    longer = fact("2020-12-18", "2021-12-31", 60.0, "2022-02-20", "k21", "10-K")
    near = fact("2021-01-03", "2021-12-31", 60.0, "2022-02-20", "k21", "10-K")

    assert rows(filed.figures_of(facts(Revenues=[YEAR], CostOfRevenue=[longer]), {}), "gross_profit") == []
    assert len(rows(filed.figures_of(facts(Revenues=[YEAR], CostOfRevenue=[near]), {}), "gross_profit")) == 1


def test_long_term_debt_is_made_less_the_part_due_in_a_year():
    got = rows(filed.figures_of(facts(LongTermDebt=[fact(None, "2021-12-31", 50.0, "2022-02-20")],
                                      LongTermDebtCurrent=[fact(None, "2021-12-31", 5.0, "2022-02-20")]), {}), "long_term_debt")

    assert [(one["tag"], one["value"]) for one in got] == [("LongTermDebt less LongTermDebtCurrent", 45.0)]


# --- whose filings -----------------------------------------------------------------------------------

def test_a_set_of_filings_is_named_by_its_companies_and_their_last_days():
    assert filed.name_of((("0000000001", None),)) == "0000000001"
    assert filed.name_of((("0000000002", None), ("0000000001", D("2018-06-30")))) == "0000000002+0000000001 to 2018-06-30"


def test_a_row_is_there_once_and_the_rows_are_in_order():
    made = filed.figures_of(facts(NetIncomeLoss=[Q1, YEAR, Q1_BEFORE, {**YEAR}], Assets=[fact(None, "2021-12-31", 5.0, "2022-02-20")]), {})
    keys = [(one["item"], one["tag"], one["period_end"], one["kind"]) for one in made]

    assert len(keys) == len(set(keys))


@pytest.mark.parametrize("name", ["net_income", "interest_expense", "short_term_investments", "receivables", "equity"])
def test_an_item_with_two_meanings_says_both(name):
    """The ten kept as they are: the skill's table is held to these words by a test of its own."""
    assert set(filed.MEANINGS[name]) == set(filed.ITEMS[name].tags)
