"""How many trading days do two neighbouring 21-trading-day holds share on the
monthly grid? A count from DAYS ONLY: no price, no return, no random number.

WRITTEN AFTER THE STUDY'S COUNTS WERE SEEN, and said. The study of P1-G7's
cause (results/p1g7_cause_study.json, made at commit 4412ff2) counted, for
holds of 63, 126 and 252 trading days, the days two "non-overlapping" holds
share. It did not count them at 21 trading days, the control, because the
script treats a hold of one step as not overlapping. Its control then gave 31
of 400 sticky features on made-up returns, two over the range the gate uses.
A month is entered on its first trading day and held 21 trading days, and a
month can have fewer trading days than that. So this counts what the study
left out. It explains nothing by itself and changes nothing.

WHAT IS COUNTED. For each pair of months next to each other: the trading days
from one entry day to the next (the month's length on the grid), and the days
the earlier hold shares with the later one, max(0, 21 less that length). For
(i) the 31 validation months, the study's own; (ii) every month of the lab's
calendar whose 21-day hold is finished. And for a feature that does not
change, on returns with no memory, the correlation of two neighbouring ICs
that sharing gives: the shared days over 21, averaged over the pairs.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/p1g7_month_overlap_days.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, prices, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from bisect import bisect_left  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402

from research.lab import calendar, engine_pin  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "p1g7_month_overlap_days.json"
HOLD = 21


def count(months: list, days: list[date]) -> dict:
    lengths = [bisect_left(days, later.entry) - bisect_left(days, earlier.entry) for earlier, later in zip(months, months[1:])]
    shared = [max(0, HOLD - length) for length in lengths]
    return {"months": len(months), "first": months[0].label, "last": months[-1].label, "pairs": len(lengths),
            "trading_days_from_one_entry_to_the_next": dict(sorted(Counter(lengths).items())),
            "pairs_that_share_a_day": sum(s > 0 for s in shared), "days_shared": dict(sorted(Counter(shared).items())),
            "mean_days_shared": sum(shared) / len(shared), "mean_share_of_the_hold": sum(shared) / len(shared) / HOLD}


def main() -> int:
    files = prices.default_files()
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))                # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    days = calendar.covered(all_days, last_price_day=prices.last_price_day(files))
    grid = calendar.month_grid(days)
    validation = [month for month in grid if calendar.split_of_month(month.label) == "validation"]
    finished = [month for month in grid if bisect_left(days, month.entry) + HOLD < len(days)]
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring; written after the study's counts were seen",
           "what_this_is": "days only: no price, no return, no random number", "hold_trading_days": HOLD,
           "the_validation_months": count(validation, days), "every_month_of_the_calendar_with_a_finished_hold": count(finished, days)}
    for name in ("the_validation_months", "every_month_of_the_calendar_with_a_finished_hold"):
        got = out[name]
        print(f"{name}: {got['months']} months ({got['first']} to {got['last']}), {got['pairs']} pairs | trading days from one entry to the next "
              f"{got['trading_days_from_one_entry_to_the_next']} | pairs that share a day {got['pairs_that_share_a_day']}, days shared "
              f"{got['days_shared']} | mean {got['mean_days_shared']:.3f} days, {got['mean_share_of_the_hold']:.4f} of the hold", flush=True)
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
