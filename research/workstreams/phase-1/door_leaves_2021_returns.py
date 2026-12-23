"""Does the price-series door leave every return from September 2021 where it
was? (research/HANDOFF.md of 7 Dec 2026, step 1: "returns from September 2021
must not move".)

Why this is its own check. returns_match_phase0.py judges only PLAIN names (one
stretch, no ruling). A name the door cuts into two stretches ("no return
across") stops being plain there and so stops deciding that check. Here every
name is judged.

THE RULE, written and committed before this script was run.

Every row of Phase 0's monthly panels (research/data/panels/phase0/
panel_M_<index>.parquet) entered on or after 1 September 2021, for every key
that has a ruling which changes its price series (research.lab.prices
.price_changes), is asked of the lab's returns door twice, at 21, 63, 126 and
252 trading days: once with the name's stretches as the door now builds them,
and once with the table of fixes empty (the series as it was before the
door). NO RETURN DATED BEFORE 1 SEPTEMBER 2021 IS COMPUTED: the 584 S&P 400
rows entered on 2 August 2021 are left out and not asked.

  SAME: both have no return and give the same reason; or both have a return
        and the two differ by no more than 0.000001 percentage points.
  PASS: every row is the same.

Keys with no such ruling take the same path through the code either way and
are counted, not asked. If any row differs: STOP and bring the owner what differs.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/door_leaves_2021_returns.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import dataclasses  # noqa: E402
import json  # noqa: E402
import tempfile  # noqa: E402
from datetime import date  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, locks, prices, results, returns  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "door_leaves_2021_returns.json"
SAME = 1e-6                      # percentage points
PURPOSE = "existing_score"


def trading_days() -> list[date]:
    path = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))
    return sorted(date.fromisoformat(json.loads(line)["date"])
                  for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def main() -> int:
    files = prices.default_files()
    with tempfile.TemporaryDirectory() as scratch:
        empty = Path(scratch) / "no_fixes.csv"
        empty.write_text("key,day,list_factor,count_scaling,price_series,why\n", encoding="utf-8")
        without = dataclasses.replace(files, fixes=empty)
        days = calendar.covered(trading_days(), last_price_day=prices.last_price_day(files))
        out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
               "same_within_percentage_points": SAME, "purpose": PURPOSE, "by_index": {}}
        passed = True
        for index in ("sp500", "sp400"):
            panel = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")))
            locked = panel["entry"] < locks.LOCK_DATE
            panel = panel[~locked]
            ruled = {key: prices.price_changes(key, files) for key in sorted(set(panel["key"]))}
            ruled = {key: changes for key, changes in ruled.items() if changes}
            asked = panel[panel["key"].isin(ruled)]
            report = {"rows_left_out_by_the_lock": int(locked.sum()), "names_in_the_panel": int(panel["key"].nunique()),
                      "names_with_a_ruling_that_changes_their_series": {
                          key: [f"{c['day']} {c['kind']}" for c in changes] for key, changes in ruled.items()},
                      "rows_asked": int(len(asked)), "by_horizon": {}}
            with_door = {key: prices.stretches_for(key, files) for key in ruled}
            as_it_was = {key: prices.stretches_for(key, without) for key in ruled}
            for horizon in returns.HORIZONS:
                counts = {"both_none": 0, "same": 0, "differ": 0}
                differing = []
                for key, entry in zip(asked["key"], asked["entry"]):
                    new = returns.forward_return(with_door[key], entry, horizon, days, universe=index, purpose=PURPOSE)
                    old = returns.forward_return(as_it_was[key], entry, horizon, days, universe=index, purpose=PURPOSE)
                    if new["return_pct"] is None and old["return_pct"] is None and new["why"] == old["why"]:
                        counts["both_none"] += 1
                    elif (new["return_pct"] is not None and old["return_pct"] is not None
                          and abs(new["return_pct"] - old["return_pct"]) <= SAME):
                        counts["same"] += 1
                    else:
                        counts["differ"] += 1
                        differing.append({"key": key, "entry": entry.isoformat(), "with_the_door": new["return_pct"],
                                          "as_it_was": old["return_pct"], "the_door_says": new["why"], "it_said": old["why"]})
                passed = passed and not counts["differ"]
                report["by_horizon"][str(horizon)] = {"counts": counts, "rows_that_differ": differing[:50]}
                print(f"{index} {horizon:3d}d | {counts}", flush=True)
            out["by_index"][index] = report
            print(f"{index}: {report['rows_asked']} rows of {len(ruled)} names asked: {sorted(ruled)}")
        out["passes"] = passed
        results.write_new(OUT, out)
        guard.assert_scratch(paths.scratch_db())
    print(f"NO RETURN FROM SEPTEMBER 2021 MOVES: {passed}")
    print(f"wrote {OUT}")
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
