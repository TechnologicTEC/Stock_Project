"""Gate P1-G2, the half that waited for the lock: the S&P 400's Phase 0
baseline on all 60 months. Run exactly as registered
(research/registry/phase-1.yaml, P1-G2, the addition of 5 Dec 2026, the owner's):
"After WS00-H2016's result is recorded, the 60-month figure, +0.0226 (t
1.66), is reproduced as written above, and both are reported." Written and
committed before it is run.

WHY NOW. On 8 Dec 2026 the gate was run on the months that could be read:
Phase 0's S&P 400 panel holds 60 months, the first entered on 2 August 2021
(584 rows), and no return dated before 1 September 2021 could be read until
WS00-H2016's result was recorded. That result was recorded on 10 Dec 2026
and the lock is lifted (research/RULES.md). The lock is still ASKED here for
every entry day, purpose "existing_score": if it refuses, the script stops.

WHAT IS COMPUTED, as gate_checks.g2 computes it (its own lines, with the
drop of the rows entered before 1 September 2021 left out): from Phase 0's
saved monthly panel of the S&P 400 (research/data/panels/phase0/), the
four-factor composite on true members, the corrected market cap, total
return, 21 trading days; the per-date rank IC and its summary by the lab's
statistics (research.lab.stats).

MUST MATCH, to the report's rounding (IC to 4 decimal places, t to 2):
+0.0226 (t 1.66) on 60 months. Given beside it: the same panel on the 59
months entered from 1 September 2021, which must still be +0.0200 (t 1.47),
the figure the gate passed on. NOTHING ELSE of the gate is run again: the
S&P 500 half read all its 60 months on 8 Dec.

A check of the tool on a saved panel of the existing score: no new figure of
any signal. No call: the whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/p1g2_sp400_60_months.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import engine_pin, locks, results, stats  # noqa: E402
from research.lab0 import rebuild  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "p1g2_sp400_60_months.json"
INDEX, STEP = "sp400", 21
MUST_MATCH = {"mean_ic": 0.0226, "t": 1.66, "months": 60}
ON_59_MONTHS = {"mean_ic": 0.0200, "t": 1.47, "months": 59}


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def figure(panel: pd.DataFrame) -> tuple[dict, dict, int]:
    points = panel[panel["in_D"] & (panel["status"] == rebuild.SCORED) & panel["fwd_21d_total"].notna()]
    frame = pd.DataFrame({"date": points["date"], "key": points["key"], "value": points["score_corrected"], "ret": points["fwd_21d_total"]})
    summary = stats.summarise(stats.ic_by_date(frame), step=STEP, horizon=STEP)
    return {"mean_ic": round(summary["mean"], 4), "t": round(summary["t"], 2), "months": summary["n_dates"]}, summary, int(len(points))


def main() -> int:
    panel = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{INDEX}.parquet")))
    panel["date"], panel["entry"] = panel["date"].map(the_day), panel["entry"].map(the_day)
    for entry in sorted(set(panel["entry"])):
        locks.check_entry(entry, universe=INDEX, purpose="existing_score")         # before a return of the month is read; refused -> the run stops
    before = panel["entry"] < locks.LOCK_DATE
    every, summary, points = figure(panel)
    later, later_summary, later_points = figure(panel[~before].reset_index(drop=True))
    passes = every == MUST_MATCH and later == ON_59_MONTHS
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring and research/registry/phase-1.yaml (P1-G2, the addition of 5 Dec 2026), "
                                              "both committed before the run",
           "what_this_is": "the S&P 400 half of gate P1-G2 on all 60 months of Phase 0's saved panel, after the lock lifted; a check of the tool",
           "index": INDEX, "rows": int(len(panel)), "rows_entered_before_1_september_2021": int(before.sum()),
           "entry_days_before_1_september_2021": sorted({day.isoformat() for day in panel[before]["entry"]}),
           "on_all_60_months": {"the_labs_figure": every, "unrounded": {"mean_ic": summary["mean"], "t": summary["t"]}, "points": points,
                                "bar_students_t": summary["t_bar"], "clears_the_bar": summary["significant"], "must_match": MUST_MATCH,
                                "passes": every == MUST_MATCH},
           "on_the_59_months_entered_from_1_september_2021": {
               "the_labs_figure": later, "unrounded": {"mean_ic": later_summary["mean"], "t": later_summary["t"]}, "points": later_points,
               "bar_students_t": later_summary["t_bar"], "clears_the_bar": later_summary["significant"], "must_match": ON_59_MONTHS,
               "passes": later == ON_59_MONTHS},
           "passes": passes}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"P1-G2 {INDEX}, all 60 months: {every['mean_ic']:+.4f} (t {every['t']:.2f}) on {every['months']} months, {points} points, bar "
          f"{summary['t_bar']:.2f} | must match {MUST_MATCH['mean_ic']:+.4f} (t {MUST_MATCH['t']:.2f}) on {MUST_MATCH['months']} -> "
          f"{'PASSES' if every == MUST_MATCH else 'DOES NOT PASS'}")
    print(f"   beside it, the 59 months from 1 September 2021: {later['mean_ic']:+.4f} (t {later['t']:.2f}) on {later['months']} months, "
          f"{later_points} points -> {'as on 8 Dec' if later == ON_59_MONTHS else 'NOT as on 8 Dec'} | rows entered before 1 September 2021: "
          f"{out['rows_entered_before_1_september_2021']} ({out['entry_days_before_1_september_2021']})")
    print(f"PASSES: {passes} | wrote {OUT.name}")
    return 0 if passes else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
