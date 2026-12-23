"""(b) Adds the 15 spin-offs of 2021-26 to spin_offs_in_no_list.csv, each
ruled "spin-off factor", from results/big_steps_first_closes.json. (the owner, 10
Dec 2026, of a spin-off no list holds: "the engine's factor goes into both
series, and the step in Alpaca's own adjusted series is taken out"; 11 Dec:
"(b): carry on as ordered".) Run only AFTER the fix is recorded with what it
touches (research/CHANGELOG.md, 11 Dec 2026, "THE FIX OF THE 15 DAYS").

Nothing is measured here: each row's step is the one the pull's result holds
for the fully adjusted file on the day, to six places. An event with no
engine's factor in the result, with a step in the split-adjusted file, or
with a cash dividend of the parent on the day, STOPS the script: such a day
is not a row of this kind. A day already in the table STOPS it too: the rows
are added once.

No price is read, no return, no score. No call.

    python research/workstreams/phase-1/big_steps_table_rows.py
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

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "big_steps_first_closes.json"
TABLE = HERE / "spin_offs_in_no_list.csv"
EVENTS = 15


def main() -> int:
    events = json.loads(RESULT.read_text(encoding="utf-8"))["each"]
    with open(TABLE, encoding="utf-8", newline="") as handle:
        there = {(row["key"], row["day"]) for row in csv.DictReader(handle)}
    problems = []
    for event in events:
        if event.get("the_engines_spin_off_factor") is None:
            problems.append(f"{event['key']} {event['day']}: no engine's factor")
        if abs(event["the_series"]["split_adjusted_step"] - 1.0) > 5e-5:
            problems.append(f"{event['key']} {event['day']}: the split-adjusted file carries a step")
        if event["a_cash_dividend_of_the_parent_on_the_day"]:
            problems.append(f"{event['key']} {event['day']}: a cash dividend of the parent goes ex on the day")
        if (event["key"], event["day"]) in there:
            problems.append(f"{event['key']} {event['day']}: already in the table")
    if len(events) != EVENTS or problems:
        print(f"STOP: {len(events)} events, {problems}. Nothing written.")
        return 2
    with open(TABLE, "a", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        for event in events:
            rate = event["rate_in_the_filing"]
            terms = "one share a share" if rate == "1" else f"{rate} of a share a share"
            writer.writerow([event["key"], event["day"], event["symbol"], "spin-off factor", f"{event['the_series']['fully_adjusted_step']:.6f}",
                             f"spin-off ({event['new_company']}, {event['symbol']}; {terms}); in no list of the price files: the split-adjusted "
                             "file carries no factor on the day and the fully adjusted file carries Alpaca's own step. The owner 10 Dec 2026: the "
                             "engine's factor goes into both series and the step in Alpaca's own adjusted series is taken out; 11 Dec 2026: (b) "
                             "carried on as ordered. Terms and symbol cited in spin_off_terms_big_steps.csv; first close pulled on 11 Dec 2026 "
                             "(results/big_steps_first_closes.json)"])
    print(f"added {len(events)} rows to {TABLE.name}")
    guard.assert_scratch(paths.scratch_db())
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
