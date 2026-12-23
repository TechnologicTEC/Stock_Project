"""HOW MANY ROWS of the returns tables of gates P1-G7 and P1-G8 the dividend fix
changes: a count from days alone. Written and committed before it is run.

WHY. The calibration (P1-G7, its second run, the measurement on the real
returns) and the placebo gate (P1-G8) read their returns through the lab's
door on 8 Dec 2026, BEFORE the dividends Alpaca's list holds twice were taken
out once that night. research/RULES.md (7 Dec): "When a ruling changes a
table, every figure measured on it before is out of date until it is measured
again." A gate runs once as registered and is NOT run again here: this says
how much of what they read has changed, for the owner.

WHAT IS COUNTED, in the gates' own setting (gate_checks.World: the S&P 500,
the validation months, the boundary rule of research.lab.calendar.place), at
21, 63 and 126 trading days: the member rows of the months that count whose
hold has a FIXED ex-day of the row's key after its entry day and on or before
its last day (the table dividends_listed_twice.csv, the rows ruled "take out
once"). With each: the figure the fix divides one plus the return by.

No price is read and no return. No call: the whole run is inside
research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/gate_returns_touched_by_the_dividend_fix.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gate_checks as gates  # noqa: E402  (starts on the scratch database; its World is the gates' own setting)

import json  # noqa: E402

from research.lab import calendar, double_dividends, engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "gate_returns_touched_by_the_dividend_fix.json"
CHECK = HERE / "results" / "double_dividend_check.json"
HOLDS = (21, 63, 126)


def main() -> int:
    world = gates.World()
    fixed = {key: [row for row in rows if row["fix"]] for key, rows in double_dividends.read_table(world.files.dividends_twice).items()}
    by_how_much = {(row["key"], row["ex_day"]): row.get("the_multiplier") for row in json.loads(CHECK.read_text(encoding="utf-8"))["each"]}
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "a count from days alone; no return is read; no gate is run again",
           "setting": "the S&P 500, the validation months, the boundary rule", "by_hold": {}}
    for hold in HOLDS:
        rows, touched = 0, []
        for month in world.validation:
            placed = calendar.place(month, hold, world.days)
            if not placed["split"]:
                continue
            for key in world.members[month.label]:
                rows += 1
                for fix in fixed.get(key, []):
                    if month.entry < fix["day"] <= placed["exit"]:
                        touched.append({"month": month.label, "key": key, "ex_day": fix["day"].isoformat(),
                                        "one_plus_the_return_is_divided_by": by_how_much.get((key, fix["day"].isoformat()))})
        largest = max((row["one_plus_the_return_is_divided_by"] or 1.0 for row in touched), default=None)
        out["by_hold"][hold] = {"rows_of_the_table": rows, "rows_the_fix_changes": len({(row["month"], row["key"]) for row in touched}),
                                "the_largest_divisor": largest, "each": touched}
        print(f"{hold} trading days: rows {rows} | rows the fix changes {out['by_hold'][hold]['rows_the_fix_changes']} | the largest divisor {largest} | "
              f"{sorted({(row['key'], row['month']) for row in touched})}")
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
