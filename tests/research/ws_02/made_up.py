"""Made-up filings for WS-02's feature tests, put through the lab's own maker of the filed figures and handed over as the lab's
tables. No data file and no return is read."""
from __future__ import annotations

from datetime import date
from types import SimpleNamespace

import pandas as pd

from research.lab import calendar, filed_figures
from research.lab.features import interface
from tests.research.ws_02.test_candidate_values import BALANCES, FLOWS

D = date.fromisoformat
AS_OF, LATER = D("2022-05-31"), D("2022-06-01")
MONTH = calendar.Month("2022-06", AS_OF, LATER)
TAG = {"gross_profit": "GrossProfit", "net_income": "NetIncomeLoss", "operating_cash_flow": "NetCashProvidedByUsedInOperatingActivities",
       "depreciation": "DepreciationDepletionAndAmortization", "assets": "Assets", "equity": "StockholdersEquity", "minority_interest": "MinorityInterest",
       "cash": "CashAndCashEquivalentsAtCarryingValue", "short_term_investments": "ShortTermInvestments", "inventory": "InventoryNet",
       "current_assets": "AssetsCurrent", "current_liabilities": "LiabilitiesCurrent", "long_term_debt": "LongTermDebtNoncurrent",
       "debt_due_in_a_year": "LongTermDebtCurrent", "short_term_borrowings": "ShortTermBorrowings", "current_debt_all": "DebtCurrent"}
WHOLE_GROUP = "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"


def row(tag: str, end: str, value: float, filed: str) -> dict:
    """One filed fact: twelve months for a flow, a day for a balance."""
    starts = {"start": f"{int(end[:4])}-01-01"} if tag in FLOWS else {}
    return {**starts, "end": end, "val": value, "filed": filed, "accn": f"{tag}{end}", "form": "10-K"}


def company(times: int = 1, without: tuple = (), **changed) -> dict:
    """{tag: its rows} of one company with two full years, every figure `times` as large. `changed` is by item: (this year, the year before),
    either of them None where it is not filed. An item in `without` is never filed; nor, for gross profit, is the cost of revenue, or the
    lab would make it from the two."""
    pairs = {**FLOWS, **BALANCES} | {TAG[item]: pair for item, pair in changed.items()}
    left_out = {TAG[item] for item in without} | ({"CostOfRevenue"} if "gross_profit" in without else set())
    return {tag: [row(tag, f"{year}-12-31", value * times, f"{year + 1}-02-20") for year, value in zip((2021, 2020), pair) if value is not None]
            for tag, pair in pairs.items() if tag not in left_out}


def view(companies: dict, codes: dict | None = None, extra: list = ()) -> interface.View:
    """The scoring day's view of {name: company(...)}. `codes`: {name: SIC code, or None for none}. `extra`: more rows of sic_codes."""
    rows = []
    for name, tags in companies.items():
        facts = {"facts": {"us-gaap": {tag: {"units": {"USD": found}} for tag, found in tags.items() if found}}}
        rows += [{**one, "filings": name} for one in filed_figures.table_rows(facts, {})]
    codes = {name: "3571" for name in companies} | (codes or {})
    sic = [{"date": AS_OF, "key": name, "sic": code} for name, code in codes.items() if code] + list(extra)
    tables = {"filed_figures": pd.DataFrame(rows, columns=list(filed_figures.COLUMNS)),
              "filed_for": pd.DataFrame([{"date": AS_OF, "key": name, "filings": name} for name in companies]),
              "sic_codes": pd.DataFrame(sic, columns=["date", "key", "sic"])}

    def refuse(key, day, entry):
        raise AssertionError("no feature of WS-02 reads a name's prices")

    return interface.Panel(SimpleNamespace(name=refuse), [MONTH], {MONTH.label: list(companies)}, universe="sp500", tables=tables).at(AS_OF)
