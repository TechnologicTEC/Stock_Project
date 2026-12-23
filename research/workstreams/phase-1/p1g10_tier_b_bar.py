"""Gate P1-G10: Tier B's noise bar at 0.5%, checked on fresh noise. Run
exactly as registered (research/registry/phase-1.yaml,
checks_added_12_dec_2026; research/CHANGELOG.md, 12 Dec 2026, "a morning
session, 10:08am", point 6). Written and committed before it is run. The owner,
12 Dec 2026: "Build Tier B's 0.5% bar on about 20,000 noise features with
the faster path, its calibration check registered before it runs."

RUN ONLY IF P1-C4 HAS PASSED (results/p1c4_faster_path.json): the faster
path makes every t here. If it has not, this script stops before anything
is drawn.

THE SETTING, as P1-G9's. The S&P 500 as the lab has it (gate_checks.World),
the months from January 2016 to May 2024 that pass the boundary rule at 21
trading days (discovery and validation; no month of the lockbox), the real
total returns through the lab's one door as it stands on the day of the run,
purpose "new_feature", the months ruled to have no return; every member of a
month takes part.

THE ROW: the headline, a feature's per-date rank ICs on every month of the
window at 21 trading days, and its t.

THE NOISE BAR AT 0.5%: 20,000 sticky noise features in fifty blocks of 400,
block c (0 to 49) from the seed [26121210, c], its sticky part; the |t| that
0.5% of the 20,000 are beyond (research.lab.stats.t_that_a_share_are_beyond).
THE STUDENT'S BAR AT 0.5%: the exact two-sided 0.5% Student's t at the row's
dates less one (research.lab.stats.students_t_bar, alpha 0.005).

THE FRESH FEATURES. Blocks 50 to 59, the draws from the seeds [26121210, 50]
to [26121210, 59]: 4,000 plain and 4,000 sticky noise features that took no
part in the noise bar.

BOTH BARS. A fresh feature is counted when its |t| is above the Student's
bar at 0.5% AND above the noise bar at 0.5% (research.lab.placebo
.clears_both). A feature with no t clears nothing.

TWO COUNTS: plain and sticky. PASSES when the sticky count is inside 12 to
29 and the plain count is at most 29. Otherwise STOP: no rule, bar or range
is changed, nothing is drawn again, and the harness gives no Tier B verdict.

Shown beside the counts, with no pass mark: the noise bar with its interval
from ranks; the share of the 20,000 beyond the Student's bar at 0.5%; the
counts that clear the Student's bar alone and the noise bar alone; and the
5% noise bar from the first ten blocks, with the share of those 4,000 beyond
the 5% Student's bar.

No call of any kind: the whole run is inside research.lab.pull.no_network().
One result file, results/p1g10_tier_b_bar.json, never written over.

--smoke: a run of the same path that SHOWS AND WRITES NO FIGURE, to find a
fault in the script before the one draw is made: 3 blocks of 3 noise
features and 2 fresh blocks of 3 of each kind from the seed 1 (not this
run's), on the last 12 months of discovery and the first 6 of validation.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/p1g10_tier_b_bar.py [--smoke]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import p1c4_faster_path as faster  # noqa: E402  (starts on the scratch database through gate_checks; the window)
import p1g9_row_bars as rows  # noqa: E402  (its main() is not run; _dates)

import json  # noqa: E402
import time  # noqa: E402

from research.lab import calendar, calibration, engine_pin, paths, placebo, pull, results, stats  # noqa: E402
from research.lab0 import guard  # noqa: E402

gates = faster.gates
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "p1g10_tier_b_bar.json"
PROVED = HERE / "results" / "p1c4_faster_path.json"
SEED = 26121210                 # registry phase-1.yaml, P1-G10: written there before any number was drawn
BLOCKS, BLOCK = placebo.TIER_B_BLOCKS, placebo.BLOCK        # fifty blocks of 400: 20,000 sticky noise features
FRESH_BLOCKS = 10               # blocks 50 to 59: 4,000 fresh features of each kind
FIVE_PCT_BLOCKS = placebo.BLOCKS                             # the first ten blocks: the 4,000 of the 5% bar, shown beside
SHARE = placebo.TIER_B_SHARE    # 0.005
STEP = HOLD = 21
STICKY_RANGE = (12, 29)         # of the 4,000 fresh sticky features, both ends included
PLAIN_AT_MOST = 29              # of the 4,000 fresh plain features
say = gates.say


def headline_ts(drawn, kind: str, table) -> tuple[list, int]:
    """(the t of every feature of one kind on every month, the dates they share) by the faster path."""
    days, ics = placebo.ics_of(drawn, kind, table, path="fast")
    return placebo.ts_of(days, ics, step=STEP, horizon=HOLD), rows._dates(ics, [True] * len(days))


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
    seed, blocks, block, fresh_blocks, five = (1, 3, 3, 2, 2) if smoke else (SEED, BLOCKS, BLOCK, FRESH_BLOCKS, FIVE_PCT_BLOCKS)
    say(f"the calendar: {world.days[0]} to {world.days[-1]}; months {labels[0]} to {labels[-1]} ({len(labels)})")

    table, dropped = calibration.returns_table(members, months, world.days, HOLD, world.load_name, universe="sp500", purpose="new_feature",
                                               no_return=world.no_return)
    shape = {"months": int(table["month"].nunique()), "rows": int(len(table)), "dropped": dropped}
    say(f"   the table: {shape}")

    noise, dates = [], None
    for c in range(blocks):
        got, found = headline_ts(calibration.draw([seed, c], block, labels, members), "sticky", table)
        noise += got
        if dates is None:
            dates = found
        elif dates != found:
            raise RuntimeError("the blocks do not share their dates")
        if c % 10 == 9 or c == blocks - 1:
            say(f"   noise block {c}: {len(noise)} features so far, {time.time() - started:.0f} s")
    fresh = {kind: [] for kind in calibration.KINDS}
    for c in range(blocks, blocks + fresh_blocks):
        drawn = calibration.draw([seed, c], block, labels, members)
        for kind in calibration.KINDS:
            got, found = headline_ts(drawn, kind, table)
            if found != dates:
                raise RuntimeError(f"the fresh {kind} features do not share the noise features' dates")
            fresh[kind] += got
    say(f"   fresh blocks {blocks} to {blocks + fresh_blocks - 1}: {len(fresh['sticky'])} features of each kind, {time.time() - started:.0f} s")

    students = stats.students_t_bar(dates - 1, alpha=SHARE)
    bar = placebo.noise_bar(noise, SHARE)
    counts = {}
    for kind in calibration.KINDS:
        ts = fresh[kind]
        counts[kind] = {"features": len(ts), "with_a_t": sum(t is not None for t in ts),
                        "clear_both": sum(placebo.clears_both(t, students, bar["noise_bar"]) for t in ts),
                        "clear_the_students_bar_alone": sum(t is not None and abs(t) > students for t in ts),
                        "clear_the_noise_bar_alone": sum(t is not None and bar["noise_bar"] is not None and abs(t) > bar["noise_bar"] for t in ts)}
    inside = {"sticky": STICKY_RANGE[0] <= counts["sticky"]["clear_both"] <= STICKY_RANGE[1], "plain": counts["plain"]["clear_both"] <= PLAIN_AT_MOST}
    passes = all(inside.values())
    first_ten = noise[:five * block]
    students_5, bar_5 = stats.students_t_bar(dates - 1), placebo.noise_bar(first_ten)

    if smoke:
        say(f"SMOKE: the path ran to the end on {len(labels)} months, {blocks * block} noise features and {fresh_blocks * block} fresh ones of "
            "each kind; no figure is shown and nothing is written")
        guard.assert_scratch(paths.scratch_db())
        return 0
    out = {"run": run, "rule": "this script's docstring and research/registry/phase-1.yaml (P1-G10), both committed before the run",
           "what_this_is": "a check of the tool on noise features and real returns; no signal is tested",
           "seed": SEED, "p1c4_passed": True, "months": {"first": labels[0], "last": labels[-1], "n": len(labels)}, "table": shape,
           "share": SHARE, "accepted": {"sticky": list(STICKY_RANGE), "plain_at_most": PLAIN_AT_MOST},
           "headline": {"dates": dates, "students_bar_at_half_a_percent": students, "noise_bar_at_half_a_percent": bar["noise_bar"],
                        "noise_bar_interval": bar["interval"], "noise_features": bar["features"], "noise_features_with_a_t": bar["features_with_a_t"],
                        "share_of_the_noise_beyond_the_students_bar": placebo.share_beyond(noise, students), "fresh": counts, "inside": inside},
           "beside_the_five_percent_bar_from_the_first_ten_blocks": {
               "students_bar": students_5, "noise_bar": bar_5["noise_bar"], "noise_bar_interval": bar_5["interval"],
               "noise_features": bar_5["features"], "share_of_the_noise_beyond_the_students_bar": placebo.share_beyond(first_ten, students_5)},
           "minutes": round((time.time() - started) / 60.0, 1), "passes": passes}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    low, high = bar["interval"] or (None, None)
    say(f"   the headline, {dates} dates | Student's bar at 0.5% {students:.4f} | noise bar at 0.5% {bar['noise_bar']:.4f} ({low:.3f} to {high:.3f}) of "
        f"{bar['features_with_a_t']} features | noise beyond the Student's bar {100 * out['headline']['share_of_the_noise_beyond_the_students_bar']:.3f}% | "
        f"fresh that clear both: sticky {counts['sticky']['clear_both']} of {counts['sticky']['features']}, plain {counts['plain']['clear_both']} of "
        f"{counts['plain']['features']} | {'INSIDE' if passes else 'OUTSIDE'}")
    say(f"   beside: the Student's bar alone lets through sticky {counts['sticky']['clear_the_students_bar_alone']}, plain "
        f"{counts['plain']['clear_the_students_bar_alone']}; the 5% bar from the first ten blocks {bar_5['noise_bar']:.4f} (Student's {students_5:.4f}; "
        f"{100 * placebo.share_beyond(first_ten, students_5):.2f}% of those 4,000 beyond it)")
    say(f"P1-G10 PASSES: {passes} | {out['minutes']} minutes | wrote {OUT.name}")
    return 0 if passes else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
