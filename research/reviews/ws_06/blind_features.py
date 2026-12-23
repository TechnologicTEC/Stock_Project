"""
The red team's own version of WS-06's 13 features, written from the words of
research/registry/ws_06.yaml ALONE (PROGRAM.md Section 11.3: "Reproduce the key
numbers yourself").

WRITTEN BLIND. When this file was written the red team had read the registry,
CANDIDATES.md, the findings report and the lab's own interface, calendar and
loader. It had NOT opened research/lab/features/ws_06/ (the features), nor the
definitions in research/workstreams/ws_06/candidate_shapes.py, nor the tests
in tests/research/ws_06/. So a value that agrees here agrees with the
registry's words as a second reader took them, not with the first reader's
code.

WHAT IT READS. A name's split-adjusted closes as the view hands them
(`view.name(key).prices["close"]`, cut at the scoring day), the month's
members (`view.keys()`), and the lab's two tables through `view.table`
("sic_codes", "spy_closes"). Closes only. NOTHING HERE COMPUTES OR READS A
RETURN AFTER THE SCORING DAY, and nothing reads a result of the harness.

HOW THE REGISTRY'S WORDS WERE TAKEN (each is a choice a second reader made;
where the workstream's code chose otherwise the comparison shows it)
  C               the "close" column, rows with a number, oldest first
  the newest close is at most 14 days old
                  (scoring day - day of the newest close) <= 14 calendar
                  days. A name that fails has no value for any entry and is
                  in no industry's mean
  month end       the name's last close of a calendar month. "This month" is
                  the calendar month of the scoring day. me(k) is the month
                  end k calendar months before this month's; a calendar month
                  with no close of the name has none
  daily change    C / the name's close before it - 1
  daily step      C - the name's close before it (RSI, STEADY: its sign)
  a window        the name's own last N closes, the newest included
  two-digit code  the first two characters of the four-digit SIC code in the
                  row of "sic_codes" dated the scoring day
  SPY's change    close / SPY's close before it - 1, from "spy_closes"

THE RULE OF THE COMPARISON, written before any value of the workstream's
features was read (research/RULES.md, "How a measurement is made"). For an
entry, an index and a month the two versions AGREE when
  (a) the same names have a value, and
  (b) every value is within 1e-9 x max(1, |value|) of the other.
Anything else is a difference. It is counted and shown: names with a value in
one version and not the other, and values apart, with the month's Spearman
rank correlation of the two (the harness reads ranks). Nothing is changed in
either version to make them agree; the review says which reading of the
registry each follows.

For WS06-SEASON the month is checked a second way: the workstream's values
are set beside this file's reading (me(11) / me(12) - 1), beside the same
return one calendar month EARLIER (me(12) / me(13) - 1) and one LATER
(me(10) / me(11) - 1). The right month is the one the registry names: for a
hold entered in June 2020, scored at the end of May, June 2019's return.
"""
from __future__ import annotations

from datetime import date, datetime

import numpy as np
import pandas as pd

IDS = ("WS06-REV1M", "WS06-LOWVOL", "WS06-SEASON", "WS06-HIGH52", "WS06-REVIND", "WS06-INDMOM", "WS06-GOLDEN", "WS06-RSI",
       "WS06-MACD", "WS06-BOLL", "WS06-LOWIVOL", "WS06-STEADY", "WS06-RESMOM")
STALE_AFTER_DAYS = 14
SMALLEST_GROUP = 5


def _day(value) -> date:
    return value.date() if isinstance(value, datetime) else value


def _month_number(day: date) -> int:
    return day.year * 12 + day.month - 1


class Closes:
    """One name's closes up to the scoring day: `days` and `c`, oldest first, and its month ends."""

    def __init__(self, frame, as_of: date):
        self.as_of, self.days, self.c = as_of, [], np.array([], dtype="float64")
        if frame is not None and len(frame) and "close" in frame.columns:
            series = frame["close"].astype("float64")
            series = series[series.notna()]
            order = sorted(range(len(series)), key=lambda i: _day(series.index[i]))
            self.days = [_day(series.index[i]) for i in order]
            self.c = series.to_numpy()[order]
        self._ends: dict[int, float] | None = None

    def fresh(self) -> bool:
        return bool(self.days) and (self.as_of - self.days[-1]).days <= STALE_AFTER_DAYS

    def month_end(self, k: int) -> float | None:
        """The name's last close of the calendar month k months before the scoring day's month, or None."""
        if self._ends is None:
            self._ends = {}
            for day, close in zip(self.days, self.c):            # oldest first: the last one of a month stays
                self._ends[_month_number(day)] = float(close)
        return self._ends.get(_month_number(self.as_of) - k)

    def last(self, n: int) -> np.ndarray | None:
        """The last n closes, or None where the name has fewer."""
        return self.c[-n:] if len(self.c) >= n else None


def _ratio(top: float | None, bottom: float | None) -> float | None:
    if top is None or bottom is None or bottom == 0:
        return None
    return top / bottom - 1.0


# --- the entries that read one name's closes --------------------------------------------------------------------------

def rev1m(x: Closes):
    """Less the return of the last calendar month: -(C at this month end / C at the month end before - 1)."""
    got = _ratio(x.month_end(0), x.month_end(1))
    return None if got is None else -got


def lowvol(x: Closes):
    """Less the standard deviation (n - 1) of the last 252 daily changes of C. A name needs 253 closes."""
    c = x.last(253)
    if c is None:
        return None
    return -float(np.std(c[1:] / c[:-1] - 1.0, ddof=1))


def season(x: Closes, shift: int = 0):
    """C at the month end 11 months before this month's, over C at the month end 12 months before it, - 1.
    `shift` moves the month read: +1 one calendar month earlier, -1 one later (the check of the month)."""
    return _ratio(x.month_end(11 + shift), x.month_end(12 + shift))


def high52(x: Closes):
    """The newest C over the highest C of the last 252 closes, the newest included. A name needs 253 closes."""
    if x.last(253) is None:
        return None
    c = x.last(252)
    return float(c[-1] / np.max(c))


def golden(x: Closes):
    """The mean of the last 50 closes over the mean of the last 200, - 1. A name needs 200 closes."""
    c = x.last(200)
    if c is None:
        return None
    return float(np.mean(c[-50:]) / np.mean(c) - 1.0)


def rsi(x: Closes):
    """Less the 14-day RSI over the last 100 closes: of their 99 steps, the average rise and fall start as the means of the
    first 14 and are carried on by (13 x the last average + the new step) / 14. RSI = 100 x rise / (rise + fall)."""
    c = x.last(100)
    if c is None:
        return None
    steps = np.diff(c)
    rises, falls = np.where(steps > 0, steps, 0.0), np.where(steps < 0, -steps, 0.0)
    rise, fall = float(np.mean(rises[:14])), float(np.mean(falls[:14]))
    for up, down in zip(rises[14:], falls[14:]):
        rise, fall = (13.0 * rise + up) / 14.0, (13.0 * fall + down) / 14.0
    if rise + fall == 0:
        return None
    return -100.0 * rise / (rise + fall)


def _ema(values: np.ndarray, days: int) -> np.ndarray:
    weight, out = 2.0 / (days + 1.0), np.empty(len(values), dtype="float64")
    out[0] = values[0]
    for i in range(1, len(values)):
        out[i] = weight * values[i] + (1.0 - weight) * out[i - 1]
    return out


def macd(x: Closes):
    """Over the last 100 closes: the 12-day exponential average less the 26-day one; the signal line is the 9-day
    exponential average of that line; each started at its first value, weight 2 / (days + 1). (line - signal) / newest C."""
    c = x.last(100)
    if c is None:
        return None
    line = _ema(c, 12) - _ema(c, 26)
    return float((line[-1] - _ema(line, 9)[-1]) / c[-1])


def boll(x: Closes):
    """Less (the newest C - the mean of the last 20 closes) / the standard deviation (n) of those 20 closes."""
    c = x.last(20)
    if c is None:
        return None
    spread = float(np.std(c, ddof=0))
    if spread == 0:
        return None
    return -float((c[-1] - np.mean(c)) / spread)


def steady(x: Closes):
    """The share of up days less the share of down days, over the 231 daily steps from 252 to 21 trading days ago. A day
    with no change counts in neither share and is in the total. A name needs 253 closes."""
    c = x.last(253)
    if c is None:
        return None
    steps = np.diff(c)[:231]                     # the 252 steps of the year, without its latest 21
    return float((np.sum(steps > 0) - np.sum(steps < 0)) / 231.0)


def _left_over(y: np.ndarray, x: np.ndarray) -> np.ndarray:
    """What is left of y when it is regressed on x with a constant."""
    design = np.column_stack([np.ones(len(x)), x])
    fit, *_ = np.linalg.lstsq(design, y, rcond=None)
    return y - design @ fit


def lowivol(x: Closes, spy_change: dict):
    """Less the standard deviation (n - 2) of what is left over when the name's daily changes of C in this month are
    regressed on SPY's on the same days, with a constant. 15 days or more."""
    month = _month_number(x.as_of)
    own, market = [], []
    for i in range(1, len(x.days)):
        day = x.days[i]
        if _month_number(day) == month and day in spy_change:
            own.append(x.c[i] / x.c[i - 1] - 1.0)
            market.append(spy_change[day])
    if len(own) < 15:
        return None
    rest = _left_over(np.array(own), np.array(market))
    return -float(np.sqrt(np.sum(rest ** 2) / (len(own) - 2)))


def resmom(x: Closes, spy_month_end):
    """The name's last 36 monthly changes of C, month end to month end, this month's the latest, regressed on SPY's with a
    constant. Of what is left over, the 11 months before this one are summed and divided by their own standard deviation
    (n - 1). A name needs all 36 changes (37 month ends)."""
    own, market = [], []
    for k in range(36):                          # k = 0 is this month's change
        mine, spys = _ratio(x.month_end(k), x.month_end(k + 1)), _ratio(spy_month_end(k), spy_month_end(k + 1))
        if mine is None or spys is None:
            return None
        own.append(mine)
        market.append(spys)
    rest = _left_over(np.array(own), np.array(market))[1:12]          # the 11 months before this one
    spread = float(np.std(rest, ddof=1))
    if spread == 0:
        return None
    return float(np.sum(rest) / spread)


# --- one month, every entry ---------------------------------------------------------------------------------------------

def _against_the_industry(own: dict, code: dict, *, less_the_mean: bool) -> dict:
    """{key: value} from each name's own figure and its industry's mean of that figure, over the names that have a figure
    and share a two-digit code, where they are 5 or more. less_the_mean: the figure less the mean; otherwise the mean."""
    groups: dict[str, list] = {}
    for key, value in own.items():
        if key in code:
            groups.setdefault(code[key], []).append(value)
    out = {}
    for key, value in own.items():
        group = groups.get(code.get(key), [])
        if len(group) >= SMALLEST_GROUP:
            mean = float(np.mean(group))
            out[key] = value - mean if less_the_mean else mean
    return out


def all_entries(view, *, season_shifts: tuple = ()) -> dict:
    """{entry id: Series key -> value} for the view's month, every one of the 13. A name with no value is not in its
    Series. With `season_shifts`, also "WS06-SEASON shifted +1" and so on (the check of the month)."""
    as_of = view.as_of
    names = {key: Closes(view.name(key).prices, as_of) for key in view.keys()}
    names = {key: x for key, x in names.items() if x.fresh()}

    spy = view.table("spy_closes").sort_values("date", kind="mergesort")
    spy_days, spy_c = [_day(day) for day in spy["date"]], spy["close"].to_numpy(dtype="float64")
    spy_change = {spy_days[i]: spy_c[i] / spy_c[i - 1] - 1.0 for i in range(1, len(spy_days))}
    spy_ends: dict[int, float] = {}
    for day, close in zip(spy_days, spy_c):
        spy_ends[_month_number(day)] = float(close)
    this_month = _month_number(as_of)

    codes = view.table("sic_codes")
    codes = codes[[_day(day) == as_of for day in codes["date"]]]
    code = {str(key): str(sic)[:2] for key, sic in zip(codes["key"], codes["sic"]) if isinstance(sic, str) and sic.strip()}

    one_name = {"WS06-REV1M": rev1m, "WS06-LOWVOL": lowvol, "WS06-SEASON": season, "WS06-HIGH52": high52, "WS06-GOLDEN": golden,
                "WS06-RSI": rsi, "WS06-MACD": macd, "WS06-BOLL": boll, "WS06-STEADY": steady,
                "WS06-LOWIVOL": lambda x: lowivol(x, spy_change),
                "WS06-RESMOM": lambda x: resmom(x, lambda k: spy_ends.get(this_month - k))}
    for shift in season_shifts:
        one_name[f"WS06-SEASON shifted {shift:+d}"] = lambda x, shift=shift: season(x, shift)

    out: dict[str, dict] = {entry: {} for entry in one_name}
    six_months: dict[str, float] = {}
    for key, x in names.items():
        for entry, compute in one_name.items():
            value = compute(x)
            if value is not None and np.isfinite(value):
                out[entry][key] = float(value)
        over_six = _ratio(x.month_end(0), x.month_end(6))
        if over_six is not None and np.isfinite(over_six):
            six_months[key] = float(over_six)

    out["WS06-REVIND"] = _against_the_industry(out["WS06-REV1M"], code, less_the_mean=True)
    out["WS06-INDMOM"] = _against_the_industry(six_months, code, less_the_mean=False)
    return {entry: pd.Series(values, dtype="float64") for entry, values in out.items()}
