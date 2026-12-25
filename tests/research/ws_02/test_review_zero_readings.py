"""The checker's look at whether a line read as zero is nil in SEC's own facts (research/reviews/ws_02/zero_readings.py), on
made-up filings and made-up facts. No return is read and no file of SEC's is opened."""
from __future__ import annotations

from datetime import date

import pandas as pd

from research.reviews.ws_02 import compare, zero_readings
from research.reviews.ws_02 import own_version as own
from tests.research.ws_02 import made_up
from tests.research.ws_02.test_review_what_is_read import OneMonth

D = date.fromisoformat


def fact(end: str, value: float, filed: str, form: str = "10-K", **more) -> dict:
    return {"end": end, "val": value, "filed": filed, "form": form, **more}


def body(**tags) -> dict:
    return {"facts": {"us-gaap": {tag: {"units": {"USD": rows}} for tag, rows in tags.items()}}}


def test_a_balance_is_read_as_first_filed_by_the_day():
    facts = zero_readings.Facts([body(AvailableForSaleSecuritiesCurrent=[
        fact("2021-12-31", 70.0, "2022-08-01"), fact("2021-12-31", 60.0, "2022-02-20"), fact("2021-12-31", 5.0, "2022-02-20", form="8-K"),
        fact("2021-12-31", 9.0, "2022-02-20", start="2021-01-01")])])
    assert facts.on("AvailableForSaleSecuritiesCurrent", D("2021-12-31"), D("2022-05-31")) == 60.0
    assert facts.on("AvailableForSaleSecuritiesCurrent", D("2021-12-31"), D("2022-02-19")) is None      # not public yet
    assert facts.on("AvailableForSaleSecuritiesCurrent", D("2020-12-31"), D("2022-05-31")) is None
    assert facts.on("AvailableForSaleSecuritiesCurrent", None, D("2022-05-31")) is None


def test_the_other_figures_of_each_line():
    facts = zero_readings.Facts([body(
        AvailableForSaleSecuritiesCurrent=[fact("2021-12-31", 60.0, "2022-02-20")], MarketableSecuritiesCurrent=[fact("2021-12-31", 1.0, "2022-02-20")],
        CashCashEquivalentsAndShortTermInvestments=[fact("2021-12-31", 175.0, "2022-02-20")], SeniorLongTermNotes=[fact("2021-12-31", 400.0, "2022-02-20")],
        StockholdersEquity=[fact("2021-12-31", 800.0, "2022-02-20")],
        StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest=[fact("2021-12-31", 830.0, "2022-02-20")],
        TradingSecuritiesCurrent=[fact("2021-12-31", 0.0, "2022-02-20")], SomeOtherSecuritiesCurrent=[fact("2021-12-31", 3.0, "2022-02-20")])])
    day, as_of = D("2021-12-31"), D("2022-05-31")
    assert zero_readings.other_figure("short_term_investments", facts, day, as_of, 100.0) == {
        "AvailableForSaleSecuritiesCurrent": 60.0, "CashCashEquivalentsAndShortTermInvestments less cash": 75.0}
    assert zero_readings.other_figure("short_term_investments", facts, day, as_of, 175.0) == {"AvailableForSaleSecuritiesCurrent": 60.0}
    assert zero_readings.other_figure("long_term_debt", facts, day, as_of, None) == {"SeniorLongTermNotes": 400.0}
    assert zero_readings.other_figure("minority_interest", facts, day, as_of, None) == {"the whole group's equity less the parent's": 30.0}
    assert zero_readings.other_figure("short_term_borrowings", facts, day, as_of, None) == {}
    but = zero_readings.OTHER_INVESTMENTS + own.order_of("short_term_investments") + (zero_readings.SUM_WITH_CASH,)      # as the script leaves them out
    assert facts.plain(zero_readings.PLAIN["short_term_investments"], day, as_of, but) == ["SomeOtherSecuritiesCurrent"]


def test_the_name_of_a_set_of_filings_gives_its_company_numbers():
    assert zero_readings.ciks_of("0000354950") == ["0000354950"]
    assert zero_readings.ciks_of("0001707925+0000884905 to 2018-10-30") == ["0001707925", "0000884905"]


def test_a_line_read_as_zero_is_set_beside_the_facts():
    companies = {"NONE": made_up.company(without=("short_term_investments",)), "HELD": made_up.company(without=("short_term_investments",)),
                 "PLAIN": made_up.company(), "CLOSED": made_up.company(without=("short_term_investments",))}
    view = made_up.view(companies)
    label = made_up.MONTH.label
    tables = own.Tables(view.table("filed_figures"), view.table("filed_for"),
                        pd.DataFrame([(label, made_up.AS_OF, name) for name in companies], columns=["month", "as_of", "key"]),
                        pd.DataFrame([(label, name, "3571") for name in companies], columns=["month", "key", "sic"]))
    held = zero_readings.Facts([body(AvailableForSaleSecuritiesCurrent=[fact("2021-12-31", 60.0, "2022-02-20"), fact("2020-12-31", 20.0, "2021-02-20")])])
    opened = {"NONE": zero_readings.Facts([body()]), "HELD": held, "CLOSED": None}
    features, _ = compare.the_workstreams()
    got = zero_readings.read([made_up.MONTH], OneMonth(view), tables, features, facts_of=opened.get)
    noa = got["lines"]["WS02-NOA"]["short_term_investments"]
    assert noa["name_months_read_as_zero"] == 3 and noa["of_a_company_whose_facts_were_opened"] == 2
    assert noa["with_a_figure_other_than_zero_under_another_tag"] == 1 and noa["companies"] == 1
    assert noa["by_tag"] == {"AvailableForSaleSecuritiesCurrent": 1} and noa["first"][0]["key"] == "HELD"
    assert noa["the_largest_beside_assets"] == {"middle": 60.0 / 2000, "over_0.01": 1, "over_0.05": 0, "over_0.1": 0}
    accr = got["lines"]["WS02-ACCR"]["short_term_investments"]
    assert accr["with_a_figure_other_than_zero_under_another_tag"] == 1
    assert accr["the_years_change_beside_average_assets"] == {"name_months_with_a_change": 1, "middle": 40.0 / 1900, "over_0.01": 1, "over_0.05": 0, "over_0.1": 0}
    assert got["companies_whose_facts_could_not_be_opened"] == ["CLOSED"]
    assert got["lines"]["WS02-NOA"]["long_term_debt"]["name_months_read_as_zero"] == 0
