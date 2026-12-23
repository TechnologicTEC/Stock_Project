"""Gate check P1-C4: the faster path gives the exact path's figures. Run
exactly as registered (research/registry/phase-1.yaml,
checks_added_11_dec_2026_night; research/CHANGELOG.md, 11 Dec 2026, "(e) THE
LIST"). Written and committed before it is run. The owner, 11 Dec 2026: "Build a
faster path and prove it gives the same results as the exact path on a check
registered before it runs; then use it."

THE SETTING. The S&P 500 as the lab has it (gate_checks.World), the months
from January 2016 to May 2024 that pass the boundary rule at each hold
(discovery and validation; no month of the lockbox), the real total returns
through the lab's one door, purpose "new_feature", the months ruled to have
no return; every member of a month takes part. Holds of 21, 63 and 126
trading days.

THE FEATURES. One block of 400 sticky noise features:
research.lab.calibration.draw from the seed [26121104, 0], its sticky part.

THE CONTROLS, for the incremental IC, two: the lab's market cap of the
member month (the universe table; a name with none has no control that
month), and feature 0 of the sticky part of the draw from the seed
[26121104, 99].

THE TWO PATHS are research.lab.placebo.ics_of with path "exact" (the
harness's own functions, one feature at a time: research.lab.stats
.ic_by_date and residual) and with path "fast". The t's are made from each
path's ICs by research.lab.placebo.ts_of, which is the harness's own
summary (research.lab.stats.summarise and non_overlapping); the tests hold
ts_of to those functions and to the calibration's direct path.

WHAT IS COMPARED, for every one of the 400 features:
  (a) the per-date rank ICs at each of the three holds: the same dates have
      an IC, and each IC is within 1e-9;
  (b) at 21 trading days: the t on every month, on the discovery months and
      on the validation months (each month's split by the boundary rule):
      each within 1e-9;
  (c) at 63 and 126 trading days: the fixed offset's t (the window's first
      month, January 2016), within 1e-9;
  (d) at 21 trading days: the incremental IC's per-date values (the same
      dates, each within 1e-9) and its t (within 1e-9);
  (e) the |t| that 5% of the 400 are beyond, for each of the six rows:
      within 1e-9.
A t that neither path can give is equal. PASSES when (a) to (e) hold for
every feature and every row. Otherwise STOP: the faster path is not used and
no tolerance is changed.

Shown beside, with no pass mark: the seconds each path took, and the largest
difference found in each part.

No call of any kind: the whole run is inside research.lab.pull.no_network().
One result file, results/p1c4_faster_path.json, never written over.

--smoke: a run of the same path that SHOWS AND WRITES NO FIGURE, to find a
fault in the script before the one draw is made: 3 features from the seed 1
(not this run's), the first 14 months.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/p1c4_faster_path.py [--smoke]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gate_checks as gates  # noqa: E402  (starts on the scratch database and names the price source; its World is the gate's)

import time  # noqa: E402

import numpy as np  # noqa: E402

from research.lab import calendar, calibration, engine_pin, paths, placebo, pull, results, stats  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "p1c4_faster_path.json"
SEED = 26121104                 # registry phase-1.yaml, P1-C4: written there before any number was drawn
FEATURES = 400
CONTROL_BLOCK = 99
STEP = 21
HOLDS = (21, 63, 126)
WITHIN = 1e-9
SPLITS = ("discovery", "validation")
CONTROLS = ["control:market_cap", "control:noise"]
say = gates.say


def window(world) -> list:
    """The months of discovery and validation, in calendar order."""
    return [month for month in world.months if calendar.split_of_month(month.label) in SPLITS]


def with_controls(table, world, control):
    """The table with its two control columns: the lab's market cap of the member month, and one sticky noise
    feature (`control`: a draw of one feature)."""
    at = {key: j for j, key in enumerate(control.names)}
    return table.assign(**{CONTROLS[0]: [world.market_caps.get((month, key), np.nan) for month, key in zip(table["month"], table["key"])],
                           CONTROLS[1]: [control.sticky[0, at[key]] for key in table["key"]]})


def split_of(months: list, days: list, hold: int) -> dict:
    """{entry day: the split the boundary rule places the month in} for the months that count at a hold."""
    out = {}
    for month in months:
        got = calendar.place(month, hold, days)
        if got["split"]:
            out[month.entry] = got["split"]
    return out


def differ(a: list, b: list) -> tuple[int, float]:
    """(how many pairs differ by more than WITHIN or are given by one path only, the largest difference)."""
    bad, largest = 0, 0.0
    for x, y in zip(a, b):
        if x is None or y is None:
            bad += (x is None) != (y is None)
            continue
        gap = abs(x - y)
        largest = max(largest, gap)
        bad += gap > WITHIN
    return bad, largest


def ics_differ(a: np.ndarray, b: np.ndarray) -> tuple[int, float, bool]:
    """(ICs that differ by more than WITHIN, the largest difference, whether the same dates have an IC)."""
    same_dates = bool(np.array_equal(np.isnan(a), np.isnan(b)))
    gaps = np.abs(a - b)
    gaps = gaps[~np.isnan(gaps)]
    return int((gaps > WITHIN).sum()), float(gaps.max()) if len(gaps) else 0.0, same_dates


def main() -> int:
    smoke = "--smoke" in sys.argv[1:]
    started = time.time()
    run = engine_pin.require_pin()
    world = gates.World()
    months = window(world)[:14] if smoke else window(world)
    labels = [month.label for month in months]
    members = {label: world.members[label] for label in labels}
    seed, features = (1, 3) if smoke else (SEED, FEATURES)
    say(f"the calendar: {world.days[0]} to {world.days[-1]}; months {labels[0]} to {labels[-1]} ({len(labels)})")

    drawn = calibration.draw([seed, 0], features, labels, members)
    control = calibration.draw([seed, CONTROL_BLOCK], 1, labels, members)
    parts, seconds, bars, shape = {}, {"exact": 0.0, "fast": 0.0}, {}, {}
    for hold in HOLDS:
        table, dropped = calibration.returns_table(members, months, world.days, hold, world.load_name, universe="sp500", purpose="new_feature",
                                                   no_return=world.no_return)
        shape[hold] = {"months": int(table["month"].nunique()), "rows": int(len(table)), "dropped": dropped}
        got = {}
        for path in placebo.PATHS:
            clock = time.time()
            got[path] = placebo.ics_of(drawn, "sticky", table, path=path)
            seconds[path] += time.time() - clock
        days = got["exact"][0]
        if got["fast"][0] != days:
            raise RuntimeError(f"{hold} trading days: the two paths do not give the same dates")
        n, largest, same_dates = ics_differ(got["exact"][1], got["fast"][1])
        parts[f"a_ics_{hold}"] = {"differ": n, "largest": largest, "the_same_dates_have_an_ic": same_dates, "holds": n == 0 and same_dates}
        ts = {}
        if hold <= STEP:
            groups = split_of(months, world.days, hold)
            rows = {"every month": {}, **{name: {"group_of": groups, "group": name} for name in SPLITS}}
            for row, more in rows.items():
                ts[row] = {path: placebo.ts_of(days, got[path][1], step=STEP, horizon=hold, **more) for path in placebo.PATHS}
                n, largest = differ(ts[row]["exact"], ts[row]["fast"])
                parts[f"b_t_{row.replace(' ', '_')}_21"] = {"differ": n, "largest": largest, "holds": n == 0}
            both = with_controls(table, world, control)
            inc = {}
            for path in placebo.PATHS:
                clock = time.time()
                inc[path] = placebo.ics_of(drawn, "sticky", both, controls=CONTROLS, path=path)
                seconds[path] += time.time() - clock
            n, largest, same_dates = ics_differ(inc["exact"][1], inc["fast"][1])
            parts["d_incremental_ics_21"] = {"differ": n, "largest": largest, "the_same_dates_have_an_ic": same_dates,
                                             "holds": n == 0 and same_dates and inc["exact"][0] == inc["fast"][0]}
            ts["incremental"] = {path: placebo.ts_of(inc[path][0], inc[path][1], step=STEP, horizon=hold) for path in placebo.PATHS}
            n, largest = differ(ts["incremental"]["exact"], ts["incremental"]["fast"])
            parts["d_t_incremental_21"] = {"differ": n, "largest": largest, "holds": n == 0}
            shape[hold]["rows_with_both_controls"] = int(both[CONTROLS].notna().all(axis=1).sum())
        else:
            ts["the fixed offset"] = {path: placebo.ts_of(days, got[path][1], step=STEP, horizon=hold, first_month=labels[0]) for path in placebo.PATHS}
            n, largest = differ(ts["the fixed offset"]["exact"], ts["the fixed offset"]["fast"])
            parts[f"c_t_fixed_offset_{hold}"] = {"differ": n, "largest": largest, "holds": n == 0}
        for row, found in ts.items():
            bar = {path: stats.t_that_a_share_are_beyond(found[path], placebo.SHARE)["abs_t"] for path in placebo.PATHS}
            gap = None if bar["exact"] is None or bar["fast"] is None else abs(bar["exact"] - bar["fast"])
            name = f"{row}, {hold}"
            bars[name] = {**bar, "difference": gap, "features_with_a_t": sum(t is not None for t in found["exact"])}
            parts[f"e_noise_bar_{name.replace(' ', '_').replace(',', '')}"] = {
                "differ": int(gap is None or gap > WITHIN), "largest": gap, "holds": gap is not None and gap <= WITHIN}
        say(f"   {hold} trading days: {shape[hold]} | exact {seconds['exact']:.0f} s and fast {seconds['fast']:.1f} s so far")

    passes = all(part["holds"] for part in parts.values())
    if smoke:
        say(f"SMOKE: the path ran to the end on {len(labels)} months and {features} features; {len(parts)} parts compared; "
            "no figure is shown and nothing is written")
        guard.assert_scratch(paths.scratch_db())
        return 0
    out = {"run": run, "rule": "this script's docstring and research/registry/phase-1.yaml (P1-C4), both committed before the run",
           "what_this_is": "two paths to the same figures compared on noise features and real returns; a check of the tool, no signal",
           "seed": SEED, "features": FEATURES, "months": {"first": labels[0], "last": labels[-1], "n": len(labels)}, "by_hold": shape,
           "within": WITHIN, "parts": parts, "noise_bars_from_the_400": bars, "seconds": seconds,
           "minutes_in_all": round((time.time() - started) / 60.0, 1), "passes": passes}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for name, part in parts.items():
        say(f"   {name:42s} differ {part['differ']} | largest {part['largest']} | {'holds' if part['holds'] else 'DOES NOT HOLD'}")
    say(f"seconds: exact {seconds['exact']:.0f}, fast {seconds['fast']:.1f}")
    say(f"P1-C4 PASSES: {passes} | wrote {OUT.name}")
    return 0 if passes else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
