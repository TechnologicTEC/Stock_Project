"""What WS-02's seven features share: the rules that registry/ws_02.yaml gives for all of them. Each works on the lab's filed figures as
the view hands them over (research.lab.features.filed), cut off at its day; nothing here reads anything else.

  one day       every figure in a value has the period end of `assets`; a figure for another day counts as blank
  before        the same tag's figure a year earlier, as the lab hands it over
  zero          a blank is zero only where a feature asks for it (zero=True), the lab says it may be (may_be_zero), and the operating cash
                flow it says so by has the period end of `assets`. The year before is then zero too
  dividing      by something above zero, or the value is blank
  financials    SIC codes 6000 to 6999 have no value. A name with no code is kept

The filed figures are whole dollars, so sums of them are exact. Each feature adds up first and divides last: equal companies get equal
numbers, to the last digit."""
from __future__ import annotations

from typing import Callable

import pandas as pd

from research.lab.features import filed
from research.lab.features.interface import Feature, Label

DAY, CASH_FLOW = "assets", "operating_cash_flow"
FINANCIAL = range(6000, 7000)
LAG_RULE = ("filed figures by the day each became public, up to the as-of day, the prior month's last trading day; no period ended over 200 days "
            "before it")


def _ends_with_the_assets(view, item: str) -> pd.Series:
    """For each name: does the item's period end on the day of the newest assets?"""
    ends, day = filed.figures(view, item)["period_end"], filed.figures(view, DAY)["period_end"]
    return pd.Series([one is not None and one == other for one, other in zip(ends, day)], index=day.index, dtype=bool)


def pair(view, item: str, *, zero: bool = False) -> tuple[pd.Series, pd.Series]:
    """(the figure, the figure a year before) of every name of the month."""
    got = filed.figures(view, item)
    now, before = (got[column].where(_ends_with_the_assets(view, item)) for column in ("value", "before"))
    if zero:
        nil = got["may_be_zero"].astype(bool) & _ends_with_the_assets(view, CASH_FLOW)
        now, before = now.mask(nil, 0.0), before.mask(nil, 0.0)
    return now, before


def change(view, item: str, *, zero: bool = False) -> pd.Series:
    now, before = pair(view, item, zero=zero)
    return now - before


def tag(view, item: str) -> pd.Series:
    """Which of SEC's tags gave the figure."""
    return filed.figures(view, item)["tag"]


def average_assets(view) -> pd.Series:
    now, before = pair(view, DAY)
    return (now + before) / 2


def over(top: pd.Series, bottom: pd.Series) -> pd.Series:
    return top / bottom.where(bottom > 0)


def financial(view) -> pd.Series:
    """For each name: is it a bank, an insurer or a property company, by its code on the scoring day?"""
    codes = view.table("sic_codes")
    today = codes[(codes["date"] == view.as_of).to_numpy()]
    code = dict(zip(today["key"], today["sic"]))
    return pd.Series([key in code and int(code[key]) in FINANCIAL for key in view.keys()], index=view.keys(), dtype=bool)


def feature(entry_id: str, items: tuple, literature_ref: str, work: Callable) -> Feature:
    """The Feature of one entry: work(view) for every name of the month, with the financial companies left blank."""
    def compute(view, as_of) -> pd.Series:
        return work(view).where(~view.remember("ws-02: financial companies", lambda: financial(view)))

    return Feature(Label(id=entry_id, workstream="ws-02", inputs=(*items, "sic_codes"), lag_rule=LAG_RULE, expected_sign=1, literature_ref=literature_ref), compute)
