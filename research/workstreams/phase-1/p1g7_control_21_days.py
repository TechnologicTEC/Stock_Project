"""The control at 21 trading days, on 4,000 noise features of each kind (the owner,
8 Dec 2026: "The 31 of 400: before the second calibration run, one larger run
on made-up returns at 21 trading days, on its own seed: 4,000 plain and 4,000
sticky noise features. Accepted: 4.3% to 5.7% clearing the bar, written down
before the run. Outside that range: stop and bring it to me."). Written and
committed before it is run.

WHY. The study of P1-G7's cause gave 31 of 400 for sticky noise on made-up
returns at 21 trading days, outside the gate's range of 12 to 29 (the other
five control counts are 18, 22, 23, 26 and 28). WS00-H2016's main test is at
that hold. 400 features cannot tell chance from a bar that is a little loose;
4,000 can tell more.

REGISTERED FIRST: research/registry/phase-1.yaml,
control_at_21_trading_days_larger_run, and research/CHANGELOG.md ("a fresh
session, 1:50pm"), both committed before this was written.

THE RETURNS ARE MADE UP, as in the study's second arm. The S&P 500's
validation months (31), the lab's members and the cells that have a real
return through the lab's one door (purpose "new_feature"); the real return is
read only for whether there is one. Every return is replaced by a made-up
one: for feature number f, an independent standard normal number for every
name on every trading day (research.lab.overlap_study.made_up_cumulative(
40002112, f, ...)), summed over the 21 trading days of the hold. So two holds
share exactly the days they overlap and no feature shares a market with
another. The returns table must be the gate's own at 21 trading days (the
months, rows and rows with a return that results/gate_checks.json holds); if
it is not, STOP: nothing is measured.

THE SEED IS 40002112. 4,000 features of each kind in TEN BLOCKS of 400, so
that the draw fits in memory: block c (0 to 9) is the calibration's own draw
(research.lab.calibration.draw) from the seed [40002112, c]. Feature number
400 x c + i of a kind is feature i of block c: PLAIN, a fresh number for
every name every month; STICKY, one number a name, held all period.

THE MEASURE. For each feature the ordinary t of its 31 monthly rank ICs
(research.lab.stats.summarise) against THE LAB'S BAR, the exact Student's t at
30 degrees of freedom (2.0423).

ACCEPTED: 172 to 228 of the 4,000 clear the bar (4.3% to 5.7%), both ends
included, for plain noise and for sticky noise. Expected 200. Either count
outside: it DOES NOT PASS, and the work stops for the owner.

SHOWN BESIDE, with no pass mark: the count against the engine's bar function;
the count in each block of 400 (ten of them a kind); the spread of the t over
the 4,000 (1.0 where a t is honest); the |t| that 5% are beyond; the mean IC
autocorrelation at lag 1.

WRITTEN BEFORE THE RUN (the registry holds the same): if the bar is honest,
200 clear it, give or take 13.8. For sticky noise, neighbouring 21-day holds
share half a trading day on average, enough for a spread of about 1.02; if
that is all there is, about 218 to 220 clear it, inside the range but under
one standard deviation from its upper end.

No call of any kind: the whole run is inside research.lab.pull.no_network().
One result file, results/p1g7_control_21_days.json, never written over.

--smoke: a run of the same path that SHOWS AND WRITES NO FIGURE, to find a
fault in the script before the one draw is made: 1 block of 3 features from
the seed 1 (not this run's).

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/p1g7_control_21_days.py [--smoke]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import p1g7_cause_study as study  # noqa: E402  (starts on the scratch database and names the price source; its World is the gate's)

import json  # noqa: E402
import time  # noqa: E402
from bisect import bisect_left  # noqa: E402

import numpy as np  # noqa: E402

from research.lab import calibration, engine_pin, overlap_study, paths, pull, results, stats  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "p1g7_control_21_days.json"
GATES = HERE / "results" / "gate_checks.json"
SEED = 40002112                 # registry phase-1.yaml, control_at_21_trading_days_larger_run: written there before any number was drawn
BLOCKS, BLOCK = 10, 400
HOLD = STEP = 21
ACCEPTED = (172, 228)           # of the 4,000, both ends included: 4.3% to 5.7%
say = study.say


def tally(found: list[dict]) -> dict:
    """The counts for one kind, from one summary a feature (research.lab.stats.summarise)."""
    ts = [one["t"] for one in found]
    have = [t for t in ts if t is not None]
    return {"features": len(found),
            "clear_the_bar": sum(bool(one["significant"]) for one in found),
            "clear_the_engines_bar": sum(one["t"] is not None and abs(one["t"]) > one["t_bar_engine"] for one in found),
            "no_t": len(ts) - len(have),
            "sd_of_the_t": float(np.std(have, ddof=1)) if len(have) > 1 else None,
            "abs_t_that_5pct_are_beyond": float(np.quantile(np.abs(have), 0.95)) if have else None,
            "mean_of_the_mean_ics": float(np.mean([one["mean"] for one in found])),
            "sd_of_the_mean_ics": float(np.std([one["mean"] for one in found], ddof=1)) if len(found) > 1 else None}


def main() -> int:
    started = time.time()
    run = engine_pin.require_pin()
    world = study.World()
    labels = [month.label for month in world.validation]
    say(f"the calendar: {world.days[0]} to {world.days[-1]}; validation months {labels[0]} to {labels[-1]} ({len(labels)})")

    table, dropped = calibration.returns_table(world.members, world.validation, world.days, HOLD, world.load_name, universe="sp500",
                                               purpose="new_feature", no_return=world.no_return)
    mine = {"counted": int(table["month"].nunique()), "dropped": dropped, "rows": int(len(table)),
            "rows_with_a_return": int(table["ret"].notna().sum())}
    theirs = json.loads(GATES.read_text(encoding="utf-8"))["gates"]["P1-G7"]["months_by_hold"][str(HOLD)]
    say(f"   {HOLD} trading days: {mine['counted']} months, dropped {dropped}, rows {mine['rows']}, with a return {mine['rows_with_a_return']}")
    if (mine["counted"], mine["rows"], mine["rows_with_a_return"]) != (theirs["counted"], theirs["rows"], theirs["rows_with_a_return"]):
        say(f"STOP: the returns table is not the gate's own: {mine} against {theirs}. Nothing is measured.")
        return 2

    smoke = "--smoke" in sys.argv[1:]
    seed, blocks, block = (1, 1, 3) if smoke else (SEED, BLOCKS, BLOCK)
    first = bisect_left(world.days, world.validation[0].entry)
    entry_at = np.asarray([bisect_left(world.days, day) - first for day in table["date"]], dtype="int64")
    n_days = int(entry_at.max()) + HOLD
    real = table["ret"].to_numpy(dtype="float64")

    found: dict[str, list[dict]] = {kind: [] for kind in calibration.KINDS}
    by_block: dict[str, list[int]] = {kind: [] for kind in calibration.KINDS}
    lag_one: dict[str, list[float]] = {kind: [] for kind in calibration.KINDS}
    names_drawn_for = None
    for c in range(blocks):
        drawn = calibration.draw([seed, c], block, labels, world.members)
        names_drawn_for = len(drawn.names)
        name_at = {key: j for j, key in enumerate(drawn.names)}
        names_at = np.asarray([name_at[key] for key in table["key"]], dtype="int64")

        def made_up(i: int, c: int = c, names_at=names_at, n_names: int = len(drawn.names)):
            return overlap_study.made_up_returns(overlap_study.made_up_cumulative(seed, block * c + i, n_days, n_names),
                                                 entry_at, names_at, HOLD, real)

        for kind in calibration.KINDS:
            series = overlap_study.ic_series(drawn, kind, table, ret_of=made_up)
            own = [stats.summarise(one, step=STEP, horizon=HOLD) for one in series]
            dates = {one["n_dates"] for one in own}
            if dates != {len(labels)}:
                raise RuntimeError(f"block {c}, {kind}: the features do not all have an IC on the {len(labels)} months: {sorted(dates)}")
            found[kind] += own
            by_block[kind].append(sum(bool(one["significant"]) for one in own))
            lag_one[kind] += [overlap_study.autocorrelations([one[day] for day in sorted(one)], lags=1)[0] for one in series]
        if not smoke:
            say(f"   block {c}: plain {by_block['plain'][-1]}, sticky {by_block['sticky'][-1]} of {block} | "
                f"{round((time.time() - started) / 60, 1)} min")

    counts = {kind: {**tally(found[kind]), "by_block_of_400": by_block[kind],
                     "mean_ic_autocorrelation_at_lag_1": float(np.mean(lag_one[kind]))} for kind in calibration.KINDS}
    one = found["plain"][0]
    if smoke:
        json.dumps(study.plain(counts))                      # the result must be writable
        say(f"SMOKE: ran; {sum(len(each) for each in found.values())} features measured in {round((time.time() - started) / 60, 1)} min; "
            "nothing shown, nothing written")
        return 0

    inside = {kind: ACCEPTED[0] <= counts[kind]["clear_the_bar"] <= ACCEPTED[1] for kind in calibration.KINDS}
    passed = all(inside.values())
    for kind in calibration.KINDS:
        got = counts[kind]
        say(f"{kind}: {got['clear_the_bar']} of {got['features']} clear the bar ({100 * got['clear_the_bar'] / got['features']:.2f}%) | "
            f"inside {ACCEPTED[0]} to {ACCEPTED[1]}: {inside[kind]} | at the engine's bar {got['clear_the_engines_bar']} | spread of the t "
            f"{got['sd_of_the_t']:.3f} | 5% beyond {got['abs_t_that_5pct_are_beyond']:.3f} | IC autocorrelation at lag 1 "
            f"{got['mean_ic_autocorrelation_at_lag_1']:+.4f} | by block {got['by_block_of_400']}")
    result = {
        "run": run, "rule": "this script's docstring, research/registry/phase-1.yaml (control_at_21_trading_days_larger_run) and "
                            "research/CHANGELOG.md ('a fresh session, 1:50pm'), all committed before the run",
        "what_this_is": "a check of the tool on noise at 21 trading days, on made-up returns; not a test of a signal",
        "seed": SEED, "blocks": BLOCKS, "features_a_block": BLOCK, "features_of_each_kind": BLOCKS * BLOCK, "hold": HOLD, "step": STEP,
        "months": [labels[0], labels[-1]], "n_months": len(labels), "names_drawn_for": names_drawn_for, "the_returns_table": mine,
        "the_returns_table_is_the_gates_own": True, "made_up_trading_days": n_days,
        "bar": {"the_labs_exact_students_t": one["t_bar"], "degrees_of_freedom": one["n_dates_eff"] - 1, "the_engines_function": one["t_bar_engine"]},
        "accepted_range": list(ACCEPTED), "expected": 200, "counts": counts, "inside_the_range": inside, "passes": passed,
        "names_the_lab_could_not_load": dict(world.not_loaded),
        "minutes": round((time.time() - started) / 60, 1),
    }
    results.write_new(OUT, study.plain(result), default=str)
    guard.assert_scratch(paths.scratch_db())
    say(f"{'PASSES' if passed else 'DOES NOT PASS'} | wrote {OUT.name} | {result['minutes']} min")
    return 0 if passed else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
