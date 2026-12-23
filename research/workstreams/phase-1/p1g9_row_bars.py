"""Gate P1-G9: the noise bars of the three new rows, checked on fresh noise.
Run exactly as registered (research/registry/phase-1.yaml,
checks_added_11_dec_2026_night; research/CHANGELOG.md, 11 Dec 2026, "(e) THE
LIST"). Written and committed before it is run. The owner, 11 Dec 2026: "Each row
that gets a verdict gets a calibration check on fresh noise, registered
before it runs, as P1-G8 was."

RUN ONLY IF P1-C4 HAS PASSED (results/p1c4_faster_path.json): the faster
path makes every t here. If it has not, this script stops before anything
is drawn.

THE SETTING. The S&P 500 as the lab has it (gate_checks.World), the months
from January 2016 to May 2024 that pass the boundary rule at 21 trading days
(discovery and validation; no month of the lockbox), the real total returns
through the lab's one door, purpose "new_feature", the months ruled to have
no return; every member of a month takes part.

THE THREE ROWS, each at 21 trading days:
  discovery    a feature's per-date rank ICs on the months the boundary rule
               places in discovery
  validation   the same on the months it places in validation
  incremental  the per-date rank IC of what the two controls do not explain
               of the feature (research.lab.stats.residual), on every month.
               The two controls: the lab's market cap of the member month,
               and feature 0 of the sticky part of the draw from the seed
               [26121109, 99]

THE NOISE BAR of a row: 4,000 sticky noise features in ten blocks of 400,
block c (0 to 9) from the seed [26121109, c], its sticky part; each
feature's t on the row; the |t| that 5% of the 4,000 are beyond
(research.lab.stats.t_that_a_share_are_beyond).

THE FRESH FEATURES. Block 10, the draw from the seed [26121109, 10]: 400
plain and 400 sticky noise features that took no part in a noise bar.

BOTH BARS. A fresh feature is counted for a row when its |t| there is above
the row's exact Student's bar (the two-sided 5% Student's t at the row's
dates less one) AND above the row's noise bar
(research.lab.placebo.clears_both). A feature with no t clears nothing.

SIX COUNTS: plain and sticky for each of the three rows. PASSES when, for
each row, the sticky count is inside 12 to 29 and the plain count is at most
29. Otherwise STOP: no rule, bar or range is changed, nothing is drawn
again, and the three rows keep "no verdict: no noise bar".

Shown beside the counts, with no pass mark: each noise bar with its interval
from ranks; the count that clears the Student's bar alone and the noise bar
alone; the share of the 4,000 beyond the Student's bar; and the same for
the headline on every month of the window.

No call of any kind: the whole run is inside research.lab.pull.no_network().
One result file, results/p1g9_row_bars.json, never written over.

--smoke: a run of the same path that SHOWS AND WRITES NO FIGURE, to find a
fault in the script before the one draw is made: 2 blocks of 3 noise
features and 3 fresh ones of each kind from the seed 1 (not this run's), on
the last 12 months of discovery and the first 6 of validation.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/p1g9_row_bars.py [--smoke]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import p1c4_faster_path as faster  # noqa: E402  (starts on the scratch database through gate_checks; the window, the controls, the splits)

import json  # noqa: E402
import time  # noqa: E402

from research.lab import calendar, calibration, engine_pin, paths, placebo, pull, results, stats  # noqa: E402
from research.lab0 import guard  # noqa: E402

gates = faster.gates
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "p1g9_row_bars.json"
PROVED = HERE / "results" / "p1c4_faster_path.json"
SEED = 26121109                 # registry phase-1.yaml, P1-G9: written there before any number was drawn
BLOCKS, BLOCK = placebo.BLOCKS, placebo.BLOCK
FRESH_BLOCK = 10                # the block after the noise bar's ten
CONTROL_BLOCK = 99
STEP = HOLD = 21
STICKY_RANGE = (12, 29)         # of the 400 fresh sticky features, both ends included
PLAIN_AT_MOST = 29              # of the 400 fresh plain features
ROWS = ("discovery", "validation", "incremental")
HEADLINE = "every month"
say = gates.say


def row_ts(drawn, kind: str, table, both, groups: dict) -> tuple[dict, dict]:
    """({row: the t of every feature of one kind on the row}, {row: its dates}) by the faster path."""
    days, ics = placebo.ics_of(drawn, kind, table, path="fast")
    out = {HEADLINE: placebo.ts_of(days, ics, step=STEP, horizon=HOLD)}
    dates = {HEADLINE: _dates(ics, [True] * len(days))}
    for name in faster.SPLITS:
        out[name] = placebo.ts_of(days, ics, step=STEP, horizon=HOLD, group_of=groups, group=name)
        dates[name] = _dates(ics, [groups.get(day) == name for day in days])
    days, ics = placebo.ics_of(drawn, kind, both, controls=faster.CONTROLS, path="fast")
    out["incremental"] = placebo.ts_of(days, ics, step=STEP, horizon=HOLD)
    dates["incremental"] = _dates(ics, [True] * len(days))
    return out, dates


def _dates(ics, wanted: list) -> int:
    """How many of the wanted dates every feature has an IC on. Features that do not share their dates are an error:
    one Student's bar would not fit them all."""
    import numpy as np

    have = ~np.isnan(ics[:, np.asarray(wanted, dtype=bool)])
    counts = set(have.sum(axis=1).tolist())
    if len(counts) != 1:
        raise RuntimeError(f"the features do not share their dates: {sorted(counts)}")
    return counts.pop()


def main() -> int:
    smoke = "--smoke" in sys.argv[1:]
    started = time.time()
    proved = json.loads(PROVED.read_text(encoding="utf-8")) if PROVED.is_file() else None
    if not smoke and not (proved and proved.get("passes") is True):
        print("STOP: gate check P1-C4 has not passed (results/p1c4_faster_path.json). Nothing is drawn.")
        return 2
    run = engine_pin.require_pin()
    world = gates.World()
    months = faster.window(world)
    if smoke:
        discovery = [month for month in months if calendar.split_of_month(month.label) == "discovery"]
        validation = [month for month in months if calendar.split_of_month(month.label) == "validation"]
        months = discovery[-12:] + validation[:6]
    labels = [month.label for month in months]
    members = {label: world.members[label] for label in labels}
    seed, blocks, block, fresh_block, fresh_n = (1, 2, 3, 2, 3) if smoke else (SEED, BLOCKS, BLOCK, FRESH_BLOCK, BLOCK)
    say(f"the calendar: {world.days[0]} to {world.days[-1]}; months {labels[0]} to {labels[-1]} ({len(labels)})")

    table, dropped = calibration.returns_table(members, months, world.days, HOLD, world.load_name, universe="sp500", purpose="new_feature",
                                               no_return=world.no_return)
    groups = faster.split_of(months, world.days, HOLD)
    control = calibration.draw([seed, CONTROL_BLOCK], 1, labels, members)
    both = faster.with_controls(table, world, control)
    shape = {"months": int(table["month"].nunique()), "rows": int(len(table)), "dropped": dropped,
             "months_by_split": {name: sum(found == name for found in groups.values()) for name in faster.SPLITS},
             "rows_with_both_controls": int(both[faster.CONTROLS].notna().all(axis=1).sum())}
    say(f"   the table: {shape}")

    noise = {row: [] for row in (HEADLINE, *ROWS)}
    dates = {}
    for c in range(blocks):
        got, found = row_ts(calibration.draw([seed, c], block, labels, members), "sticky", table, both, groups)
        for row in noise:
            noise[row] += got[row]
            if dates.setdefault(row, found[row]) != found[row]:
                raise RuntimeError(f"{row}: the blocks do not share their dates")
        say(f"   noise block {c}: {len(noise[HEADLINE])} features so far, {time.time() - started:.0f} s")
    fresh_draw = calibration.draw([seed, fresh_block], fresh_n, labels, members)
    fresh = {}
    for kind in calibration.KINDS:
        fresh[kind], found = row_ts(fresh_draw, kind, table, both, groups)
        if any(found[row] != dates[row] for row in dates):
            raise RuntimeError(f"the fresh {kind} features do not share the noise features' dates")

    out_rows, passes = {}, True
    for row in (HEADLINE, *ROWS):
        students = stats.students_t_bar(dates[row] - 1)
        bar = placebo.noise_bar(noise[row])
        one = {"dates": dates[row], "students_bar": students, "noise_bar": bar["noise_bar"], "noise_bar_interval": bar["interval"],
               "noise_features": bar["features"], "noise_features_with_a_t": bar["features_with_a_t"],
               "share_of_the_noise_beyond_the_students_bar": placebo.share_beyond(noise[row], students), "fresh": {}}
        for kind in calibration.KINDS:
            ts = fresh[kind][row]
            one["fresh"][kind] = {
                "features": len(ts), "with_a_t": sum(t is not None for t in ts),
                "clear_both": sum(placebo.clears_both(t, students, bar["noise_bar"]) for t in ts),
                "clear_the_students_bar_alone": sum(t is not None and abs(t) > students for t in ts),
                "clear_the_noise_bar_alone": sum(t is not None and bar["noise_bar"] is not None and abs(t) > bar["noise_bar"] for t in ts)}
        if row in ROWS:
            sticky, plain = one["fresh"]["sticky"]["clear_both"], one["fresh"]["plain"]["clear_both"]
            one["inside"] = {"sticky": STICKY_RANGE[0] <= sticky <= STICKY_RANGE[1], "plain": plain <= PLAIN_AT_MOST}
            passes = passes and all(one["inside"].values())
        out_rows[row] = one

    if smoke:
        say(f"SMOKE: the path ran to the end on {len(labels)} months, {blocks * block} noise features and {fresh_n} fresh ones of each kind; "
            "no figure is shown and nothing is written")
        guard.assert_scratch(paths.scratch_db())
        return 0
    out = {"run": run, "rule": "this script's docstring and research/registry/phase-1.yaml (P1-G9), both committed before the run",
           "what_this_is": "a check of the tool on noise features and real returns; no signal is tested",
           "seed": SEED, "p1c4_passed": True, "months": {"first": labels[0], "last": labels[-1], "n": len(labels)}, "table": shape,
           "accepted": {"sticky": list(STICKY_RANGE), "plain_at_most": PLAIN_AT_MOST}, "rows_with_a_pass_mark": list(ROWS),
           "rows": out_rows, "minutes": round((time.time() - started) / 60.0, 1), "passes": passes}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for row, one in out_rows.items():
        low, high = one["noise_bar_interval"] or (None, None)
        say(f"   {row:12s} {one['dates']} dates | Student's bar {one['students_bar']:.4f} | noise bar {one['noise_bar']:.4f} ({low:.3f} to {high:.3f}) | "
            f"noise beyond the Student's bar {100 * one['share_of_the_noise_beyond_the_students_bar']:.2f}% | fresh that clear both: sticky "
            f"{one['fresh']['sticky']['clear_both']}, plain {one['fresh']['plain']['clear_both']}"
            + (f" | {'INSIDE' if all(one['inside'].values()) else 'OUTSIDE'}" if row in ROWS else " | no pass mark"))
    say(f"P1-G9 PASSES: {passes} | {out['minutes']} minutes | wrote {OUT.name}")
    return 0 if passes else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
