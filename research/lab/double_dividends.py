"""
A dividend that Alpaca's list holds twice is taken out of the fully adjusted
series twice (found 8 Dec 2026; registry ws-00.yaml, WS00-H2016, and
phase-1.yaml, decisions_added_8_dec_2026_night).

HOW IT WAS FOUND. Aimco's special dividend of 3 November 2020 is one dividend
of 8.20 a share by its own filing (0001193125-20-274940). Alpaca's list of
cash dividends holds it twice, once under each of two CUSIPs. The fully
adjusted series' step that day is 1.8025: one dividend gives 1.3428, and one
dividend taken out twice gives 1.8031. A scan of the whole list
(results/double_dividend_rows.json): 45 symbol-days hold one dividend more
than once at one rate; 25 read as carried for every row, none as carried
once, 19 were too small to tell at 0.3%.

THE OWNER, that night: "Fix the doubled dividends before the test: where Alpaca's
list holds one dividend twice, take it out once. Fix the 25 that read as
doubled; put the other 20 through the same check and list any it cannot
settle."

THE WORDS.
  ONCE        the close as traded the day before over that close less the
              rate: what ONE dividend takes out of the closes before the
              ex-day
  EVERY ROW   ONCE to the power of the rows the list holds for it
  THE STEP    what the series does take out on the day, measured in the
              files: (close as traded / fully adjusted close) the day before
              over the same on the ex-day
  THE FIX     the fully adjusted closes before the ex-day are multiplied by
              ONCE to the power of the rows less one (`multiplier`): each
              repeat comes out and one dividend stays in. The split-adjusted
              closes carry no dividend and are never touched.

THE CHECK for a symbol-day the 0.3% could not tell apart (`reading`): the
step is made from four closes read from the files, each of which may be off
by half a cent (`allowed`, the allowance of the price door's level check). It
READS AS EVERY ROW when EVERY ROW is inside that allowance of the step and
ONCE is not; AS ONCE the other way round; anything else CANNOT BE SETTLED.

LISTED ONCE, CARRIED TWICE (the owner, 11 Dec 2026: "every real dividend is taken
out exactly once, whatever doubled it"). DHC's dividends of 26 July and 25
October 2019 are in the list once and in the series twice (the step is ONCE
squared; results/dividends_carried_twice.json). Such a row says so in a last
column, `carried`: how often the SERIES carries the dividend. THE FIX is then
ONCE to the power of `carried` less one. A row with no `carried` is carried
as often as it is listed: every row of 8 Dec.

THE TABLE (research/workstreams/phase-1/dividends_listed_twice.csv) holds one
row a symbol-day: key, symbol, ex_day, rate, rows, the_series_step, reads,
fix ("take out once" or "none"), why, carried. Only a row ruled "take out once"
changes a series (research.lab.prices.dividend_changes) or the lab's list of
dividend events (research.lab.event_returns.dividends_by_symbol).

Pure functions on price LEVELS: nothing here computes a return.
"""
from __future__ import annotations

import csv
from datetime import date

HALF_A_CENT = 0.005
EVERY_ROW, ONCE, NOT_SETTLED = "every row", "once", "cannot be settled"
FIXES = {"take out once": True, "none": False}


def once(close_before: float, rate: float) -> float:
    """What one dividend of `rate` takes out of the closes before its ex-day: the close as traded the day
    before over that close less the rate."""
    if rate <= 0 or rate >= close_before:
        raise ValueError(f"a dividend of {rate} on a close of {close_before}: the rate must be above zero and under the close")
    return close_before / (close_before - rate)


def step(raw_before: float, adjusted_before: float, raw_day: float, adjusted_day: float) -> float:
    """What the adjusted series takes out on a day: the close as traded over the adjusted close the day
    before, over the same on the day. Two series on the same day, on two days: a level, not a return."""
    return (raw_before / adjusted_before) / (raw_day / adjusted_day)


def multiplier(close_before: float, rate: float, *, rows: int) -> float:
    """What the fully adjusted closes BEFORE the ex-day are multiplied by so that a dividend the list holds
    `rows` times stays in the series once: ONCE to the power of the rows less one. 1 for a single row."""
    if rows < 1:
        raise ValueError("a dividend is listed at least once")
    return once(close_before, rate) ** (rows - 1) if rows > 1 else 1.0


def allowed(*closes: float) -> float:
    """How far, as a share of itself, a step made from these closes may be off when each is off by up to half
    a cent."""
    return HALF_A_CENT * sum(1.0 / close for close in closes)


def reading(the_step: float, the_once: float, *, rows: int, allowed: float) -> str:
    """EVERY ROW, ONCE or CANNOT BE SETTLED: which of the two figures the measured step is, by what rounding
    allows. A step that could be either, or is neither, cannot be settled."""
    every = the_once ** rows
    near_every = abs(the_step / every - 1.0) <= allowed
    near_once = abs(the_step / the_once - 1.0) <= allowed
    if near_every and not near_once:
        return EVERY_ROW
    if near_once and not near_every:
        return ONCE
    return NOT_SETTLED


def read_table(path) -> dict[str, list[dict]]:
    """{key: [{"symbol", "day", "rate", "rows", "carried", "the_series_step", "reads", "fix", "why"}]} from the
    table of dividends the series carries more than once. "fix" is True only for a row ruled "take out
    once". A fix this reader does not know is an error.

    "rows" is how often the LIST holds the dividend; "carried" is how often the SERIES carries it. For the
    rows of 8 Dec 2026 the two are one figure and the table has no `carried` for them: it is read as the
    rows. A row with a `carried` of its own is a dividend the list holds once and the series takes out
    twice (the owner, 11 Dec 2026: "every real dividend is taken out exactly once, whatever doubled it")."""
    out: dict[str, list[dict]] = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            text = row["fix"].strip()
            if text not in FIXES:
                raise ValueError(f"{row['key']} {row['ex_day']}: the fix {text!r} is not one this reader knows ({', '.join(FIXES)})")
            carried = int(row["carried"]) if (row.get("carried") or "").strip() else int(row["rows"])
            if carried < 1:
                raise ValueError(f"{row['key']} {row['ex_day']}: a dividend is carried at least once, not {carried} times")
            out.setdefault(row["key"], []).append({
                "symbol": row["symbol"], "day": date.fromisoformat(row["ex_day"]), "rate": float(row["rate"]), "rows": int(row["rows"]),
                "carried": carried,
                "the_series_step": float(row["the_series_step"]) if row["the_series_step"].strip() else None,
                "reads": row["reads"], "fix": FIXES[text], "why": row["why"]})
    return out


def counted_once(table: dict[str, list[dict]]) -> set[tuple[str, date]]:
    """{(symbol, ex-day)} ruled one dividend held more than once: what the lab's list of dividend events
    counts once (research.lab.event_returns.dividends_by_symbol)."""
    return {(row["symbol"], row["day"]) for rows in table.values() for row in rows if row["fix"]}
