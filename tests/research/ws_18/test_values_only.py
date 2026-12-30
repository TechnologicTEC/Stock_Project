"""WS-18, the measures from values alone before registration (rulings F6 and F10, design.md, Section 8, item 3): the two entries' values by hand on made-up filings, how likeness and
coverage are counted, and what follows from them. No data file and no return is read here."""
from __future__ import annotations

import json
from datetime import date
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from research.lab import calendar, filed_figures
from research.lab.features import interface
from research.workstreams.ws_18 import values_only as vo

D = date.fromisoformat
AS_OF, LATER = D("2022-05-31"), D("2022-06-01")
MONTH = calendar.Month("2022-06", AS_OF, LATER)
RESEARCH, RESEARCH_2 = "ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"
CASH, INCOME, EQUITY, SALES = "NetCashProvidedByUsedInOperatingActivities", "NetIncomeLoss", "StockholdersEquity", "Revenues"


def year(value: float, end: str = "2021-12-31", filed: str = "2022-02-20") -> dict:
    return {"start": f"{int(end[:4])}-01-01", "end": end, "val": value, "filed": filed, "accn": f"{end}{filed}", "form": "10-K"}


def day(value: float, end: str = "2021-12-31") -> dict:
    return {"end": end, "val": value, "filed": "2022-02-20", "accn": end, "form": "10-K"}


def view(companies: dict, caps: dict, codes: dict | None = None):
    """The scoring day's view of {name: {tag: [filed facts]}} with market caps and SIC codes; a cap or a figure dated after the day is in the tables too."""
    rows = []
    for name, tags in companies.items():
        rows += [{**one, "filings": name} for one in filed_figures.table_rows({"facts": {"us-gaap": {tag: {"units": {"USD": found}} for tag, found in tags.items()}}}, {})]
    codes = {name: "3571" for name in companies} | (codes or {})
    of_caps = [{"date": AS_OF, "key": name, "market_cap": cap, "share_count_source": "x", "share_count_age_days": 1} for name, cap in caps.items() if cap]
    tables = {"filed_figures": pd.DataFrame(rows, columns=list(filed_figures.COLUMNS)), "filed_for": pd.DataFrame([{"date": AS_OF, "key": name, "filings": name} for name in companies]),
              "market_caps": pd.DataFrame(of_caps + [{**one, "date": LATER, "market_cap": 1.0} for one in of_caps]),
              "sic_codes": pd.DataFrame([{"date": AS_OF, "key": name, "sic": code} for name, code in codes.items() if code], columns=["date", "key", "sic"])}

    def refuse(key, on, entry):
        raise AssertionError("neither entry reads a name's prices")

    return interface.Panel(SimpleNamespace(name=refuse), [MONTH], {MONTH.label: list(companies)}, universe="sp500", tables=tables).at(AS_OF)


# --- the two entries --------------------------------------------------------------------------------------

def test_research_spending_over_market_value():
    late = [year(20.0), year(90.0, "2022-04-30", "2022-06-01")]
    got = vo.entries(view({"AAA": {RESEARCH: late}, "ZERO": {RESEARCH: [year(0.0)]}, "NONE": {CASH: [year(5.0)]}, "BELOW": {RESEARCH: [year(-3.0)]}, "NOCAP": {RESEARCH: [year(20.0)]},
                           "TRUST": {RESEARCH: [year(20.0)]}, "BANK": {RESEARCH: [year(20.0)]}, "NOCODE": {RESEARCH: [year(20.0)]}, "SECOND": {RESEARCH_2: [year(10.0)]}},
                          {name: 200.0 for name in ("AAA", "ZERO", "NONE", "BELOW", "TRUST", "BANK", "NOCODE", "SECOND")}, {"TRUST": "6798", "BANK": "6021", "NOCODE": None}))
    assert got["WS18-RDM"].dropna().to_dict() == {"AAA": 0.1, "ZERO": 0.0, "BANK": 0.1, "NOCODE": 0.1, "SECOND": 0.05}
    assert got["RDM_tag"].dropna().to_dict() == {"AAA": RESEARCH, "ZERO": RESEARCH, "BANK": RESEARCH, "NOCODE": RESEARCH, "SECOND": RESEARCH_2}


def test_operating_cash_flow_to_price():
    flow = {CASH: [year(20.0)]}
    got = vo.entries(view({"AAA": flow, "BELOW": {CASH: [year(-20.0)]}, "NONE": {RESEARCH: [year(1.0)]}, "NOCAP": flow, "BANK": flow, "PROPERTY": flow, "TRUST": flow, "LAST": flow, "NEXT": flow, "NOCODE": flow},
                          {name: 200.0 for name in ("AAA", "BELOW", "NONE", "BANK", "PROPERTY", "TRUST", "LAST", "NEXT", "NOCODE")},
                          {"BANK": "6021", "PROPERTY": "6512", "TRUST": "6798", "LAST": "6999", "NEXT": "7000", "NOCODE": None}))
    assert got["WS18-OCFP"].dropna().to_dict() == {"AAA": 0.1, "BELOW": -0.1, "NEXT": 0.1, "NOCODE": 0.1}


def test_the_parts_of_the_sites_valuation_factor_the_cheaper_the_higher():
    got = vo.entries(view({"AAA": {INCOME: [year(10.0)], EQUITY: [day(50.0)], SALES: [year(100.0)]}, "LOSS": {INCOME: [year(-10.0)], EQUITY: [day(-50.0)], SALES: [year(100.0)]}},
                          {"AAA": 200.0, "LOSS": 200.0}))
    assert got.loc["AAA", ["EARNINGS_TO_PRICE", "BOOK_TO_PRICE", "SALES_TO_PRICE"]].tolist() == [0.05, 0.25, 0.5]
    assert got.loc["LOSS", ["EARNINGS_TO_PRICE", "BOOK_TO_PRICE"]].isna().all() and got.at["LOSS", "SALES_TO_PRICE"] == 0.5


# --- likeness and coverage --------------------------------------------------------------------------------

def frame(months=("2016-01", "2016-02", "2016-03"), names: int = 30) -> pd.DataFrame:
    return pd.DataFrame([{"month": month, "key": f"N{n:02d}", "sector": "Banks" if n < 10 else "Energy", "X": float(n), "Y": float(-n), "Z": float(n) if n < 19 else np.nan}
                         for month in months for n in range(names)])


def test_likeness_is_the_middle_month_of_the_rank_correlation_and_is_not_rounded():
    rows = frame()
    rows.loc[rows["month"] == "2016-02", "Y"] = rows.loc[rows["month"] == "2016-02", "X"].to_numpy()[::-1].copy() ** 2 * -1 + 5
    rows["W"] = rows["X"].where(rows["key"] != "N00", 100.0)
    got = vo.alike(rows, ["X"], ["Y", "Z", "W"])
    assert got["X"]["Y"] == -1.0 and got["X"]["Z"] is None                              # Z: 19 names with both, under 20
    by_hand = pd.Series([*range(30)]).corr(pd.Series([30, *range(1, 30)]), method="spearman")
    assert got["X"]["W"] == pytest.approx(by_hand, abs=1e-15) and got["X"]["W"] != round(got["X"]["W"], 3)


def test_coverage_by_year_and_sector_and_the_months_with_twenty_names():
    rows = frame(("2016-01", "2017-01"))
    rows.loc[(rows["month"] == "2017-01") & (rows["key"] >= "N15"), "X"] = np.nan
    got = vo.covered(rows, "X", 2)
    assert got["of_all_members"] == 75.0 and got["by_year"] == {"2016": 100.0, "2017": 50.0} and got["by_sector"] == {"Banks": 100.0, "Energy": 62.5}
    assert (got["months_with_20_names"], got["enough"], got["names_in_the_middle_month"], got["first_month"]) == (1, True, 22, "2016-01")
    assert vo.covered(rows, "Z", 2)["enough"] is False


# --- what follows -----------------------------------------------------------------------------------------

def measured(rdm: float = 0.1, ocfp: float = 0.1, *, in_index: str = "sp400", enough: tuple = (True, True)) -> dict:
    """Both indexes' measures: every row already seen at 0.1, one of them in one index as given."""
    out = {}
    for index in vo.INDEXES:
        near = {entry: {row: 0.1 for row in vo.SEEN} for entry in vo.ENTRIES}
        if index == in_index:
            near["WS18-RDM"]["valuation"], near["WS18-OCFP"]["WS02-CFOA"] = rdm, ocfp
        out[index] = {"alike": near, "coverage": {entry: {"enough": ok} for entry, ok in zip(vo.ENTRIES, enough)}}
    return out


def test_under_both_lines_the_work_goes_on():
    assert vo.follows(measured()) == {"go on to registration": ["WS18-RDM", "WS18-OCFP"], "to the owner": [], "dropped": {}, "not measured": []}


@pytest.mark.parametrize("size, stops", [(0.50, True), (-0.50, True), (0.4999, False), (0.79, True)])
@pytest.mark.parametrize("index", ["sp500", "sp400"])
def test_research_spending_at_its_line_goes_to_the_owner(size, stops, index):
    got = vo.follows(measured(rdm=size, in_index=index))
    assert got["to the owner"] == ([f"WS18-RDM and valuation, {index}: {size}"] if stops else [])
    assert got["go on to registration"] == ([] if stops else ["WS18-RDM", "WS18-OCFP"])


@pytest.mark.parametrize("size, gone", [(0.80, True), (-0.80, True), (0.7999, False), (0.50, False)])
def test_cash_flow_to_price_at_its_own_line_is_dropped_and_then_one_entry_is_left(size, gone):
    got = vo.follows(measured(ocfp=size))
    assert ("WS18-OCFP" in got["dropped"]) is gone
    assert got["go on to registration"] == ([] if gone else ["WS18-RDM", "WS18-OCFP"])                                          # one left: ruling F17 stops it
    assert got["to the owner"] == (["one entry is left (ruling F17)"] if gone else [])


def test_too_few_values_in_either_index_drops_an_entry_and_a_row_that_cannot_be_measured_is_no_pass():
    few = measured()
    few["sp400"]["coverage"]["WS18-RDM"]["enough"] = False
    assert "WS18-RDM" in vo.follows(few)["dropped"] and vo.follows(few)["go on to registration"] == []
    none = measured()
    none["sp500"]["alike"]["WS18-OCFP"]["momentum"] = None
    got = vo.follows(none)
    assert got["not measured"] == ["WS18-OCFP and momentum, sp500"] and got["go on to registration"] == []


def test_every_row_already_seen_is_on_the_list_once():
    from research.lab.features.ws_02 import combined

    assert len(vo.SEEN) == len(set(vo.SEEN)) == 4 + 3 + 8 + 13
    assert set(vo.SEEN) >= {"valuation", "growth", "profitability", "momentum", "WS02-ALL", *(one.label.id for one in combined.FEATURE.members)}
    assert [one.label.id for one in vo.price_features()] == [name for name in vo.SEEN if name.startswith("WS06-")]


def test_the_trimmed_table_keeps_what_a_month_can_use_and_nothing_public_later():
    table = pd.DataFrame({"item": ["assets", "assets", "assets", "goodwill", "research_and_development"], "date": [D("2022-02-20"), LATER, D("2016-02-20"), D("2022-02-20"), D("2022-02-20")],
                          "period_end": [D("2021-12-31"), D("2021-12-31"), D("2015-12-31"), D("2021-12-31"), D("2021-12-31")]})
    assert vo.trimmed(table, AS_OF, AS_OF).index.tolist() == [0, 4]


def test_what_is_measured_can_be_written_down():
    assert json.loads(json.dumps(vo.covered(frame(), "X", 3)))["enough"] is True and json.loads(json.dumps(vo.alike(frame(), ["X"], ["Y"])))["X"]["Y"] == -1.0
