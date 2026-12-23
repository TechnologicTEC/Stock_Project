"""Noise on the REAL returns, 4,000 features of each kind: A MEASUREMENT, NOT A
GATE (the owner, 8 Dec 2026: "Yes, as a measurement, not a gate: 4,000 sticky and
4,000 plain noise features on a new seed, on the real returns, at 21 trading
days (and at 63 and 126 with the remedy). No pass range. Written down first:
report the share clearing the bar with its 95% interval, and the t that 5% of
each kind clears. STOP with the figures."). Written and committed before it
is run.

WHY. Gate P1-G7's second run gave 37 of 400 for sticky noise at 21 trading
days on the real returns, outside 12 to 29. Three seeds of 400 give 23, 28
and 37 (88 of 1,200, 7.3%); the control on made-up returns gave 5.55% of
4,000. WS00-H2016's main test is at that hold. 400 features cannot tell 5.5%
from 7%; 4,000 can.

REGISTERED FIRST: research/registry/phase-1.yaml,
measurement_on_the_real_returns_4000_features, and research/CHANGELOG.md ("a
fresh session, 3:44pm"), both committed before this was written. P1-G7 stays
failed as registered; this run has NO PASS RANGE and gives NO VERDICT.

THE GATE'S OWN SETTING. The S&P 500, the lab's membership, the validation
months that pass the boundary rule, the real total returns through the lab's
one door, purpose "new_feature", the months ruled to have no return. The
returns tables must be the ones already measured on: at 21 and 63 trading
days the gate's own (results/gate_checks.json), at 126 the study's
(results/p1g7_cause_study.json): the months counted, the rows and the rows
with a return. If one is not, STOP: nothing is measured.

THE SEED IS 21004000. 4,000 features of each kind in TEN BLOCKS of 400, as
the control drew them: block c (0 to 9) is the calibration's own draw
(research.lab.calibration.draw) from the seed [21004000, c]. PLAIN, a fresh
number for every name every month; STICKY, one number a name, held all
period.

WHAT IS MEASURED, for plain and for sticky noise:
  21 trading days    the ordinary t on every month against the exact
                     Student's t at the dates less one
                     (research.lab.calibration.summaries)
  63 and 126         THE REMEDY (research.lab.calibration.non_overlapping):
                     the ordinary t on the FIXED OFFSET, the window's first
                     month and every 3rd or 6th calendar month after it,
                     against the exact Student's t at those dates less one

WHAT IS REPORTED for each of the six:
  (a) THE SHARE of the 4,000 that clear the bar, with its 95% interval: the
      exact binomial one (Clopper-Pearson, scipy;
      research.lab.stats.binomial_interval).
  (b) THE t THAT 5% CLEAR: the |t| that 5% of the 4,000 are beyond (the 95th
      percentile of |t|, numpy's own rule;
      research.lab.stats.t_that_a_share_are_beyond). Where the bar is honest
      it is the bar.
Shown beside, no reading taken from them: the count in each block of 400; the
spread of the t with what a Student's t has by itself (the root of df /
(df - 2)); a 95% interval for (b) from the order of the 4,000 (the ranks a
binomial gives, no shape assumed); how many features have no t; at 21 trading
days the count against the engine's bar function.

WHAT THE INTERVAL IS, written before the run. Every feature is measured on
the one history of returns there is. Given that history the 4,000 features of
a kind are 4,000 independent draws, so their count is binomial and the
interval is right for the share THIS HISTORY lets through. It says nothing of
what another five years of returns would let through, and it does not say
why.

No call of any kind: the whole run is inside research.lab.pull.no_network().
One result file, results/p1g7_real_returns_4000.json, never written over.

--smoke: a run of the same path that SHOWS AND WRITES NO FIGURE, to find a
fault in the script before the one draw is made: 1 block of 3 features from
the seed 1 (not this run's).

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/p1g7_real_returns_4000.py [--smoke]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gate_checks as gates  # noqa: E402  (starts on the scratch database and names the price source; its World is the gate's)
import p1g7_cause_study as study  # noqa: E402  (the way a result is made plain)

import json  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

from research.lab import calibration, engine_pin, paths, pull, results, stats  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "p1g7_real_returns_4000.json"
GATES = HERE / "results" / "gate_checks.json"
STUDY = HERE / "results" / "p1g7_cause_study.json"
SEED = 21004000                 # registry phase-1.yaml, measurement_on_the_real_returns_4000_features: written there before any number was drawn
BLOCKS, BLOCK = 10, 400
STEP = 21
HOLDS = (21, 63, 126)
LEVEL = 0.95
SHARE_BEYOND = 0.05
say = gates.say


def students_own_spread(df: float) -> float | None:
    """The spread a Student's t has by itself: the root of df / (df - 2). None at 2 degrees of freedom or fewer."""
    return math.sqrt(df / (df - 2.0)) if df > 2 else None


def measured(ts: list, clears: list, by_block: list, dates: int, bar: float) -> dict:
    """The figures for one kind at one hold, from every feature's t and whether it clears the bar."""
    n, count = len(clears), int(sum(clears))
    low, high = stats.binomial_interval(count, n, LEVEL)
    have = [t for t in ts if t is not None]
    return {"features": n, "dates": dates, "bar_exact_students_t_at_the_dates_less_one": bar,
            "clear_the_bar": count, "share": count / n, "share_95pct_interval_exact_binomial": [low, high],
            "the_t_that_5pct_clear": stats.t_that_a_share_are_beyond(ts, SHARE_BEYOND, LEVEL),
            "by_block_of_400": by_block, "no_t": n - len(have),
            "spread_of_the_t": float(np.std(have, ddof=1)) if len(have) > 1 else None,
            "a_students_t_has_by_itself": students_own_spread(dates - 1)}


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
            say(f"STOP: at {hold} trading days the returns table is not the one already measured on: {mine} against {theirs}. Nothing is measured.")
            return 2

    smoke = "--smoke" in sys.argv[1:]
    seed, blocks, block = (1, 1, 3) if smoke else (SEED, BLOCKS, BLOCK)
    ts = {(kind, hold): [] for kind in calibration.KINDS for hold in HOLDS}
    clears = {(kind, hold): [] for kind in calibration.KINDS for hold in HOLDS}
    by_block = {(kind, hold): [] for kind in calibration.KINDS for hold in HOLDS}
    dates, bars = {}, {}
    engines_bar_at_21 = {kind: 0 for kind in calibration.KINDS}
    names_drawn_for = None
    for c in range(blocks):
        drawn = calibration.draw([seed, c], block, labels, world.members)
        names_drawn_for = len(drawn.names)
        for kind in calibration.KINDS:
            for hold in HOLDS:
                if hold == STEP:
                    each = calibration.summaries(drawn, kind, tables[hold], step=STEP, horizon=hold)
                    engines_bar_at_21[kind] += sum(one["t"] is not None and abs(one["t"]) > one["t_bar_engine"] for one in each)
                else:
                    apart = calibration.non_overlapping(drawn, kind, tables[hold], first_month=first_month, step=STEP, horizon=hold)
                    if {one["fixed_offset"] for one in apart} != {0} or {one["first_month"] for one in apart} != {first_month}:
                        raise RuntimeError(f"block {c}, {kind}, {hold} trading days: the fixed offset is not the window's first month")
                    each = [one["by_offset"][0] for one in apart]
                found_dates, found_bars = {one["n_dates"] for one in each}, {one["t_bar"] for one in each}
                if len(found_dates) != 1 or len(found_bars) != 1:
                    raise RuntimeError(f"block {c}, {kind}, {hold} trading days: the features do not share their dates and bar: "
                                       f"{sorted(found_dates)}, {sorted(found_bars)}")
                n_dates, bar = found_dates.pop(), found_bars.pop()
                if (dates.setdefault(hold, n_dates), bars.setdefault(hold, bar)) != (n_dates, bar):
                    raise RuntimeError(f"block {c}, {kind}, {hold} trading days: the dates or the bar moved between blocks")
                for one in each:
                    raw = one["t"] is not None and abs(one["t"]) > one["t_bar"]
                    if bool(one["significant"]) != raw:
                        raise RuntimeError(f"block {c}, {kind}, {hold} trading days: a verdict is not its t against its bar")
                ts[(kind, hold)] += [one["t"] for one in each]
                clears[(kind, hold)] += [bool(one["significant"]) for one in each]
                by_block[(kind, hold)].append(sum(bool(one["significant"]) for one in each))
        if not smoke:
            say(f"   block {c}: " + " | ".join(f"{kind} {[by_block[(kind, hold)][-1] for hold in HOLDS]}" for kind in calibration.KINDS)
                + f" of {block} at {list(HOLDS)} trading days | {round((time.time() - started) / 60, 1)} min")

    figures = {f"{kind}, {hold} trading days": measured(ts[(kind, hold)], clears[(kind, hold)], by_block[(kind, hold)], dates[hold], bars[hold])
               for kind in calibration.KINDS for hold in HOLDS}
    if smoke:
        json.dumps(study.plain(figures))                     # the result must be writable
        say(f"SMOKE: ran; {sum(len(each) for each in ts.values())} t's in {round((time.time() - started) / 60, 1)} min; nothing shown, nothing written")
        return 0

    for name, got in figures.items():
        low, high = got["share_95pct_interval_exact_binomial"]
        beyond = got["the_t_that_5pct_clear"]
        say(f"{name}: {got['clear_the_bar']} of {got['features']} clear the bar {got['bar_exact_students_t_at_the_dates_less_one']:.4f} "
            f"({got['dates']} dates): {100 * got['share']:.2f}%, 95% interval {100 * low:.2f}% to {100 * high:.2f}% | the t that 5% clear "
            f"{beyond['abs_t']:.3f} ({beyond['interval'][0]:.3f} to {beyond['interval'][1]:.3f}) | spread of the t {got['spread_of_the_t']:.3f} "
            f"(a Student's t by itself {got['a_students_t_has_by_itself']:.3f}) | by block {got['by_block_of_400']}")
    result = {
        "run": run, "rule": "this script's docstring, research/registry/phase-1.yaml (measurement_on_the_real_returns_4000_features) and "
                            "research/CHANGELOG.md ('a fresh session, 3:44pm'), all committed before the run",
        "what_this_is": "a measurement of the tool on noise, on the real returns; not a gate, no pass range, no verdict; not a test of a signal",
        "seed": SEED, "blocks": BLOCKS, "features_a_block": BLOCK, "features_of_each_kind": BLOCKS * BLOCK, "step": STEP, "holds": list(HOLDS),
        "months": [labels[0], labels[-1]], "n_months": len(labels), "the_windows_first_month": first_month, "names_drawn_for": names_drawn_for,
        "months_by_hold": months_by_hold, "the_returns_tables_are_the_ones_already_measured_on": True,
        "interval_level": LEVEL, "share_beyond": SHARE_BEYOND,
        "what_the_interval_is": "given the one history of returns, the features of a kind are independent draws: the interval is for the share "
                                "this history lets through, not for another history",
        "figures": figures, "clear_the_engines_bar_at_21_trading_days": engines_bar_at_21,
        "names_the_lab_could_not_load": dict(world.not_loaded),
        "minutes": round((time.time() - started) / 60, 1),
    }
    results.write_new(OUT, study.plain(result), default=str)
    guard.assert_scratch(paths.scratch_db())
    say(f"MEASURED, no pass range and no verdict | wrote {OUT.name} | {result['minutes']} min")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
