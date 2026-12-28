"""Made-up filings, market caps and SIC codes for the tests of WS-18's features, put through the lab's own maker of the filed figures and handed over as the lab's tables. No data file and no
return is read, and a feature that asks for a name's prices is refused.

NOTHING LATER IS SEEN, shown in every test that goes through `values`. The values are made twice: from the tables as they stand on the scoring day, and from the same tables with rows added for
other days: a report filed the day after, and the market caps and codes of the scoring days before and after. The two must be equal to the last digit. And the added rows must be able to matter: on
the next scoring day, when all of them are public, every name's value is another. Without that second half the first would prove nothing."""
from __future__ import annotations

from datetime import date, timedelta
from types import SimpleNamespace

import numpy as np
import pandas as pd

from research.lab import calendar, filed_figures
from research.lab.features import interface

D = date.fromisoformat
BEFORE, AS_OF, NEXT = D("2022-04-29"), D("2022-05-31"), D("2022-06-30")
MONTHS = [calendar.Month("2022-05", BEFORE, D("2022-05-02")), calendar.Month("2022-06", AS_OF, D("2022-06-01")), calendar.Month("2022-07", NEXT, D("2022-07-01"))]
RESEARCH, RESEARCH_2 = "ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"
CASH, CASH_2 = "NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"
INCOME, DEPRECIATION = "NetIncomeLoss", "DepreciationDepletionAndAmortization"
CAP, INDUSTRY, TRUST = 200.0, "3571", "6798"


def part(value: float, start: str, end: str, filed: str) -> dict:
    """One filed fact of a flow, from `start` to `end`."""
    return {"start": start, "end": end, "val": value, "filed": filed, "accn": f"{end}{filed}", "form": "10-Q"}


def year(value: float, end: str = "2021-12-31", filed: str = "2022-02-20") -> dict:
    """Twelve months that ended on `end`, as an annual report gives them."""
    last = D(end)
    return {**part(value, str(last.replace(year=last.year - 1) + timedelta(days=1)), end, filed), "form": "10-K"}


def put_together(*, again: float) -> list:
    """The year 2021 (100), its first quarter (20), and the first quarter of 2022 (30), whose report gives the quarter a year before once more, as `again`. So twelve months to 31 March 2022 are
    110, or blank for two bases where `again` is over 10% from 20."""
    return [year(100.0), part(20.0, "2021-01-01", "2021-03-31", "2021-05-01"), part(30.0, "2022-01-01", "2022-03-31", "2022-05-01"), part(again, "2021-01-01", "2021-03-31", "2022-05-01")]


def _figures(name: str, tags: dict) -> list:
    facts = {"facts": {"us-gaap": {tag: {"units": {"USD": found}} for tag, found in tags.items() if found}}}
    return [{**row, "filings": name} for row in filed_figures.table_rows(facts, {})]


def panel(companies: dict, caps: dict | None = None, codes: dict | None = None, other_days: dict | None = None) -> interface.Panel:
    """The panel of {name: {tag: [filed facts]}}. A name's market cap is CAP and its code INDUSTRY unless `caps` and `codes` say otherwise; None is none. `other_days`: {name: its code on the
    other two scoring days}; with it come the other days' caps, and for every name a report filed on 1 June 2022, the day after the scoring day."""
    caps, codes = ({**{name: usual for name in companies}, **(given or {})} for usual, given in ((CAP, caps), (INDUSTRY, codes)))
    of_caps, of_codes = [(AS_OF, name, cap) for name, cap in caps.items()], [(AS_OF, name, code) for name, code in codes.items()]
    figures = [row for name, tags in companies.items() for row in _figures(name, tags)]
    if other_days is not None:
        after = {tag: [year(amount, "2022-04-30", "2022-06-01"), year(amount / 2, "2021-04-30", "2022-06-01")] for tag, amount in ((RESEARCH, 7777.0), (RESEARCH_2, 5555.0), (CASH, 8888.0), (CASH_2, 6666.0))}
        figures = [row for name, tags in companies.items() for row in _figures(name, {tag: [*tags.get(tag, []), *after.get(tag, [])] for tag in {**tags, **after}})]
        of_caps += [(day, name, cap) for name in companies for day, cap in ((BEFORE, 13.0), (NEXT, 17.0))]
        of_codes += [(day, name, code) for name, code in other_days.items() for day in (BEFORE, NEXT)]
    tables = {"filed_figures": pd.DataFrame(figures, columns=list(filed_figures.COLUMNS)),
              "filed_for": pd.DataFrame([{"date": month.as_of, "key": name, "filings": name} for month in MONTHS for name in companies]),
              "market_caps": pd.DataFrame([{"date": day, "key": name, "market_cap": cap} for day, name, cap in of_caps if cap is not None], columns=["date", "key", "market_cap"]),
              "sic_codes": pd.DataFrame([{"date": day, "key": name, "sic": code} for day, name, code in of_codes if code is not None], columns=["date", "key", "sic"])}

    def refuse(key, day, entry):
        raise AssertionError("no feature of WS-18 reads a name's prices, splits or filings by itself")

    return interface.Panel(SimpleNamespace(name=refuse), MONTHS, {month.label: list(companies) for month in MONTHS}, universe="sp500", tables=tables)


def values(feature, companies: dict, caps: dict | None = None, codes: dict | None = None, *, each: bool = True) -> pd.Series:
    """The feature's values on the scoring day, with nothing later seen, and what is later shown to matter: for every name, or with each=False for the month as a whole."""
    alone = feature.values(panel(companies, caps, codes).at(AS_OF))
    there = panel(companies, caps, codes, {name: TRUST if np.isfinite(alone[name]) else INDUSTRY for name in companies})
    got, then = feature.values(there.at(AS_OF)), feature.values(there.at(NEXT))
    pd.testing.assert_series_equal(got, alone, check_exact=True)
    unmoved = [name for name in companies if got[name] == then[name] or (np.isnan(got[name]) and np.isnan(then[name]))]
    assert not unmoved if each else len(unmoved) < len(companies), f"what is later could not have changed {unmoved}"
    return got
