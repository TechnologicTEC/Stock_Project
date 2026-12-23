"""WHAT the fix of the dividends listed twice TOUCHES: a count from days alone,
made before the price door is given the table and so before any series is
changed. (the owner, 8 Dec 2026, that night: "Record the fix under WS00-H2016 with
what it touches before any series changes".) Written and committed before it
is run.

THE SYMBOL-DAYS are those of results/double_dividend_check.json: the ones
ruled "take out once" (the fix), and, counted apart, the ones not fixed.

FOR EACH, members only, by the calendar, as double_dividend_touch.py counted
at 6:42pm (the same rule, on the membership tables as they stand):
  HOLDS      member months whose hold of 21, 63, 126 or 252 trading days has
             the ex-day after its entry day and on or before its last day
  MOMENTUM   NOT COUNTED: the engine's momentum reads the split-adjusted
             closes, which carry no dividend and which the fix does not touch
each split at 1 September 2021 by the month's entry day: before it is
WS00-H2016's window, from it the years already measured. Shown with each:
the figure the fix multiplies the closes before the ex-day by, less one: what
the series' return across the day is too high by today.

No price is read here beyond what the check's result holds, and no return.
No call: the whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/double_dividend_touch_fixed.py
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
OUT = HERE / "results" / "double_dividend_touch_fixed.json"
CHECK = HERE / "results" / "double_dividend_check.json"
LOCK = date(2021, 9, 1)
HOLDS = (21, 63, 126, 252)
INDEXES = ("sp500", "sp400")
PARTS = ("before_1_september_2021", "from_1_september_2021")
FIXED = "take out once"


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def main() -> int:
    check = json.loads(CHECK.read_text(encoding="utf-8"))
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    market = calendar.covered(all_days, last_price_day=prices.last_price_day(prices.default_files()))
    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}

    rows = []
    for row in check["each"]:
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
        rows.append({"symbol": row["symbol"], "key": row["key"], "ex_day": row["ex_day"], "rate": row["rate"], "rows": row["rows"],
                     "reads": row["reads"], "fix": row["fix"], "too_high_by_pct": row.get("too_high_by_pct"),
                     "holds_that_contain_the_day": {index: {str(hold): {PARTS[0]: sum(d < LOCK for d in found), PARTS[1]: sum(d >= LOCK for d in found)}
                                                            for hold, found in holds[index].items()} for index in INDEXES},
                     "months_at_21_trading_days": {index: [str(d) for d in holds[index][21]] for index in INDEXES}})

    def total(fixed: bool) -> dict:
        return {index: {str(hold): {part: sum(row["holds_that_contain_the_day"][index][str(hold)][part] for row in rows if (row["fix"] == FIXED) is fixed)
                                    for part in PARTS} for hold in HOLDS} for index in INDEXES}

    at_21 = [row for row in rows if row["fix"] == FIXED and any(row["months_at_21_trading_days"].values())]
    largest = {part: max((row["too_high_by_pct"] for row in at_21
                          if sum(row["holds_that_contain_the_day"][index]["21"][part] for index in INDEXES)), default=None) for part in PARTS}
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "a count from days alone, before the price door is given the table; no return is read",
           "symbol_days": {"fixed": sum(row["fix"] == FIXED for row in rows), "not_fixed": sum(row["fix"] != FIXED for row in rows)},
           "holds_that_contain_a_fixed_day": total(True), "holds_that_contain_a_day_not_fixed": total(False),
           "the_largest_at_21_trading_days_pct": largest,
           "member_holds_at_21_trading_days_moved_by_more_than_1pct": {
               part: sum(row["holds_that_contain_the_day"][index]["21"][part] for row in at_21 for index in INDEXES
                         if row["too_high_by_pct"] > 1.0) for part in PARTS},
           "each": rows}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"symbol-days: {out['symbol_days']}")
    print(f"HOLDS, fixed: {json.dumps(out['holds_that_contain_a_fixed_day'])}")
    print(f"HOLDS, not fixed: {json.dumps(out['holds_that_contain_a_day_not_fixed'])}")
    print(f"the largest at 21 trading days: {largest} | member holds at 21 trading days moved by more than 1%: "
          f"{out['member_holds_at_21_trading_days_moved_by_more_than_1pct']}")
    for row in rows:
        held = {index: [sum(row["holds_that_contain_the_day"][index][str(hold)].values()) for hold in HOLDS] for index in INDEXES}
        if any(sum(found) for found in held.values()):
            high = f"{row['too_high_by_pct']:.2f}%" if row["too_high_by_pct"] is not None else "-"
            print(f"   {row['symbol']:5s} {row['ex_day']} {row['fix']:13s} too high by {high} | holds 21/63/126/252 {held} | 21-day months "
                  f"{row['months_at_21_trading_days']}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
