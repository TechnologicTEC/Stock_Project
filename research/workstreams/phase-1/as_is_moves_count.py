"""WHAT MOVES when the spin-offs whose first close is cited and pulled take the
engine's factor: a count FROM DAYS ALONE, made before any row of the table of
fixes is changed. (the owner, 8 Dec 2026: "One rule: wherever a first close is
cited and pulled, the engine's factor is used. DHR, APD, DOV, FTV (and the
two within 1%) move to it. Count what moves, and record it under WS00-H2016
first.") Written and committed before it is run.

THE ROWS THAT MOVE, 15 (research/CHANGELOG.md, "the 13 closes pulled and
judged"): from "as is" to "spin-off factor", DHR, APD, DOC, CAG, VNO, DOV,
DXC, HON twice, VFC and FTV (results/spin_off_as_is_first_closes.json) and
HPE twice and FMC (results/spin_off_closes_by_rule.json); from "remove" to
"spin-off factor", EBS (the same file). Each must be in the table in the
state named and must have the engine's factor in the file named, or STOP.

WHAT THE MOVE DOES TO A SERIES. A row left "as is" keeps the price files'
own closes. A row with "spin-off factor" has every adjusted close BEFORE the
day multiplied by the listed factor times the engine's factor
(research.lab.split_lists.for_price_series). So for a row that goes from "as
is" the closes before the day are multiplied by THE PRODUCT (the engine's
factor times the listed factor, 1 where the two agree); for EBS, which goes
from "remove" (the listed factor already taken out), by the engine's factor
itself. Closes on and after the day do not change. So a figure moves only if
it is read ACROSS the day.

WHAT IS COUNTED, for each row and in all, members only, by the calendar:
  HOLDS      member months whose hold of 21, 63, 126 or 252 trading days has
             the day after its entry day and on or before its last day
  MOMENTUM   member months whose twelve-month momentum looks back over the
             day (the engine's own look-back,
             engine.screener.MOMENTUM_LOOKBACK_DAYS)
each split at 1 September 2021 by the month's entry day: before it is
WS00-H2016's window, from it the years already measured.
The functions are those of split_list_touch.py (7 Dec), on the membership
tables as they stand today.

No price is read and no return. No call: the whole run is inside
research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/as_is_moves_count.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
from bisect import bisect_left  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from engine import screener  # noqa: E402
from research.lab import calendar, engine_pin, prices, results  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "as_is_moves_count.json"
FIXES = HERE / "split_list_fixes.csv"
AS_IS = HERE / "results" / "spin_off_as_is_first_closes.json"
BY_RULE = HERE / "results" / "spin_off_closes_by_rule.json"
LOCK = date(2021, 9, 1)
HOLDS = (21, 63, 126, 252)
INDEXES = ("sp500", "sp400")
# (key, day, the state the table must show now, the file its engine's factor is in)
MOVES = (
    ("DHR", "2016-07-05", "as is", AS_IS), ("APD", "2016-10-03", "as is", AS_IS), ("DOC", "2016-11-01", "as is", AS_IS),
    ("CAG", "2016-11-10", "as is", AS_IS), ("VNO", "2017-07-18", "as is", AS_IS), ("DOV", "2018-05-09", "as is", AS_IS),
    ("DXC", "2018-06-01", "as is", AS_IS), ("HON", "2018-10-01", "as is", AS_IS), ("HON", "2018-10-29", "as is", AS_IS),
    ("VFC", "2019-05-23", "as is", AS_IS), ("FTV", "2020-10-09", "as is", AS_IS),
    ("HPE", "2017-04-03", "as is", BY_RULE), ("HPE", "2017-09-01", "as is", BY_RULE), ("FMC", "2019-03-04", "as is", BY_RULE),
    ("EBS", "2016-08-01", "remove", BY_RULE),
)
# The result files the engine's factors are read from. Named apart on the night of 8 Dec 2026, after this
# script's one run, so that as_is_moves_count_night.py can count seven more rows with the same functions.
FACTOR_FILES = (AS_IS, BY_RULE)


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def split_by_lock(days: list[date]) -> dict:
    return {"before_1_september_2021": sum(day < LOCK for day in days), "from_1_september_2021": sum(day >= LOCK for day in days)}


def main() -> int:
    with open(FIXES, encoding="utf-8", newline="") as handle:
        fixes = {(row["key"], row["day"]): row for row in csv.DictReader(handle)}
    factors = {}
    for path in FACTOR_FILES:
        for event in json.loads(path.read_text(encoding="utf-8"))["each"]:
            if event.get("the_engines_spin_off_factor") is not None:
                factors[(path, event["key"], event["day"])] = float(event["the_engines_spin_off_factor"])
    wrong = [(key, day) for key, day, state, path in MOVES
             if (key, day) not in fixes or fixes[(key, day)]["price_series"] != state or (path, key, day) not in factors]
    if wrong:
        print(f"STOP: not in the table in the state named, or with no engine's factor: {wrong}. Nothing is counted.")
        return 2

    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    market = calendar.covered(all_days, last_price_day=prices.last_price_day(prices.default_files()))
    look_back = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}

    rows = []
    for key, text, state, path in MOVES:
        day = date.fromisoformat(text)
        engine, listed = factors[(path, key, text)], float(fixes[(key, text)]["list_factor"])
        multiplier = engine * listed if state == "as is" else engine          # what the closes before the day are multiplied by, beyond today's
        holds = {index: {hold: [] for hold in HOLDS} for index in INDEXES}
        momentum, member_months = {index: [] for index in INDEXES}, {index: 0 for index in INDEXES}
        for index in INDEXES:
            mine = members[index][members[index]["key"] == key]
            member_months[index] = int(len(mine))
            for got in mine.itertuples():
                as_of, entry = the_day(got.as_of), the_day(got.entry)
                if as_of - look_back < day <= as_of:
                    momentum[index].append(entry)
                at = bisect_left(market, entry)
                for hold in HOLDS:
                    if at + hold < len(market) and entry < day <= market[at + hold]:
                        holds[index][hold].append(entry)
        rows.append({"key": key, "day": text, "from": state, "to": "spin-off factor", "what": fixes[(key, text)]["why"],
                     "the_engines_factor": engine, "list_factor": listed,
                     "closes_before_the_day_are_multiplied_by": multiplier, "by_pct": 100.0 * (multiplier - 1.0),
                     "member_months_of_the_key": member_months,
                     "holds_that_contain_the_day": {index: {str(hold): split_by_lock(found) for hold, found in holds[index].items()} for index in INDEXES},
                     "holds_that_contain_the_day_months": {index: {str(hold): [str(d) for d in found] for hold, found in holds[index].items()} for index in INDEXES},
                     "momentum_months_that_look_back_over_the_day": {index: split_by_lock(momentum[index]) for index in INDEXES},
                     "momentum_months_from_september_2021": {index: [str(d) for d in momentum[index] if d >= LOCK] for index in INDEXES}})

    parts = ("before_1_september_2021", "from_1_september_2021")
    totals = {"holds": {index: {str(hold): {part: sum(row["holds_that_contain_the_day"][index][str(hold)][part] for row in rows) for part in parts}
                                for hold in HOLDS} for index in INDEXES},
              "momentum_months": {index: {part: sum(row["momentum_months_that_look_back_over_the_day"][index][part] for row in rows) for part in parts}
                                  for index in INDEXES}}
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "a count from days alone, before any row of the table of fixes is changed; no price and no return is read",
                            "rows_that_move": len(rows), "the_momentum_look_back_in_days": screener.MOMENTUM_LOOKBACK_DAYS,
                            "totals": totals, "each": rows}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"rows that move: {len(rows)} | the momentum look-back: {screener.MOMENTUM_LOOKBACK_DAYS} days")
    print(f"TOTALS: {json.dumps(totals)}")
    for row in rows:
        held = {index: [row["holds_that_contain_the_day"][index][str(hold)]["before_1_september_2021"] for hold in HOLDS] for index in INDEXES}
        later = {index: [row["holds_that_contain_the_day"][index][str(hold)]["from_1_september_2021"] for hold in HOLDS] for index in INDEXES}
        print(f"   {row['key']:5s} {row['day']} {row['from']:6s} -> spin-off factor | closes before the day x {row['closes_before_the_day_are_multiplied_by']:.4f} "
              f"({row['by_pct']:+.2f}%) | member months {row['member_months_of_the_key']} | holds 21/63/126/252 before Sep 2021 {held}, from it {later} | "
              f"momentum months {row['momentum_months_that_look_back_over_the_day']}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
