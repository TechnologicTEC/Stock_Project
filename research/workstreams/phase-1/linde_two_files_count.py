"""DOES ANY RETURN CROSS FROM ONE OF LINDE'S TWO PRICE FILES TO THE OTHER OVER
THE EX-DAY OF ITS DIVIDEND LISTED TWICE? A count from days alone. (the owner, 10
Dec 2026: "Linde: correct the rule's words to 'in the file that holds the
ex-day' ... Confirm no return crosses from one of Linde's two price files to
the other over the ex-day. Run it a fifth time.") Written and committed
before it is run, and before the level check is run a fifth time.

WHY. The door takes a repeat of a dividend out of the fully adjusted closes
before the ex-day IN THE FILE THAT HOLDS THE EX-DAY and leaves the closes of
an earlier file as they are (research.lab.prices.stretches_for: each file's
closes sit on their own base). Linde's key has two files: Praxair's, to 30
October 2018, and Linde's, from 31 October 2018; the fixed ex-day is 13 March
2023, in the second. What is asked: that nothing the lab reads runs from a
close in the first file to a close on or after the ex-day.

WHAT IS COUNTED, for EVERY name of dividends_listed_twice.csv with a row ruled
"take out once" whose own bars sit in more than one file (Linde's is the
only one known; the script says so or says otherwise), for each join of two
of its files (J0 the last own day of the earlier file, J1 the first of the
later) and each fixed ex-day E after the join:
  HOLDS      months of the lab's calendar whose hold of 21, 63, 126 or 252
             trading days starts on or before J0 (entry day <= J0) and ends on
             or after E. Every month of the calendar is tried, whether the
             key was a member or not; the member months among them are
             counted apart, by index.
  MOMENTUM   months whose look-back (the engine's own,
             engine.screener.MOMENTUM_LOOKBACK_DAYS, back from the score day)
             holds both a day on or before J0 and the day E.
SHOWN BESIDE: the trading days and the calendar days from J0 to E, against
the longest hold (252 trading days) and the look-back.

"CONFIRMED" means every count is zero. If any is not: STOP, the level check
is not run again, and it goes to the owner.

Days only. No price is read and no return. No call: the whole run is inside
research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/linde_two_files_count.py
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
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from engine import screener  # noqa: E402
from research.lab import calendar, double_dividends, engine_pin, prices, results  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "linde_two_files_count.json"
HOLDS = (21, 63, 126, 252)
INDEXES = ("sp500", "sp400")


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def main() -> int:
    files = prices.default_files()
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    market = calendar.covered(all_days, last_price_day=prices.last_price_day(files))
    look_back = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}
    months = sorted({(row.month, the_day(row.as_of), the_day(row.entry)) for index in INDEXES for row in members[index].itertuples()})
    member_entries = {index: {} for index in INDEXES}
    for index in INDEXES:
        for key, rows in members[index].groupby("key"):
            member_entries[index][key] = {the_day(entry) for entry in rows["entry"]}

    table = double_dividends.read_table(files.dividends_twice)
    fixed_names = sorted(key for key, rows in table.items() if any(row["fix"] for row in rows))
    out_names, total = [], 0
    for key in fixed_names:
        pieces = sorted(((min(own), max(own), piece) for piece, _, own in prices._own_pieces(key, files) if own))
        if len(pieces) < 2:
            continue
        ex_days = sorted(row["day"] for row in table[key] if row["fix"])
        joins = []
        for (_, j0, earlier), (j1, _, later) in zip(pieces, pieces[1:]):
            for ex_day in [day for day in ex_days if day > j0]:
                holds = {}
                for hold in HOLDS:
                    crossing = [(label, entry) for label, _, entry in months
                                if entry <= j0 and bisect_left(market, entry) + hold < len(market) and market[bisect_left(market, entry) + hold] >= ex_day]
                    holds[str(hold)] = {"months_of_the_calendar": len(crossing),
                                        "member_months": {index: sum(entry in member_entries[index].get(key, ()) for _, entry in crossing) for index in INDEXES},
                                        "months": [label for label, _ in crossing]}
                momentum = [(label, entry) for label, as_of, entry in months if as_of >= ex_day and as_of - look_back < j0]
                found = sum(item["months_of_the_calendar"] for item in holds.values()) + len(momentum)
                total += found
                joins.append({"earlier_file": earlier, "its_last_own_day": j0, "later_file": later, "its_first_own_day": j1, "the_fixed_ex_day": ex_day,
                              "trading_days_from_the_join_to_the_ex_day": bisect_left(market, ex_day) - bisect_left(market, j0),
                              "calendar_days_from_the_join_to_the_ex_day": (ex_day - j0).days,
                              "holds_that_start_in_the_earlier_file_and_end_on_or_after_the_ex_day": holds,
                              "momentum_months_whose_look_back_holds_both": {
                                  "months_of_the_calendar": len(momentum),
                                  "member_months": {index: sum(entry in member_entries[index].get(key, ()) for _, entry in momentum) for index in INDEXES},
                                  "months": [label for label, _ in momentum]},
                              "anything_crosses": bool(found)})
        out_names.append({"key": key, "files": [{"file": piece, "first_own_day": first, "last_own_day": last} for first, last, piece in pieces],
                          "fixed_ex_days": ex_days, "joins_before_a_fixed_ex_day": joins})

    confirmed = total == 0
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "a count from days alone; no price and no return is read",
           "fixed_names": len(fixed_names), "fixed_names_with_more_than_one_file": [name["key"] for name in out_names],
           "the_longest_hold_in_trading_days": max(HOLDS), "the_momentum_look_back_in_days": screener.MOMENTUM_LOOKBACK_DAYS,
           "months_of_the_calendar_tried": len(months), "returns_or_look_backs_that_cross_a_join_and_a_fixed_ex_day": total,
           "confirmed_nothing_crosses": confirmed, "each": out_names}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"names with a dividend ruled 'take out once': {len(fixed_names)} | with more than one price file: {[name['key'] for name in out_names]} | "
          f"months of the calendar tried: {len(months)}")
    for name in out_names:
        print(f"   {name['key']}: files {[(f['file'], str(f['first_own_day']), str(f['last_own_day'])) for f in name['files']]} | fixed ex-days "
              f"{[str(day) for day in name['fixed_ex_days']]}")
        for join in name["joins_before_a_fixed_ex_day"]:
            held = {hold: found["months_of_the_calendar"] for hold, found in join["holds_that_start_in_the_earlier_file_and_end_on_or_after_the_ex_day"].items()}
            print(f"      join {join['its_last_own_day']} | {join['its_first_own_day']}, ex-day {join['the_fixed_ex_day']}: "
                  f"{join['trading_days_from_the_join_to_the_ex_day']} trading days and {join['calendar_days_from_the_join_to_the_ex_day']} calendar days apart "
                  f"(the longest hold is {max(HOLDS)} trading days, the look-back {screener.MOMENTUM_LOOKBACK_DAYS} days) | holds that cross both, "
                  f"21/63/126/252: {held} | momentum months whose look-back holds both: "
                  f"{join['momentum_months_whose_look_back_holds_both']['months_of_the_calendar']}")
    print(f"RETURNS OR LOOK-BACKS THAT CROSS A JOIN AND A FIXED EX-DAY: {total} | CONFIRMED THAT NOTHING CROSSES: {confirmed}")
    print(f"wrote {OUT.name}")
    return 0 if confirmed else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
