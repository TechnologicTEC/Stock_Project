"""The cause of gate P1-G7's result, looked for on made-up noise (the owner, 8 Dec
2026: "look for the cause on made-up noise. Use its own seed ... Change no
rule. ... Bring me the counts and STOP. I choose the remedy"). Written and
committed before it is run.

A STUDY, NOT A GATE. It has no pass mark and no accepted range. It changes no
rule, lag, bar or range, and it puts no remedy forward. Its readings are in
research/CHANGELOG.md ("a fresh session, 12:30pm") and its seed in the
registry (phase-1.yaml, decisions_added_8_dec_2026), both committed before
this was written.

THE NOISE. The calibration's own two kinds, 400 features of each, ONE draw
from the seed 63126252 by the calibration's own function in its own order
(research.lab.calibration.draw): PLAIN, a fresh number for every name every
month; STICKY, one number a name, held all period.

TWO ARMS, the same noise in both.
  ARM A, THE REAL RETURNS. The gate's own setting: S&P 500, the lab's
  membership, the validation months, total returns from the lab's one door,
  purpose "new_feature", the boundary rule, the months ruled to have no
  return. At 21 and 63 trading days the returns table must be the gate's own
  (the months counted, the rows and the rows with a return that
  results/gate_checks.json holds). If it is not, STOP: nothing is measured.
  ARM B, MADE-UP RETURNS (the lead's addition, said as one). The same months,
  names and missing cells; every return replaced by a made-up one
  (research.lab.overlap_study.made_up_cumulative: for feature i, an
  independent standard normal number for every name on every trading day,
  summed over the hold). Nothing persists past the overlap, and no feature
  shares a market with another. No price is read for it.

THE HOLDS: 63, 126 and 252 trading days on the monthly grid (step 21), each on
the validation months the boundary rule lets count; and 21 trading days as the
control, where the gate passed.

THE MEASURES (research.lab.overlap_study.measures), each over the 400 features
of a kind, each count against THE BAR AS BUILT (Student's t at the effective
dates less one, the engine's own function):
  (a) the platform's t;
  (b) the Newey-West t as built (Bartlett weights at the overlap lag: 2, 5, 11);
  (c) equal weights at the overlap lag (Hansen-Hodrick); a long-run variance
      not above zero gives no t, is counted, and does not count as clearing;
  (d) the Newey-West t at longer lags: 3, 4, 5, 8, 11 at 63 days; 8, 10, 11,
      17, 23 at 126; 17, 22, 23, 35, 47 at 252;
  (e) only dates whose holds do not overlap: every 3rd, 6th or 12th month,
      each offset, by the ordinary t against Student's t at those dates less
      one;
  and each feature's IC autocorrelation at lags 1 to 6, with what the overlap
  alone gives beside it.
Beside each count, with no pass mark: the count against Student's t at the
dates less one; the spread of the t over the 400 (1.0 where a t is honest);
the |t| that 5% of the 400 are beyond. The exact Student's t (scipy) is given
beside the engine's bar, and (e) is counted against both.

SAID WITH (e): a calendar quarter is not always 63 trading days, so two holds
"that do not overlap" may share a day or two. How many trading days each pair
of neighbouring holds shares is counted from the days and written.

SEEN BEFORE THIS WAS WRITTEN: P1-G7's six counts and spreads; the months
P1-G3 counted at each hold (29, 25, 20); the bar those give (as built 2.2755,
3.0869, 28.542; exact 2.2755, 3.0898, 43.979). NOT SEEN: any IC, t or count
from this seed, on either arm.

No call of any kind: the whole run is inside research.lab.pull.no_network().
One result file, results/p1g7_cause_study.json, never written over.

--smoke: a run of the same path that SHOWS AND WRITES NO FIGURE, to find a
fault in the script before the one draw is made. 3 features from the seed 1
(not the study's), every cell measured, nothing printed but that it ran.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/p1g7_cause_study.py [--smoke]
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull, results  # noqa: E402  (importing the lab puts the price-source guard in place)
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"       # the source is named; only the lab's own price files are read

import json  # noqa: E402
import time  # noqa: E402
from bisect import bisect_left  # noqa: E402
from datetime import date  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from research.lab import calendar, calibration, engine_pin, overlap_study, prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "p1g7_cause_study.json"
GATES = HERE / "results" / "gate_checks.json"
HOLDS = (overlap_study.CONTROL_HOLD, *overlap_study.HOLDS)
STEP = overlap_study.STEP
ARM_A, ARM_B = "A, the real returns", "B, made-up returns"


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def plain(value):
    """A result with every key as text and every date as text, so that it can be written as JSON."""
    if isinstance(value, dict):
        return {str(key): plain(found) for key, found in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [plain(found) for found in value]
    if isinstance(value, float) and value != value:
        return None
    if isinstance(value, (date, Path)):
        return str(value)
    if hasattr(value, "item") and not isinstance(value, (str, bytes)):
        return plain(value.item())
    return value


def say(text: str) -> None:
    print(text, flush=True)


def exact_bar(df: float) -> float | None:
    """The exact two-sided 5% Student's t at `df` degrees of freedom (scipy), or None where there are none."""
    from scipy import stats as scipy_stats

    return float(scipy_stats.t.ppf(0.975, df)) if df > 0 else None


class World:
    """The S&P 500 as the lab has it, as the gate checks read it (gate_checks.World): its calendar, its
    months, its members, the door's loader."""

    def __init__(self):
        self.files = prices.default_files()
        spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
        all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
        self.days = calendar.covered(all_days, last_price_day=prices.last_price_day(self.files))
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", "membership_monthly_sp500.parquet")))
        self.months = [calendar.Month(label, the_day(as_of), the_day(entry))
                       for label, as_of, entry in sorted({(row.month, row.as_of, row.entry) for row in table.itertuples()})]
        grid = {month.label: month for month in calendar.month_grid(self.days)}
        wrong = [month.label for month in self.months if month.label in grid and grid[month.label] != month]
        if wrong:
            raise RuntimeError(f"the membership table's months are not the calendar's: {wrong[:5]}")
        self.members = {label: sorted(rows["key"]) for label, rows in table.groupby("month", sort=True)}
        self.validation = [month for month in self.months if calendar.split_of_month(month.label) == "validation"]
        self.no_return = frozenset(prices.default_no_return_months())
        self._stretches: dict[str, list] = {}
        self.not_loaded: dict[str, str] = {}

    def load_name(self, key: str) -> list:
        if key not in self._stretches:
            try:
                self._stretches[key] = prices.stretches_for(key, self.files)
            except (ValueError, FileNotFoundError) as exc:
                self.not_loaded[key] = f"{type(exc).__name__}: {str(exc)[:140]}"
                self._stretches[key] = []
        return self._stretches[key]


def shared_days(world: World, counted: list, hold: int) -> dict | None:
    """How many trading days two neighbouring holds of the same offset share: 0 where the later one is
    entered on or after the earlier one's last day."""
    k = hold // STEP
    if k <= 1:
        return None
    parts = overlap_study.by_offset({month.entry: 0.0 for month in counted}, {month.entry: month.label for month in counted}, k)
    pairs = []
    for offset, part in enumerate(parts):
        entries = sorted(part)
        for one, other in zip(entries, entries[1:]):
            shared = max(0, bisect_left(world.days, one) + hold - bisect_left(world.days, other))
            pairs.append({"offset": offset, "entered": one.isoformat(), "next_entered": other.isoformat(), "trading_days_shared": shared})
    return {"pairs": len(pairs), "pairs_that_share_a_day": sum(pair["trading_days_shared"] > 0 for pair in pairs),
            "most_days_shared": max((pair["trading_days_shared"] for pair in pairs), default=0),
            "each_that_shares": [pair for pair in pairs if pair["trading_days_shared"] > 0]}


def show(arm: str, kind: str, hold: int, got: dict) -> None:
    bars = got["bars"]
    say(f"{arm} | {kind}, {hold} trading days | dates {got['dates']} ({got['independent_dates']:.2f} independent) | bar as built {bars['as_built']:.3f}"
        f" (exact {bars.get('exact_students_t_at_the_same_degrees_of_freedom')}); at the dates less one {bars['students_t_at_the_dates_less_one']:.3f}")

    def line(name: str, tally: dict) -> None:
        spread = "-" if tally["sd_of_the_t"] is None else f"{tally['sd_of_the_t']:.2f}"
        beyond = "-" if tally["abs_t_that_5pct_are_beyond"] is None else f"{tally['abs_t_that_5pct_are_beyond']:.2f}"
        say(f"      {name:46s} clear {tally['clear']:3d} | at the dates less one {tally['clear_at_students_t_at_the_dates_less_one']:3d} | "
            f"spread {spread} | 5% beyond {beyond} | no t {tally['no_t']}")

    line("(a) the platform's t", got["a_the_platforms_t"])
    line(f"(b) Newey-West as built, lag {got['overlap_lag']}", got["b_newey_west_as_built"])
    if got["overlap_lag"]:
        line(f"(c) equal weights, lag {got['overlap_lag']}", got["c_equal_weights_at_the_overlap_lag"])
        for lag, tally in got["d_newey_west_at_longer_lags"].items():
            line(f"(d) Newey-West, lag {lag}", tally)
        each = got["e_dates_whose_holds_do_not_overlap"]
        say("      (e) dates that do not overlap, by offset: " + "; ".join(
            f"{item['dates']} dates clear {item['clear']}" + (f" (exact bar {item['clear_at_the_exact_bar']})" if "clear_at_the_exact_bar" in item else "")
            + (f" no t {item['no_t']}" if item["no_t"] else "") for item in each["by_offset"]) + f" | mean {each['mean_clear']:.1f}")
    auto = got["autocorrelation_of_the_ic_at_lags_1_to_6"]
    say("      IC autocorrelation, lags 1 to 6, mean: " + ", ".join(f"{value:+.3f}" for value in auto["mean"])
        + " | the overlap alone: " + ", ".join(f"{value:.3f}" for value in auto["the_overlap_alone_gives"]))


def main() -> int:
    started = time.time()
    run = engine_pin.require_pin()
    world = World()
    labels = [month.label for month in world.validation]
    month_of = {month.entry: month.label for month in world.validation}
    say(f"the calendar: {world.days[0]} to {world.days[-1]}; validation months {labels[0]} to {labels[-1]} ({len(labels)})")

    # the returns of arm A, through the door, and the gate's own tables as the check that this is the gate's setting
    gate = json.loads(GATES.read_text(encoding="utf-8"))["gates"]["P1-G7"]
    tables, months_by_hold, counted_months = {}, {}, {}
    for hold in HOLDS:
        table, dropped = calibration.returns_table(world.members, world.validation, world.days, hold, world.load_name, universe="sp500",
                                                   purpose="new_feature", no_return=world.no_return)
        tables[hold] = table
        counted = sorted(set(table["month"]))
        counted_months[hold] = [month for month in world.validation if month.label in counted]
        months_by_hold[hold] = {"counted": len(counted), "first": counted[0], "last": counted[-1], "dropped": dropped, "rows": int(len(table)),
                                "rows_with_a_return": int(table["ret"].notna().sum()),
                                "names_a_date_with_a_return": [int(table.loc[table["ret"].notna(), "date"].value_counts().min()),
                                                               int(table.loc[table["ret"].notna(), "date"].value_counts().max())],
                                "neighbouring_holds_of_one_offset": shared_days(world, counted_months[hold], hold)}
        say(f"   {hold} trading days: {months_by_hold[hold]['counted']} months ({counted[0]} to {counted[-1]}), dropped {dropped}, rows "
            f"{len(table)}, with a return {months_by_hold[hold]['rows_with_a_return']}")
    for hold in (21, 63):
        mine, theirs = months_by_hold[hold], gate["months_by_hold"][str(hold)]
        if (mine["counted"], mine["rows"], mine["rows_with_a_return"]) != (theirs["counted"], theirs["rows"], theirs["rows_with_a_return"]):
            say(f"STOP: at {hold} trading days the returns table is not the gate's own: {mine} against {theirs}. Nothing is measured.")
            return 2

    smoke = "--smoke" in sys.argv[1:]
    seed, n_features = (1, 3) if smoke else (overlap_study.SEED, overlap_study.N_FEATURES)
    drawn = calibration.draw(seed, n_features, labels, world.members)
    say(f"one draw from the seed {seed}: {n_features} features x {len(labels)} months x {len(drawn.names)} names"
        + (" (SMOKE: no figure is shown or written)" if smoke else ""))

    # the made-up days of arm B: every trading day after the first entry day, to the last day of any counted hold
    first = bisect_left(world.days, world.validation[0].entry)
    name_at = {key: j for j, key in enumerate(drawn.names)}
    place = {hold: (np.asarray([bisect_left(world.days, day) - first for day in tables[hold]["date"]], dtype="int64"),
                    np.asarray([name_at[key] for key in tables[hold]["key"]], dtype="int64")) for hold in HOLDS}
    n_days = max(int(place[hold][0].max()) + hold for hold in HOLDS)

    def made_up(hold: int):
        entry_at, names_at = place[hold]
        real = tables[hold]["ret"].to_numpy(dtype="float64")
        return lambda i: overlap_study.made_up_returns(
            overlap_study.made_up_cumulative(seed, i, n_days, len(drawn.names)), entry_at, names_at, hold, real)

    arms: dict = {ARM_A: {}, ARM_B: {}}
    for arm in (ARM_A, ARM_B):
        for hold in HOLDS:
            for kind in calibration.KINDS:
                series = overlap_study.ic_series(drawn, kind, tables[hold], ret_of=made_up(hold) if arm == ARM_B else None)
                got = overlap_study.measures(series, month_of, step=STEP, horizon=hold, exact=exact_bar)
                arms[arm][f"{kind}, {hold} trading days"] = got
                if not smoke:
                    show(arm, kind, hold, got)
    if smoke:
        json.dumps(plain(arms))                              # the result must be writable
        say(f"SMOKE: ran; {sum(len(cells) for cells in arms.values())} cells measured in {round((time.time() - started) / 60, 1)} min; "
            "nothing shown, nothing written")
        return 0

    result = {
        "run": run, "rule": "this script's docstring, research/CHANGELOG.md ('a fresh session, 12:30pm') and the registry's "
                            "decisions_added_8_dec_2026, all committed before the run",
        "what_this_is": "a study of the tool on noise: no pass mark, no accepted range, no rule changed, no remedy put forward",
        "seed": overlap_study.SEED, "features": overlap_study.N_FEATURES, "step": STEP, "holds": list(HOLDS),
        "months": [labels[0], labels[-1]], "n_months": len(labels), "names_drawn_for": len(drawn.names),
        "months_by_hold": months_by_hold, "made_up_trading_days": n_days,
        "the_returns_tables_at_21_and_63_days_are_the_gates_own": True,
        "arms": arms,
        "p1_g7_for_comparison": {"seed": gate["seed"], "the_six_counts": gate["the_six_counts"]},
        "names_the_lab_could_not_load": dict(world.not_loaded),
        "minutes": round((time.time() - started) / 60, 1),
    }
    results.write_new(OUT, plain(result), default=str)
    guard.assert_scratch(paths.scratch_db())
    say(f"wrote {OUT.name} | {result['minutes']} min")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
