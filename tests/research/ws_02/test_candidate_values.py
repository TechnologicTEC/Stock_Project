"""WS-02, before anything is registered: each idea's value worked out by hand on made-up filings, what a blank, a bank and another day do to it, and
the limits. No data file and no return is read here."""
from __future__ import annotations

import json
from datetime import date
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from research.lab import calendar, filed_figures
from research.lab.features import interface
from research.workstreams.ws_02 import candidate_values as cv

D = date.fromisoformat
AS_OF = D("2022-05-31")
# One company's two years, in SEC's tags: (2021, 2020).
FLOWS = {"Revenues": (1000.0, 900.0), "CostOfRevenue": (600.0, 560.0), "GrossProfit": (400.0, 340.0), "SellingGeneralAndAdministrativeExpense": (150.0, 140.0),
         "InterestExpense": (10.0, 12.0), "NetIncomeLoss": (100.0, 80.0), "OperatingIncomeLoss": (170.0, 150.0),
         "NetCashProvidedByUsedInOperatingActivities": (130.0, 90.0), "PaymentsToAcquirePropertyPlantAndEquipment": (50.0, 40.0),
         "DepreciationDepletionAndAmortization": (30.0, 28.0)}
BALANCES = {"Assets": (2000.0, 1800.0), "StockholdersEquity": (800.0, 750.0), "MinorityInterest": (20.0, 20.0), "CashAndCashEquivalentsAtCarryingValue": (100.0, 90.0),
            "ShortTermInvestments": (40.0, 30.0), "InventoryNet": (150.0, 120.0), "AccountsReceivableNetCurrent": (200.0, 170.0), "AccountsPayableCurrent": (90.0, 80.0),
            "AssetsCurrent": (600.0, 500.0), "LiabilitiesCurrent": (300.0, 260.0), "LongTermDebtNoncurrent": (500.0, 520.0), "LongTermDebtCurrent": (25.0, 20.0),
            "ShortTermBorrowings": (15.0, 10.0)}
SHARES = {"CommonStockSharesOutstanding": (100.0, 101.0)}


def _facts(**changed) -> dict:
    """{tag: its rows}; a tag changed to None is not filed at all."""
    out = {}
    for table, starts in ((FLOWS, True), (BALANCES, False), (SHARES, False)):
        for tag, pair in table.items():
            pair = changed.get(tag, pair)
            if pair is not None:
                out[tag] = [{**({"start": f"{y}-01-01"} if starts else {}), "end": f"{y}-12-31", "val": v, "filed": f"{y + 1}-02-20", "accn": f"a{y}", "form": "10-K"}
                            for y, v in zip((2021, 2020), pair) if v is not None]
    return out


def _view(companies: dict, codes: dict | None = None):
    rows = []
    for name, tags in companies.items():
        facts = {"facts": {"us-gaap": {tag: {"units": {"shares" if "Shares" in tag else "USD": found}} for tag, found in tags.items()}}}
        rows += [{**row, "filings": name} for row in filed_figures.table_rows(facts, {})]
    month = calendar.Month("2022-06", AS_OF, D("2022-06-01"))
    codes = {name: "3571" for name in companies} | (codes or {})
    tables = {"filed_figures": pd.DataFrame(rows)[list(filed_figures.COLUMNS)],
              "filed_for": pd.DataFrame([{"date": AS_OF, "key": name, "filings": name} for name in companies]),
              "sic_codes": pd.DataFrame([{"date": AS_OF, "key": name, "sic": code} for name, code in codes.items() if code], columns=["date", "key", "sic"])}
    source = SimpleNamespace(name=lambda key, day, entry: SimpleNamespace(splits=()))
    return interface.Panel(source, [month], {"2022-06": list(companies)}, universe="sp500", tables=tables).at(AS_OF)


def _values(codes=None, **changed) -> pd.Series:
    return cv.one_month(_view({"A": _facts(**changed)}, codes), {}).set_index("key").loc["A"]


BY_HAND = {
    "INVCH": -30 / 1900, "NOA": -(500 + 20 + 800 - 100 - 40) / 1800, "PACC": -(100 - 130) / 100, "GPA": 400 / 2000,
    "ACCR": -((600 - 500) - (140 - 120) - (300 - 260) + (40 - 30) - 30) / 1900, "OPA": 250 / 2000, "OPBE": 240 / 800,
    "CBPART": (250 - 30 - 30 + 10) / 2000, "CFOA": 130 / 2000, "DGPA": 400 / 2000 - 340 / 1800, "DATO": 1000 / 2000 - 900 / 1800, "CFACC": 30 / 1900,
    "INVGAP": 1000 / 900 - 150 / 120, "OVHGAP": 1000 / 900 - 150 / 140, "RECGAP": 1000 / 900 - 200 / 170, "FCFA": 80 / 2000, "ROIC": 170 / 1860,
    "ROA": 100 / 2000, "GROSSM": 0.4, "NETM": 0.1, "ROE": 100 / 800, "LOWDE": -500 / 800}


@pytest.mark.parametrize("name", BY_HAND)
def test_each_idea_by_hand(name):
    assert _values()[name] == pytest.approx(BY_HAND[name])


def test_every_idea_has_a_value_worked_out_by_hand():
    assert set(BY_HAND) | {"FSCORE"} == {*cv.ORDER, *cv.SEEN}


def test_piotroskis_points():
    # income, cash, return on assets up (0.05 on 0.0444), cash above income, debt down, current ratio up (2.0 on 1.92), margin up (0.4 on 0.378), turnover level, shares down
    assert _values()["FSCORE"] == 8
    assert _values(CommonStockSharesOutstanding=(103.0, 101.0))["FSCORE"] == 7
    assert np.isnan(_values(CommonStockSharesOutstanding=(100_000.0, 101.0))["FSCORE"])                    # a count at another scale is blank
    assert np.isnan(_values(AssetsCurrent=None)["FSCORE"])


def test_a_financial_company_has_no_value_and_one_with_no_code_is_kept():
    bank, none = _values(codes={"A": "6022"}), _values(codes={"A": None})

    assert bank[[*cv.ORDER, *cv.SEEN]].isna().all() and bank["financial"]
    assert none["GPA"] == pytest.approx(0.2) and none["no_code"] and not none["financial"]


def test_a_blank_line_is_zero_only_where_the_lab_says_it_may_be():
    assert _values(ShortTermInvestments=None)["NOA"] == pytest.approx(-(500 + 20 + 800 - 100) / 1800)       # never filed, beside a cash flow
    assert np.isnan(_values(ShortTermInvestments=None, NetCashProvidedByUsedInOperatingActivities=None)["NOA"])
    assert np.isnan(_values(InventoryNet=None)["INVCH"]) and np.isnan(_values(SellingGeneralAndAdministrativeExpense=None)["OPA"])


def test_the_total_of_debt_stands_in_and_minority_holders_are_not_counted_twice():
    total = _facts(LongTermDebtNoncurrent=None, LongTermDebtCurrent=None)
    total["LongTermDebt"] = [{"end": "2021-12-31", "val": 525.0, "filed": "2022-02-20", "accn": "a", "form": "10-K"}]
    whole = _facts(StockholdersEquity=None)
    whole["StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"] = [{"end": "2021-12-31", "val": 820.0, "filed": "2022-02-20", "accn": "a", "form": "10-K"}]
    got = cv.one_month(_view({"A": total, "B": whole}), {}).set_index("key")

    assert got.loc["B", "NOA"] == pytest.approx(BY_HAND["NOA"])
    assert got.loc["A", "NOA"] == pytest.approx(BY_HAND["NOA"] - 25 / 1800)


def test_figures_of_two_days_are_not_put_together():
    later = _facts()
    later["Assets"] = [*later["Assets"], {"end": "2022-03-31", "val": 2100.0, "filed": "2022-05-01", "accn": "b", "form": "10-Q"}]

    assert np.isnan(cv.one_month(_view({"A": later}), {}).set_index("key").loc["A", "GPA"])


def test_no_equity_no_return_on_it():
    got = _values(StockholdersEquity=(-10.0, 750.0))
    assert np.isnan(got["OPBE"]) and np.isnan(got["ROE"]) and got["GPA"] == pytest.approx(0.2)


def test_the_trimmed_table_gives_the_same_values():
    view = _view({"A": _facts()})
    whole = view.table("filed_figures")
    old = whole.assign(period_end=D("2012-12-31"), date=D("2013-02-20"))
    late = whole.assign(date=D("2022-06-01"))
    cut = cv.trimmed(pd.concat([old, whole, late], ignore_index=True), AS_OF, AS_OF)

    assert (cut["date"] <= AS_OF).all()
    assert set(cut.loc[cut["period_end"] == D("2012-12-31"), "item"]) <= set(cv.SHARES)
    assert len(cut[cut["period_end"] > D("2020-01-01")]) == whole["item"].isin(cv.ITEMS).sum()


# --- the limits ------------------------------------------------------------------------------------------

def _frame(share: float, months=("2016-01", "2016-02", "2017-01")) -> pd.DataFrame:
    """100 names a month, the first 20 financial; the others have a value in `share` of the cases."""
    rows = [{"month": m, "date": D(f"{m}-28"), "key": f"N{i:03d}", "financial": i < 20, "X": float(i) if 20 <= i < 20 + 80 * share else np.nan}
            for m in months for i in range(100)]
    return pd.DataFrame(rows)


def test_coverage_is_of_those_that_are_not_financial():
    got = cv.covered(_frame(0.5), "X", 3)

    assert (got["of_all_members"], got["of_those_not_financial"], got["months_with_20_names"]) == (40.0, 50.0, 3)
    assert got["of_those_not_financial_by_year"] == {"2016": 50.0, "2017": 50.0} and all(got["meets"].values())
    assert cv.covered(_frame(0.45), "X", 3)["meets"] == {"enough values": True, "half of the rest": False, "a third in every year": True}
    assert not cv.covered(_frame(0.2), "X", 3)["meets"]["enough values"]


def test_what_is_measured_can_be_written_down():
    frame = _frame(1.0, ("2016-01", "2016-02"))
    frame = frame.assign(**{name: frame["X"] for name in [*cv.ORDER, *cv.SEEN, *cv.CONTROLS]})

    assert json.loads(json.dumps(cv.measure(frame, ["2016-01", "2016-02"])))["alike"]["GPA"]["momentum"] == 1.0


def test_two_that_rank_alike_and_a_month_with_too_few():
    frame = _frame(1.0).assign(Y=lambda f: -(f["X"] ** 3), Z=lambda f: f["X"].where(f["key"] < "N030"))
    got = cv.alike(frame, ["X", "Y", "Z"])

    assert got["X"]["Y"] == -1.0 and got["X"]["Z"] is None


def test_the_top_fifth_that_is_new():
    frame = _frame(1.0, ("2016-01", "2016-02"))
    frame.loc[frame["month"] == "2016-02", "X"] *= -1
    assert cv.top_fifth_new(frame, "X") == 100.0 and cv.top_fifth_new(_frame(1.0), "X") == 0.0


def _measured(alike: dict | None = None, poor: tuple = ()) -> dict:
    names = [*cv.ORDER, *cv.SEEN, *cv.CONTROLS]
    table = {one: {other: 1.0 if one == other else 0.1 for other in names} for one in names}
    for (one, other), r in (alike or {}).items():
        table[one][other] = table[other][one] = r
    return {"coverage": {name: {"meets": {"half of the rest": name not in poor}} for name in cv.ORDER}, "alike": table}


def test_the_later_of_two_alike_is_left_off_in_either_index_and_only_by_one_that_is_kept():
    plain = _measured()
    got = cv.picks({"sp500": plain, "sp400": _measured({("GPA", "OPA"): 0.70, ("OPA", "OPBE"): -0.9, ("CFOA", "PACC"): 0.69})})

    assert "OPA" in got["left_off"] and "GPA" in got["kept"]
    assert "OPBE" in got["kept"] and "CFOA" in got["kept"]                       # OPA is not kept, so it pushes nobody off


def test_one_like_the_factor_or_with_too_few_values_is_left_off_and_a_relative_is_named():
    got = cv.picks({"sp500": _measured({("ROA", "ROE"): 0.8, ("GPA", "profitability"): 0.55, ("OPBE", "profitability"): 0.7}, poor=("FSCORE",)), "sp400": _measured()})

    assert "profitability" in got["left_off"]["OPBE"] and "coverage" in got["left_off"]["FSCORE"]
    assert got["close_relatives"]["GPA"] == {"profitability": 0.55} and got["close_relatives"]["ROA"] == {"ROE": 0.8}
    assert "GPA" in got["kept"] and len(got["kept"]) == cv.AT_MOST
