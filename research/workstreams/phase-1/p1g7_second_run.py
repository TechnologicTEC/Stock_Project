"""Gate P1-G7, the calibration on random features: THE SECOND RUN, with the
remedy for long holds (the owner, 8 Dec 2026: "Then the second calibration run: a
new seed and the range 12 to 29, written down before any number is drawn, its
own script, plain and sticky noise at 21, 63 and 126 days. If it does not
pass, STOP."). Written and committed before it is run.

REGISTERED FIRST: research/registry/phase-1.yaml,
second_calibration_run_of_p1_g7 and decisions_added_8_dec_2026_afternoon, and
research/CHANGELOG.md ("a fresh session, 1:50pm"), all committed before this
was written. Before this run the control at 21 trading days on 4,000
features of each kind was made and passed (results/p1g7_control_21_days.json).

THE GATE'S OWN SETTING. 400 random features on the S&P 500, the lab's
membership, the validation months that pass the boundary rule, the real total
returns through the lab's one door, purpose "new_feature", the months ruled
to have no return. The returns tables must be the ones already measured on:
at 21 and 63 trading days the gate's own (results/gate_checks.json), at 126
the study's (results/p1g7_cause_study.json): the months counted, the rows and
the rows with a return. If one is not, STOP: nothing is measured.

THE SEED IS 8122026. One draw, in the calibration's own order
(research.lab.calibration.draw): PLAIN, a fresh number for every name every
month; STICKY, one number a name, held all period.

SIX COUNTS of the 400 features that clear the bar, each to be inside 12 to 29:
  plain and sticky at 21 trading days, by the ordinary t on every month
    against the exact Student's t at the dates less one
    (research.lab.calibration.summaries);
  plain and sticky at 63 trading days, and plain and sticky at 126, by THE
    REMEDY (research.lab.calibration.non_overlapping): the ordinary t on the
    FIXED OFFSET, November 2021 and every 3rd or 6th calendar month after it,
    against the exact Student's t at those dates less one.

THE TIE, as in P1-G7: feature 0 of each kind through the whole harness
(research.lab.harness.evaluate) gives the direct path's figures at each of
the three holds, within 1e-12: the dates, the mean IC, the t and the bar (at
63 and 126 trading days those of the fixed offset). The harness's report
leaves the fixed offset's verdict blank until it is switched on, so the tie
compares figures and checks that the verdict is blank.

PASS: the tie holds and every one of the six counts is inside 12 to 29.
Otherwise it DOES NOT PASS and the work stops for the owner: no rule, bar, offset
or range is changed and nothing is drawn again.

SHOWN BESIDE, with no pass mark: the count at each other offset, against the
exact Student's t at that offset's dates less one (the report itself holds no
bar against them); the counts by the platform's t and by the Newey-West t on
every month; the spread of each t over the 400, with what a Student's t has
by itself at those degrees of freedom (the root of df / (df - 2)); how many
trading days two neighbouring holds of the fixed offset share.

WRITTEN BEFORE THE RUN (the registry holds the same): if every bar is honest
and the six counts were independent, all six land inside on 79% of seeds.
They are not independent: all 800 features share one history of real
returns. In the study (seed 63126252) the fixed offset's counts on the real
returns were 26 and 10 at 63 trading days and 27 and 23 at 126.

No call of any kind: the whole run is inside research.lab.pull.no_network().
One result file, results/p1g7_second_run.json, never written over.

--smoke: a run of the same path that SHOWS AND WRITES NO FIGURE, to find a
fault in the script before the one draw is made: 3 features from the seed 1
(not this run's), the tie included.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/p1g7_second_run.py [--smoke]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gate_checks as gates  # noqa: E402  (starts on the scratch database and names the price source; its World is the gate's)
import p1g7_cause_study as study  # noqa: E402  (shared_days, and the way a result is made plain)

import json  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

from research.lab import calibration, engine_pin, harness, paths, pull, results, stats  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "p1g7_second_run.json"
GATES = HERE / "results" / "gate_checks.json"
STUDY = HERE / "results" / "p1g7_cause_study.json"
SEED = 8122026                  # registry phase-1.yaml, second_calibration_run_of_p1_g7: written there before any number was drawn
N_FEATURES = 400
ACCEPTED = (12, 29)             # of the 400, both ends included
STEP = 21
HOLDS = (21, 63, 126)
TIE_WITHIN = 1e-12
say = gates.say


def spread(ts: list) -> float | None:
    have = [t for t in ts if t is not None]
    return float(np.std(have, ddof=1)) if len(have) > 1 else None


def students_own_spread(df: float) -> float | None:
    """The spread a Student's t has by itself: the root of df / (df - 2). None at 2 degrees of freedom or fewer."""
    return math.sqrt(df / (df - 2.0)) if df > 2 else None


def gap(a, b) -> float | None:
    return None if a is None or b is None else abs(a - b)


def main() -> int:
    started = time.time()
    run = engine_pin.require_pin()
    world = gates.World()
    labels = [month.label for month in world.validation]
    first_month = labels[0]
    say(f"the calendar: {world.days[0]} to {world.days[-1]}; validation months {labels[0]} to {labels[-1]} ({len(labels)})")

    # the returns tables, and the check that they are the ones already measured on
    known = {**{int(hold): found for hold, found in json.loads(STUDY.read_text(encoding="utf-8"))["months_by_hold"].items()},
             **{int(hold): found for hold, found in json.loads(GATES.read_text(encoding="utf-8"))["gates"]["P1-G7"]["months_by_hold"].items()}}
    tables, months_by_hold = {}, {}
    for hold in HOLDS:
        table, dropped = calibration.returns_table(world.members, world.validation, world.days, hold, world.load_name, universe="sp500",
                                                   purpose="new_feature", no_return=world.no_return)
        tables[hold] = table
        counted = sorted(set(table["month"]))
        mine = {"counted": len(counted), "first": counted[0], "last": counted[-1], "dropped": dropped, "rows": int(len(table)),
                "rows_with_a_return": int(table["ret"].notna().sum())}
        if hold != STEP:
            every = hold // STEP
            fixed = [month for month in world.validation if month.label in counted
                     and (stats._month_number(month.entry.year, month.entry.month) - stats._month_number(int(first_month[:4]), int(first_month[5:7]))) % every == 0]
            mine["the_fixed_offsets_months"] = [month.label for month in fixed]
            shared = study.shared_days(world, [month for month in world.validation if month.label in counted], hold)
            mine["neighbouring_holds_of_the_fixed_offset_that_share_a_day"] = [pair for pair in shared["each_that_shares"] if pair["offset"] == 0]
        months_by_hold[hold] = mine
        say(f"   {hold} trading days: {mine['counted']} months ({counted[0]} to {counted[-1]}), dropped {dropped}, rows {mine['rows']}, "
            f"with a return {mine['rows_with_a_return']}" + (f" | the fixed offset: {mine['the_fixed_offsets_months']}" if hold != STEP else ""))
        theirs = known[hold]
        if (mine["counted"], mine["rows"], mine["rows_with_a_return"]) != (theirs["counted"], theirs["rows"], theirs["rows_with_a_return"]):
            say(f"STOP: at {hold} trading days the returns table is not the one already measured on: {mine} against {theirs}. Nothing is measured.")
            return 2

    smoke = "--smoke" in sys.argv[1:]
    seed, n_features = (1, 3) if smoke else (SEED, N_FEATURES)
    drawn = calibration.draw(seed, n_features, labels, world.members)
    say(f"one draw from the seed {seed}: {n_features} features x {len(labels)} months x {len(drawn.names)} names"
        + (" (SMOKE: no figure is shown or written)" if smoke else ""))

    judged, detail, direct = {}, {}, {}
    for kind in calibration.KINDS:
        for hold in HOLDS:
            every_month = calibration.summaries(drawn, kind, tables[hold], step=STEP, horizon=hold)
            name = f"{kind}, {hold} trading days"
            if hold == STEP:
                direct[(kind, hold)] = every_month[0]
                df = every_month[0]["n_dates"] - 1
                judged[name] = sum(bool(one["significant"]) for one in every_month)
                detail[name] = {"judged_by": "the ordinary t on every month, against the exact Student's t at the dates less one",
                                "dates": every_month[0]["n_dates"], "bar": every_month[0]["t_bar"], "clear": judged[name],
                                "spread_of_the_t": spread([one["t"] for one in every_month]),
                                "a_students_t_has_by_itself": students_own_spread(df)}
                continue
            apart = calibration.non_overlapping(drawn, kind, tables[hold], first_month=first_month, step=STEP, horizon=hold)
            direct[(kind, hold)] = apart[0]["by_offset"][0]
            offsets = []
            for at in range(apart[0]["every"]):
                each = [one["by_offset"][at] for one in apart]
                dates = {one["n_dates"] for one in each}
                if len(dates) != 1:
                    raise RuntimeError(f"{name}, offset {at}: the features do not have an IC on the same number of dates: {sorted(dates)}")
                n = each[0]["n_dates"]
                bar = stats.students_t_bar(n - 1)
                ts = [one["t"] for one in each]
                offsets.append({"offset": at, "first_month": each[0]["first_month"], "dates": n, "bar_exact_students_t_at_the_dates_less_one": bar,
                                "clear": sum(t is not None and bar is not None and abs(t) > bar for t in ts), "no_t": sum(t is None for t in ts),
                                "spread_of_the_t": spread(ts), "a_students_t_has_by_itself": students_own_spread(n - 1)})
            fixed = [one["by_offset"][0] for one in apart]
            judged[name] = sum(bool(one["significant"]) for one in fixed)
            if judged[name] != offsets[0]["clear"]:
                raise RuntimeError(f"{name}: the fixed offset's verdicts ({judged[name]}) are not its t against its bar ({offsets[0]['clear']})")
            detail[name] = {"judged_by": "the remedy: the ordinary t on the fixed offset, against the exact Student's t at its dates less one",
                            "dates": offsets[0]["dates"], "bar": fixed[0]["t_bar"], "clear": judged[name],
                            "spread_of_the_t": offsets[0]["spread_of_the_t"], "a_students_t_has_by_itself": offsets[0]["a_students_t_has_by_itself"],
                            "each_offset_no_pass_mark_but_the_first": offsets,
                            "every_month_no_pass_mark": {
                                "dates": every_month[0]["n_dates"], "independent_dates": every_month[0]["n_dates_eff"], "bar": every_month[0]["t_bar"],
                                "clear_by_the_platforms_t": sum(bool(one["significant"]) for one in every_month),
                                "clear_by_the_newey_west_t": sum(bool(one["significant_newey_west"]) for one in every_month),
                                "spread_of_the_platforms_t": spread([one["t"] for one in every_month]),
                                "spread_of_the_newey_west_t": spread([one["t_newey_west"] for one in every_month])}}
            if not smoke:
                say(f"   {name}: the fixed offset {judged[name]} of {n_features} ({offsets[0]['dates']} dates, bar {fixed[0]['t_bar']:.3f}) | "
                    f"the other offsets {[item['clear'] for item in offsets[1:]]} | every month: the platform's t "
                    f"{detail[name]['every_month_no_pass_mark']['clear_by_the_platforms_t']}, the Newey-West t "
                    f"{detail[name]['every_month_no_pass_mark']['clear_by_the_newey_west_t']}")
        if not smoke:
            say(f"   {kind}, {STEP} trading days: {judged[f'{kind}, {STEP} trading days']} of {n_features}")

    # THE TIE: feature 0 of each kind through the whole harness
    tie, tie_holds = {}, True
    for kind in calibration.KINDS:
        report = harness.evaluate(calibration.feature(drawn, kind, 0), world.config(world.validation, purpose="new_feature", horizons=HOLDS, run=run))
        for hold in HOLDS:
            mine = direct[(kind, hold)]
            if hold == STEP:
                through = report["by_horizon"][hold]["ic"]
                verdict_as_it_should_be = (through["significant"], through["significant_newey_west"]) == (mine["significant"], mine["significant_newey_west"])
            else:
                block = report["by_horizon"][hold]["ic"]["non_overlapping"]
                through = block["by_offset"][block["fixed_offset"]]
                verdict_as_it_should_be = through["significant"] is None and block.get("calibration") == harness.NOT_CALIBRATED
            gaps = {part: gap(through[part], mine[part]) for part in ("mean", "t", "t_bar")}
            ok = (through["n_dates"] == mine["n_dates"] and all(found is not None and found <= TIE_WITHIN for found in gaps.values())
                  and verdict_as_it_should_be)
            tie[f"{kind}, {hold} trading days"] = {"through_the_harness": {part: through[part] for part in ("n_dates", "mean", "t", "t_bar")},
                                                   "direct": {part: mine[part] for part in ("n_dates", "mean", "t", "t_bar")}, "gaps": gaps,
                                                   "the_harnesss_verdict_is_as_it_should_be": verdict_as_it_should_be, "the_same": ok}
            tie_holds = tie_holds and ok
    say(f"THE TIE (feature 0 of each kind through the whole harness is the direct path's): {'holds' if tie_holds else 'DOES NOT HOLD'}")

    if smoke:
        json.dumps(study.plain({"judged": judged, "detail": detail, "tie": tie, "months": months_by_hold}))     # the result must be writable
        say(f"SMOKE: ran; {len(judged)} counts and the tie in {round((time.time() - started) / 60, 1)} min; nothing shown, nothing written")
        return 0 if tie_holds else 2

    inside = {name: ACCEPTED[0] <= count <= ACCEPTED[1] for name, count in judged.items()}
    passed = tie_holds and len(judged) == 6 and all(inside.values())
    result = {
        "run": run, "rule": "this script's docstring, research/registry/phase-1.yaml (second_calibration_run_of_p1_g7) and "
                            "research/CHANGELOG.md ('a fresh session, 1:50pm'), all committed before the run",
        "what_this_is": "gate P1-G7's second run, with the remedy for long holds; a check of the tool on noise, not a test of a signal",
        "seed": SEED, "features": N_FEATURES, "accepted_range": list(ACCEPTED), "expected": 20, "step": STEP, "holds": list(HOLDS),
        "months": [labels[0], labels[-1]], "n_months": len(labels), "the_windows_first_month": first_month, "names_drawn_for": len(drawn.names),
        "months_by_hold": months_by_hold, "the_returns_tables_are_the_ones_already_measured_on": True,
        "the_tie": {"each": tie, "holds": tie_holds, "within": TIE_WITHIN},
        "the_six_counts": judged, "inside_the_range": inside, "detail": detail,
        "names_the_lab_could_not_load": dict(world.not_loaded), "passes": passed,
        "minutes": round((time.time() - started) / 60, 1),
    }
    results.write_new(OUT, study.plain(result), default=str)
    guard.assert_scratch(paths.scratch_db())
    say(f"the six counts {judged} | inside {ACCEPTED[0]} to {ACCEPTED[1]}: {inside}")
    say(f"{'PASSES' if passed else 'DOES NOT PASS'} | wrote {OUT.name} | {result['minutes']} min")
    return 0 if passed else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
