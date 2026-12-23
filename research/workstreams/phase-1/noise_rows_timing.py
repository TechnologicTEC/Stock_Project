"""(e) Noise bars for the harness's other rows: WHAT THEY WOULD COST by the
harness's own functions, timed on MADE-UP NUMBERS before anything is built.
(the owner, 10 Dec 2026: "(e) noise bars for the harness's other rows (Phase 2
needs them)"; RULES.md: measure a suggestion before it is put to him.)
Written and committed before it is run. A TIMING, NOT A RESULT: no file of
the lab's data is read, no price, no return, no score. Nothing is built.

TODAY (research.lab.harness, both bars, 8 Dec 2026) only the headline rank IC
has a noise bar: 4,000 sticky noise features, each put through the harness's
own functions (research.lab.calibration.summaries: "the direct path"). Every
other row keeps its t and its Student's bar and reads "no verdict: no noise
bar".

WHAT IS TIMED: one noise feature through the harness's own function for each
row, on a made-up table the size of one index over the validation months
(500 names, 31 months, 11 sectors, a market cap and two controls, all random
numbers from a fixed seed), 20 features a row, and the time for 4,000 at
that rate:
  the headline                         stats.ic_by_date, stats.summarise
  by split, block, market direction    stats.by_group on the headline's ICs
  sector-neutral, size-neutral         stats.neutral, then stats.ic_by_date
  by sector                            stats.ic_by_sector
  incremental                          stats.residual, then stats.ic_by_date
The times are this computer's on the day and vary from run to run: they are
for choosing a design, not for holding anything to.

    python research/workstreams/phase-1/noise_rows_timing.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import time  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from research.lab import engine_pin, placebo, results, stats  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "noise_rows_timing.json"
SEED, NAMES, MONTHS, SECTORS, TIMED = 20261211, 500, 31, 11, 20
NOISE_FEATURES = placebo.BLOCKS * placebo.BLOCK


def main() -> int:
    rng = np.random.default_rng(SEED)
    days = [date(2021, 11, 1) + timedelta(days=30 * m) for m in range(MONTHS)]
    table = pd.DataFrame([{"month": f"m{m:02d}", "date": days[m], "key": f"N{j:03d}", "ret": float(rng.standard_normal()),
                           "sector": f"S{j % SECTORS}", "market_cap": float(np.exp(rng.standard_normal() + 10.0)),
                           "control:a": float(rng.standard_normal()), "control:b": float(rng.standard_normal())}
                          for m in range(MONTHS) for j in range(NAMES)])
    table["size_group"] = stats.size_groups(table)
    sticky = rng.standard_normal((TIMED, NAMES))
    at = np.asarray([int(key[1:]) for key in table["key"]])
    group_of = {day: ("first" if n % 2 else "second") for n, day in enumerate(days)}

    def clock(what) -> float:
        frames = []
        for i in range(TIMED):
            base = table.copy()
            base["value"] = sticky[i, at]
            frames.append(base)
        started = time.perf_counter()
        for base in frames:
            what(base)
        return (time.perf_counter() - started) / TIMED

    headline_ics = stats.ic_by_date(table.assign(value=sticky[0, at]))
    rows = {
        "the headline": clock(lambda base: stats.summarise(stats.ic_by_date(base), step=21, horizon=21)),
        "by split, block and market direction, from the headline's ICs": clock(
            lambda base: [stats.by_group(headline_ics, group_of, step=21, horizon=21) for _ in range(3)]),
        "sector-neutral": clock(lambda base: stats.summarise(stats.ic_by_date(stats.neutral(base, by="sector")[0]), step=21, horizon=21)),
        "size-neutral": clock(lambda base: stats.summarise(stats.ic_by_date(stats.neutral(base, by="size_group")[0]), step=21, horizon=21)),
        "by sector": clock(lambda base: {sector: stats.summarise(found, step=21, horizon=21) for sector, found in stats.ic_by_sector(base).items()}),
        "incremental, two controls": clock(
            lambda base: stats.summarise(stats.ic_by_date(stats.residual(base, controls=["control:a", "control:b"])), step=21, horizon=21)),
    }
    each = {name: {"seconds_a_feature": seconds, "minutes_for_the_noise_features": NOISE_FEATURES * seconds / 60.0} for name, seconds in rows.items()}
    other = sum(found["minutes_for_the_noise_features"] for name, found in each.items() if name != "the headline")
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "a timing on made-up numbers, for choosing a design; not a result; nothing of the lab's data is read",
           "made_up_table": {"names": NAMES, "months": MONTHS, "sectors": SECTORS, "features_timed_a_row": TIMED, "seed": SEED},
           "noise_features": NOISE_FEATURES, "each_row": each,
           "minutes_one_hold": {"the_headline_as_today": each["the headline"]["minutes_for_the_noise_features"], "every_other_row": other,
                                "together": each["the headline"]["minutes_for_the_noise_features"] + other}}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for name, found in each.items():
        print(f"   {name}: {1000 * found['seconds_a_feature']:.0f} ms a feature | {NOISE_FEATURES:,} features: {found['minutes_for_the_noise_features']:.1f} minutes")
    print(f"one hold, one index, one feature under test: the headline as today {out['minutes_one_hold']['the_headline_as_today']:.0f} minutes; "
          f"every other row {other:.0f} more | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
