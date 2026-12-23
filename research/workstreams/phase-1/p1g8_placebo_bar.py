"""Gate P1-G8: THE PLACEBO BAR, CHECKED ON FRESH NOISE (the owner, 8 Dec 2026: "Check
it first in a new gate, P1-G8, registered before any number is drawn, with a
new seed, on the validation months: the noise bar from 4,000 sticky features,
then 400 fresh sticky and 400 fresh plain features against both bars.
Accepted: sticky 12 to 29, plain at most 29. If it fails, STOP."). Written
and committed before it is run.

WHY. Gate P1-G7 did not pass. The measurement on the real returns (seed
21004000) showed that 7.25% of 4,000 sticky noise features clear the exact
Student's bar at 21 trading days on this history, where 5% is honest. The
remedy he chose: a figure must clear BOTH the Student's bar and THE NOISE
BAR, the |t| that 5% of 4,000 sticky noise features are beyond on the same
months and returns (research.lab.placebo). This gate checks that rule on
noise that took no part in making the noise bar.

REGISTERED FIRST: research/registry/phase-1.yaml, P1-G8, and
research/CHANGELOG.md ("a fresh session, 5:30pm"), both committed before this
was written.

THE GATE'S OWN SETTING. The S&P 500, the lab's membership, the validation
months that pass the boundary rule, the real total returns through the lab's
one door, purpose "new_feature", the months ruled to have no return. The
returns tables must be the ones already measured on: at 21 and 63 trading
days the gate's own (results/gate_checks.json), at 126 the study's
(results/p1g7_cause_study.json): the months counted, the rows and the rows
with a return. If one is not, STOP: nothing is run.

THE SEED IS 26120808.

  THE NOISE BAR      4,000 sticky features in ten blocks of 400: block c (0
                     to 9) is research.lab.calibration.draw from the seed
                     [26120808, c], its sticky part only
                     (research.lab.placebo.sticky_ts). At each hold the |t|
                     that 5% of the 4,000 are beyond
                     (research.lab.placebo.noise_bar).
  THE FRESH FEATURES block 10, the same draw from the seed [26120808, 10]:
                     400 plain and 400 sticky.

THE t OF A FEATURE at each hold, for the noise and for the fresh features
alike: at 21 trading days the ordinary t on every month; at 63 and 126 the
remedy's, the ordinary t on the fixed offset (the window's first month and
every 3rd or 6th calendar month after it).

BOTH BARS. A fresh feature is counted at a hold when its |t| is above the
exact Student's bar at the dates less one AND above that hold's noise bar
(research.lab.placebo.clears_both). A feature with no t clears nothing.

SIX COUNTS: plain and sticky at 21, 63 and 126 trading days.
PASSES when, at each of the three holds, the sticky count is inside 12 to 29
and the plain count is at most 29. Otherwise STOP: no rule, bar, offset or
range is changed and nothing is drawn again.

Shown beside the counts, with no pass mark: each noise bar with its interval
from ranks and the share of the 4,000 beyond the Student's bar; for the fresh
features the count that clears the Student's bar alone and the count that
clears the noise bar alone.

No call of any kind: the whole run is inside research.lab.pull.no_network().
One result file, results/p1g8_placebo_bar.json, never written over.

--smoke: a run of the same path that SHOWS AND WRITES NO FIGURE, to find a
fault in the script before the one draw is made: 2 blocks of 3 noise
features and 3 fresh ones of each kind from the seed 1 (not this run's).

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/p1g8_placebo_bar.py [--smoke]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gate_checks as gates  # noqa: E402  (starts on the scratch database and names the price source; its World is the gate's)
import p1g7_cause_study as study  # noqa: E402  (the way a result is made plain)

import json  # noqa: E402
import time  # noqa: E402

from research.lab import calibration, engine_pin, paths, placebo, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "p1g8_placebo_bar.json"
GATES = HERE / "results" / "gate_checks.json"
STUDY = HERE / "results" / "p1g7_cause_study.json"
SEED = 26120808                 # registry phase-1.yaml, P1-G8: written there before any number was drawn
BLOCKS, BLOCK = placebo.BLOCKS, placebo.BLOCK
FRESH_BLOCK = 10                # the block after the noise bar's ten
STEP = 21
HOLDS = (21, 63, 126)
STICKY_RANGE = (12, 29)         # of the 400 fresh sticky features, both ends included
PLAIN_AT_MOST = 29              # of the 400 fresh plain features
say = gates.say


def fresh_ts(drawn, kind: str, table, *, first_month: str, hold: int) -> tuple[list, float, int]:
    """(the t of every fresh feature of one kind at one hold, the Student's bar, the dates): the ordinary t on
    every month at one step, the fixed offset's at a long hold. The same two functions the noise goes through."""
    if hold <= STEP:
        each = calibration.summaries(drawn, kind, table, step=STEP, horizon=hold)
    else:
        apart = calibration.non_overlapping(drawn, kind, table, first_month=first_month, step=STEP, horizon=hold)
        if {one["fixed_offset"] for one in apart} != {0} or {one["first_month"] for one in apart} != {first_month}:
            raise RuntimeError(f"{kind}, {hold} trading days: the fixed offset is not the window's first month")
        each = [one["by_offset"][0] for one in apart]
    dates, bars = {one["n_dates"] for one in each}, {one["t_bar"] for one in each}
    if len(dates) != 1 or len(bars) != 1:
        raise RuntimeError(f"{kind}, {hold} trading days: the features do not share their dates and bar: {sorted(dates)}, {sorted(bars)}")
    return [one["t"] for one in each], bars.pop(), dates.pop()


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
        months_by_hold[hold] = mine
        say(f"   {hold} trading days: {mine['counted']} months ({counted[0]} to {counted[-1]}), dropped {dropped}, rows {mine['rows']}, "
            f"with a return {mine['rows_with_a_return']}")
        theirs = known[hold]
        if (mine["counted"], mine["rows"], mine["rows_with_a_return"]) != (theirs["counted"], theirs["rows"], theirs["rows_with_a_return"]):
            say(f"STOP: at {hold} trading days the returns table is not the one already measured on: {mine} against {theirs}. Nothing is run.")
            return 2

    smoke = "--smoke" in sys.argv[1:]
    seed, blocks, block, fresh_block = (1, 2, 3, 2) if smoke else (SEED, BLOCKS, BLOCK, FRESH_BLOCK)

    # 1. the noise bar at each hold, from the sticky features of blocks 0 to 9
    noise = {}
    for hold in HOLDS:
        noise[hold] = placebo.sticky_ts(seed, labels, world.members, tables[hold], first_month=first_month, step=STEP, horizon=hold,
                                        blocks=blocks, block=block)
        if not smoke:
            bar = placebo.noise_bar(noise[hold])
            say(f"   the noise bar at {hold} trading days: {bar['noise_bar']:.4f} ({bar['interval'][0]:.3f} to {bar['interval'][1]:.3f}) from "
                f"{bar['features_with_a_t']} of {bar['features']} sticky features | {round((time.time() - started) / 60, 1)} min")

    # 2. the fresh features, block 10, against both bars
    drawn = calibration.draw([seed, fresh_block], block, labels, world.members)
    by_hold, counts = {}, {}
    for hold in HOLDS:
        bar = placebo.noise_bar(noise[hold])
        kinds = {}
        for kind in calibration.KINDS:
            ts, students_bar, dates = fresh_ts(drawn, kind, tables[hold], first_month=first_month, hold=hold)
            both = sum(placebo.clears_both(t, students_bar, bar["noise_bar"]) for t in ts)
            kinds[kind] = {"features": len(ts), "no_t": sum(t is None for t in ts), "clear_both": both,
                           "clear_the_students_bar_alone": sum(t is not None and abs(t) > students_bar for t in ts),
                           "clear_the_noise_bar_alone": sum(t is not None and bar["noise_bar"] is not None and abs(t) > bar["noise_bar"] for t in ts)}
            counts[(kind, hold)] = both
        by_hold[hold] = {"dates": dates, "students_bar": students_bar, "noise_bar": bar["noise_bar"], "noise_bar_interval_from_ranks": bar["interval"],
                         "noise_features": bar["features"], "noise_features_with_a_t": bar["features_with_a_t"],
                         "share_of_the_noise_beyond_the_students_bar": placebo.share_beyond(noise[hold], students_bar),
                         "the_larger_bar": "noise" if bar["noise_bar"] is not None and bar["noise_bar"] > students_bar else "Student's",
                         "fresh": kinds}

    inside = {f"{kind}, {hold} trading days": (STICKY_RANGE[0] <= count <= STICKY_RANGE[1]) if kind == "sticky" else (count <= PLAIN_AT_MOST)
              for (kind, hold), count in counts.items()}
    if smoke:
        json.dumps(study.plain({"by_hold": by_hold, "inside": inside}))          # the result must be writable
        say(f"SMOKE: ran; {sum(len(ts) for ts in noise.values())} noise t's and {len(counts)} counts in "
            f"{round((time.time() - started) / 60, 1)} min; nothing shown, nothing written")
        return 0

    passes = all(inside.values())
    for hold in HOLDS:
        got = by_hold[hold]
        say(f"{hold} trading days ({got['dates']} dates): the Student's bar {got['students_bar']:.4f}, the noise bar {got['noise_bar']:.4f} "
            f"(the larger: {got['the_larger_bar']}); {100 * got['share_of_the_noise_beyond_the_students_bar']:.2f}% of the noise is beyond the Student's bar")
        for kind in calibration.KINDS:
            one = got["fresh"][kind]
            accepted = f"{STICKY_RANGE[0]} to {STICKY_RANGE[1]}" if kind == "sticky" else f"at most {PLAIN_AT_MOST}"
            say(f"   fresh {kind:6s}: {one['clear_both']} of {one['features']} clear BOTH (accepted {accepted}): "
                f"{'INSIDE' if inside[f'{kind}, {hold} trading days'] else 'OUTSIDE'} | the Student's bar alone {one['clear_the_students_bar_alone']}, "
                f"the noise bar alone {one['clear_the_noise_bar_alone']}, no t {one['no_t']}")
    result = {
        "run": run, "rule": "this script's docstring, research/registry/phase-1.yaml (P1-G8) and research/CHANGELOG.md ('a fresh session, "
                            "5:30pm'), all committed before the run",
        "what_this_is": "a check of the tool on noise, on the real returns; not a test of a signal",
        "seed": SEED, "noise_blocks": BLOCKS, "features_a_block": BLOCK, "noise_features": BLOCKS * BLOCK, "the_fresh_block": FRESH_BLOCK,
        "step": STEP, "holds": list(HOLDS), "months": [labels[0], labels[-1]], "n_months": len(labels), "the_windows_first_month": first_month,
        "names_drawn_for": len(drawn.names), "months_by_hold": months_by_hold, "the_returns_tables_are_the_ones_already_measured_on": True,
        "accepted": {"sticky": list(STICKY_RANGE), "plain_at_most": PLAIN_AT_MOST, "at": "each of the three holds"},
        "by_hold": by_hold, "counts_that_clear_both": {f"{kind}, {hold} trading days": count for (kind, hold), count in counts.items()},
        "inside": inside, "passes": passes,
        "names_the_lab_could_not_load": dict(world.not_loaded),
        "minutes": round((time.time() - started) / 60, 1),
    }
    results.write_new(OUT, study.plain(result), default=str)
    guard.assert_scratch(paths.scratch_db())
    say(f"{'PASSES' if passes else 'DOES NOT PASS: STOP'} | wrote {OUT.name} | {result['minutes']} min")
    return 0 if passes else 1


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
