"""(b) The 22 spin-offs of 2021-26: WHAT EACH DAY TOUCHES, counted from days
alone, and the step each of the two files carries on the day. For the owner's
materiality rule: it says which of the 22 reach a member month, in which
split, before any call is made for them. Written and committed before it is
run. NOTHING IS FIXED: no table and no series is changed.

THE DAYS are the 22 rows of big_steps_read.csv (8 Dec 2026: each read in the
company's own filing as a business handed out to the holders).

FOR EACH DAY, from the lab's own files:
  THE STEPS  what the fully adjusted file and the split-adjusted file each
             carry on the day (research.lab.prices.series_step: the close as
             traded over the adjusted close, the day before against the
             day). A level, not a return. Where the split-adjusted file
             carries no step, the closes momentum reads fall on the day by
             what was handed out.
  A cash dividend of the parent listed with that ex-day, if any.
  IN THE TERMS TABLE or not (spin_off_terms_big_steps.csv).

WHAT IS COUNTED, members only, by the calendar (the rule of
no_list_moves_count.py, 10 Dec):
  MOMENTUM   member months whose twelve-month momentum looks back over the
             day (the engine's own look-back)
  HOLDS      member months whose hold of 21, 63, 126 or 252 trading days has
             the day after its entry day and on or before its last day
each split into discovery (entered to October 2021), validation (to May
2024) and lockbox by the month.

No return is read and no score. No call: the whole run is inside
research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/big_steps_months_touched.py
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
OUT = HERE / "results" / "big_steps_months_touched.json"
READ = HERE / "big_steps_read.csv"
TERMS = HERE / "spin_off_terms_big_steps.csv"
DIVIDENDS = "cash_dividends_2016-01-01_to_2026-11-30.json"
HOLDS = (21, 63, 126, 252)
INDEXES = ("sp500", "sp400")
SPLITS = ("discovery", "validation", "lockbox")
DISCOVERY_TO, VALIDATION_TO = "2021-10", "2024-05"
EVENTS = 22


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def by_split(months: list[str]) -> dict:
    return {"discovery": sum(month <= DISCOVERY_TO for month in months),
            "validation": sum(DISCOVERY_TO < month <= VALIDATION_TO for month in months),
            "lockbox": sum(month > VALIDATION_TO for month in months)}


def main() -> int:
    with open(READ, encoding="utf-8", newline="") as handle:
        events = [(row["key"], row["day"]) for row in csv.DictReader(handle)]
    with open(TERMS, encoding="utf-8", newline="") as handle:
        cited = {(row["key"], row["day"]) for row in csv.DictReader(handle)}
    if len(events) != EVENTS:
        print(f"STOP: {READ.name} holds {len(events)} rows, not {EVENTS}. Nothing is counted.")
        return 2
    files = prices.default_files()
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    market = calendar.covered(all_days, last_price_day=prices.last_price_day(files))
    look_back = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}
    listed = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", DIVIDENDS)).read_text(encoding="utf-8"))["rows"]

    rows = []
    for key, text in sorted(events, key=lambda pair: (pair[1], pair[0])):
        day = date.fromisoformat(text)
        step = prices.series_step(key, day, files)
        momentum, holds = [], {hold: [] for hold in HOLDS}
        for index in INDEXES:
            mine = members[index][members[index]["key"] == key]
            for got in mine.itertuples():
                as_of, entry = the_day(got.as_of), the_day(got.entry)
                if as_of - look_back < day <= as_of:
                    momentum.append((index, str(got.month)))
                at = bisect_left(market, entry)
                for hold in HOLDS:
                    if at + hold < len(market) and entry < day <= market[at + hold]:
                        holds[hold].append((index, str(got.month)))
        rows.append({"key": key, "day": text, "in_the_terms_table": (key, text) in cited,
                     "the_step_the_fully_adjusted_file_carries": step["fully_adjusted_step"] if step else None,
                     "the_step_the_split_adjusted_file_carries": step["split_adjusted_step"] if step else None,
                     "a_cash_dividend_of_the_parent_with_that_ex_day": [float(row["rate"]) for row in listed
                                                                        if row["symbol"] == key and str(row["ex_date"])[:10] == text],
                     "momentum_months": by_split([month for _, month in momentum]), "momentum_months_by_index": {
                         index: sum(found == index for found, _ in momentum) for index in INDEXES},
                     "holds": {str(hold): by_split([month for _, month in found]) for hold, found in holds.items()},
                     "the_momentum_months": [f"{index} {month}" for index, month in momentum]})

    def total(rows: list[dict], name: str) -> dict:
        return {split: sum(row[name][split] for row in rows) for split in SPLITS}

    groups = {"in_the_terms_table": [row for row in rows if row["in_the_terms_table"]], "not_in_it": [row for row in rows if not row["in_the_terms_table"]]}
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "a count from days and two levels a day; no return, no score; nothing is fixed",
           "events": len(rows),
           "days_where_the_split_adjusted_file_carries_no_step": sum(row["the_step_the_split_adjusted_file_carries"] is not None
                                                                     and abs(row["the_step_the_split_adjusted_file_carries"] - 1.0) <= 5e-5 for row in rows),
           "momentum_months": {name: total(found, "momentum_months") for name, found in groups.items()},
           "holds_at_21_trading_days": {name: {split: sum(row["holds"]["21"][split] for row in found) for split in SPLITS} for name, found in groups.items()},
           "each": rows}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for row in rows:
        full, split = row["the_step_the_fully_adjusted_file_carries"], row["the_step_the_split_adjusted_file_carries"]
        print(f"   {row['key']:5s} {row['day']} {'cited' if row['in_the_terms_table'] else 'NOT  '} | fully adjusted step "
              f"{full if full is None else round(full, 4)} | split-adjusted step {split if split is None else round(split, 4)} | "
              f"momentum months {row['momentum_months']} | holds at 21 days {row['holds']['21']}")
    print(f"split-adjusted file carries no step on {out['days_where_the_split_adjusted_file_carries_no_step']} of {len(rows)} days | "
          f"momentum months: {out['momentum_months']} | holds at 21 days: {out['holds_at_21_trading_days']}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
