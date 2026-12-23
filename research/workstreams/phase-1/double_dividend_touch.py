"""WHAT the dividends the adjusted series carries twice TOUCH: a count from
days alone. (results/double_dividend_rows.json, 8 Dec 2026: of 45 symbol-days
on which Alpaca's list holds one dividend twice, 25 read as carried for every
row, 19 are too small to tell and none reads as carried once.) For the owner's
ruling. NOTHING IS FIXED. Written and committed before it is run.

FOR EACH symbol-day that reads "every row" or "too small to tell", members
only, by the calendar, as as_is_moves_count.py counts:
  HOLDS      member months whose hold of 21, 63, 126 or 252 trading days has
             the ex-day after its entry day and on or before its last day
  MOMENTUM   NOT COUNTED: the engine's momentum reads the split-adjusted
             closes, which carry no dividend
each split at 1 September 2021 by the month's entry day. Shown with each:
ONCE, the figure the series' return across the day is too high by if the
dividend is carried twice (close the day before / (that close - the rate)).

No price is read here beyond what the scan's result holds, and no return. No
call: the whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/double_dividend_touch.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from bisect import bisect_left  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, prices, results  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "double_dividend_touch.json"
SCAN = HERE / "results" / "double_dividend_rows.json"
LOCK = date(2021, 9, 1)
HOLDS = (21, 63, 126, 252)
INDEXES = ("sp500", "sp400")
READS = ("every row", "too small to tell")
PARTS = ("before_1_september_2021", "from_1_september_2021")


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def main() -> int:
    scan = json.loads(SCAN.read_text(encoding="utf-8"))
    days = [row for row in scan["each"] if row["reads"] in READS]
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    market = calendar.covered(all_days, last_price_day=prices.last_price_day(prices.default_files()))
    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}

    rows = []
    for row in days:
        day = date.fromisoformat(row["ex_day"])
        holds = {index: {hold: [] for hold in HOLDS} for index in INDEXES}
        for index in INDEXES:
            mine = members[index][members[index]["key"] == row["key"]]
            for got in mine.itertuples():
                entry = the_day(got.entry)
                at = bisect_left(market, entry)
                for hold in HOLDS:
                    if at + hold < len(market) and entry < day <= market[at + hold]:
                        holds[index][hold].append(entry)
        rows.append({"symbol": row["symbol"], "key": row["key"], "ex_day": row["ex_day"], "rate": row["rate"], "reads": row["reads"],
                     "the_series_return_across_the_day_is_too_high_by": row["once"], "by_pct": 100.0 * (row["once"] - 1.0),
                     "holds_that_contain_the_day": {index: {str(hold): {PARTS[0]: sum(d < LOCK for d in found), PARTS[1]: sum(d >= LOCK for d in found)}
                                                            for hold, found in holds[index].items()} for index in INDEXES},
                     "months_at_21_trading_days": {index: [str(d) for d in holds[index][21]] for index in INDEXES}})

    def total(reads: tuple) -> dict:
        return {index: {str(hold): {part: sum(row["holds_that_contain_the_day"][index][str(hold)][part] for row in rows if row["reads"] in reads)
                                    for part in PARTS} for hold in HOLDS} for index in INDEXES}

    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "a count from days alone; no return is read; nothing is fixed",
           "symbol_days": {reads: sum(row["reads"] == reads for row in rows) for reads in READS},
           "holds_that_contain_a_day_carried_for_every_row": total(("every row",)),
           "holds_that_contain_a_day_too_small_to_tell": total(("too small to tell",)), "each": rows}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"symbol-days: {out['symbol_days']}")
    print(f"HOLDS, every row: {json.dumps(out['holds_that_contain_a_day_carried_for_every_row'])}")
    print(f"HOLDS, too small to tell: {json.dumps(out['holds_that_contain_a_day_too_small_to_tell'])}")
    for row in rows:
        held = {index: [sum(row["holds_that_contain_the_day"][index][str(hold)].values()) for hold in HOLDS] for index in INDEXES}
        if any(sum(found) for found in held.values()):
            print(f"   {row['symbol']:5s} {row['ex_day']} {row['reads']:17s} too high by {row['by_pct']:.2f}% | holds 21/63/126/252 {held} | 21-day months "
                  f"{row['months_at_21_trading_days']}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
