"""What several of WS-06's features share: closes that are new enough, month ends, an industry's mean, SPY's closes. Each works
on what a view hands over, cut off at its day; nothing here reads anything else.

C is the split-adjusted close, the only price a feature is handed. "Month end" is a name's last close of a calendar month. A
window counts the name's own closes. Where there is no value there is a blank: the name is left out and counted."""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

BLANK = float("nan")
STALE_DAYS = 14                                # the platform's stale-price rule (PROGRAM.md Section 5, the universe table)
YEAR = 252                                     # trading days
WARM_UP = 100                                  # the closes RSI and MACD are worked out over
SMALLEST_INDUSTRY = 5                          # names with a value
MONTH_ENDS_FROM = 900                          # the newest closes month ends are read from: 37 months hold 851 at most
LAG_RULE = "the closes up to the as-of day, the prior month's last trading day; nothing later is handed over"


def each_name(view, as_of, work: Callable) -> pd.Series:
    """{key: work(closes)} for the month's names, blank where the newest close is more than 14 days old or there is none."""
    def one(key: str) -> float:
        closes = view.name(key).prices["close"]
        return work(closes) if len(closes) and (as_of - closes.index[-1]).days <= STALE_DAYS else BLANK

    return pd.Series({key: one(key) for key in view.keys()}, dtype=float)


def month_before(month: tuple[int, int], back: int) -> tuple[int, int]:
    """The (year, month) that is `back` months before."""
    count = month[0] * 12 + month[1] - 1 - back
    return count // 12, count % 12 + 1


def month_ends(closes: pd.Series) -> dict:
    """{(year, month): the month's last close}."""
    newest = closes.iloc[-MONTH_ENDS_FROM:]
    return {(day.year, day.month): close for day, close in zip(newest.index, newest.tolist())}                # the last one stays


def change(ends: dict, newer: tuple, older: tuple) -> float:
    """The change from one month end to a later one; blank where either month has no close."""
    return ends[newer] / ends[older] - 1 if newer in ends and older in ends else BLANK


def daily_changes(closes: pd.Series) -> pd.Series:
    values = closes.to_numpy(dtype=float)
    return pd.Series(values[1:] / values[:-1] - 1, index=closes.index[1:])


def left_over(own: np.ndarray, market: np.ndarray) -> np.ndarray:
    """What a straight line of `own` on `market`, with a constant, leaves over."""
    slope, level = np.polyfit(market, own, 1)
    return own - level - slope * market


def spy_closes(view) -> pd.Series:
    """SPY's total-return closes by day, up to the view's day. Only its changes are read, never its level."""
    table = view.table("spy_closes")
    return pd.Series(table["close"].to_numpy(dtype=float), index=list(table["date"]))


def industry_mean(view, as_of, values: pd.Series) -> pd.Series:
    """For each name of `values`, the mean over the month's members that have a value and share its two-digit SIC code, itself
    included, where they are 5 or more; blank otherwise. The codes read are the ones dated the as-of day."""
    codes = view.table("sic_codes")
    today = codes[[day == as_of for day in codes["date"]]]
    industry = values.index.to_series().map(dict(zip(today["key"], today["sic"].str[:2])))
    groups = values.groupby(industry)
    return groups.transform("mean").where(groups.transform("count") >= SMALLEST_INDUSTRY)
