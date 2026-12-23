"""Adds the eight spin-off days whose closes were pulled on 12 Dec 2026 to
spin_offs_in_no_list.csv, each ruled "spin-off factor", from
results/seven_first_closes.json (3 new listings) and
results/seven_closes_on_the_day.json (5 companies that already trade).
(the owner, 10 Dec 2026, of a spin-off no list holds: "the engine's factor goes
into both series, and the step in Alpaca's own adjusted series is taken
out"; 8 Dec, of a company that already trades: "its close on the
distribution day times the cited shares per parent share"; 12 Dec: "The nine
Alpaca calls: go.") Run only AFTER the fix is recorded with what it touches
(research/CHANGELOG.md, 12 Dec 2026, "THE FIX OF THE EIGHT DAYS").

Nothing is measured here: each row's step is the one the pull's result holds
for the fully adjusted file on the day, to six places. An event with no
engine's factor in its result, with a step in the split-adjusted file, or
with a cash dividend of the parent on the day, STOPS the script: such a day
is not a row of this kind. A day already in the table STOPS it too: the rows
are added once. The two results must hold 3 and 5 events.

No price is read, no return, no score. No call.

    python research/workstreams/phase-1/eight_days_table_rows.py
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
RESULTS = ((HERE / "results" / "seven_first_closes.json", 3, "a new listing", "spin_off_terms_seven_new.csv"),
           (HERE / "results" / "seven_closes_on_the_day.json", 5, "a company that already trades", "spin_off_terms_seven_trading.csv"))
TABLE = HERE / "spin_offs_in_no_list.csv"


def main() -> int:
    with open(TABLE, encoding="utf-8", newline="") as handle:
        there = {(row["key"], row["day"]) for row in csv.DictReader(handle)}
    rows, problems = [], []
    for path, expected, kind, terms in RESULTS:
        events = json.loads(path.read_text(encoding="utf-8"))["each"]
        if len(events) != expected:
            problems.append(f"{path.name}: {len(events)} events, not {expected}")
        for event in events:
            where = f"{event['key']} {event['day']}"
            if event.get("the_engines_spin_off_factor") is None:
                problems.append(f"{where}: no engine's factor")
                continue
            if abs(event["the_series"]["split_adjusted_step"] - 1.0) > 5e-5:
                problems.append(f"{where}: the split-adjusted file carries a step")
            if event["a_cash_dividend_of_the_parent_on_the_day"]:
                problems.append(f"{where}: a cash dividend of the parent goes ex on the day")
            if (event["key"], event["day"]) in there:
                problems.append(f"{where}: already in the table")
            company = event.get("new_company") or event["company"]
            rate = event.get("rate_in_the_filing") or event["rate_in_the_table"]
            close = ("first close" if kind == "a new listing" else "close on the day") + f" pulled on 12 Dec 2026 (results/{path.name})"
            approximate = "; the rate is written 'approximately' in the filing" if event.get("rate_is_approximate") else ""
            rows.append([event["key"], event["day"], event["symbol"], "spin-off factor", f"{event['the_series']['fully_adjusted_step']:.6f}",
                         f"spin-off ({company}, {event['symbol']}; {rate} of a share a share{approximate}; {kind}); in no list of the price "
                         "files: the split-adjusted file carries no factor on the day and the fully adjusted file carries Alpaca's own step. "
                         "the owner 10 Dec 2026: the engine's factor goes into both series and the step in Alpaca's own adjusted series is taken "
                         f"out; 12 Dec 2026: his go for the nine calls. Terms cited in {terms}; {close}"])
    if problems:
        print(f"STOP: {problems}. Nothing written.")
        return 2
    with open(TABLE, "a", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerows(sorted(rows, key=lambda row: (row[1], row[0])))
    print(f"added {len(rows)} rows to {TABLE.name}: {[(row[0], row[1], row[2]) for row in sorted(rows, key=lambda row: (row[1], row[0]))]}")
    guard.assert_scratch(paths.scratch_db())
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
