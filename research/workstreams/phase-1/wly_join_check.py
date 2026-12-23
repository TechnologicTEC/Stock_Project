"""WLY: is the price continuous across the join of its two pieces? (the owner, 4 Dec
2026: cross it, on the same SEC company number and share class, after a
price-continuity check at the join, tolerance written down first, as for BMS.)

John Wiley & Sons class A traded as JW.A to 31 March 2022 and as WLY from 1
April 2022. The earlier piece was asked as JW.A; the first pull's WLY file
starts on 1 April 2022. The join is in 2022, so this is not a return dated
before September 2021. The script reads the closes of two days, 31 March and
1 April 2022, for this one name, and nothing else.

The rule was written in research/LOG.md and committed before either close was
opened:
  1. the raw close of 1 April 2022 is within 5% of the raw close of 31 March;
  2. the split factor (split-adjusted close / raw close, the same day) is the
     same on the two days, to four decimal places.
Both must hold. If either fails: STOP and bring the owner the figures.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/wly_join_check.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin  # noqa: E402
from research.lab0 import past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "wly_join_check.json"
LAST_OF_EARLIER, FIRST_OF_LATER = "2022-03-31", "2022-04-01"
TOLERANCE = 0.05                 # LOG.md, logged before the closes were read
FACTOR_PLACES = 4


def close_on(folder: str, kind: str, day: str) -> float:
    path = paths.must_exist(paths.raw("alpaca", folder, kind) / f"{past_prices.file_stem('WLY')}.json")
    found = [row[1] for row in json.loads(path.read_text(encoding="utf-8"))["rows"] if row[0] == day]
    if len(found) != 1:
        raise SystemExit(f"WLY: {len(found)} bar(s) dated {day} in {folder}/{kind} where exactly one was expected")
    return float(found[0])


def main() -> int:
    earlier_raw = close_on("phase1_2016_earlier", "raw", LAST_OF_EARLIER)
    later_raw = close_on("phase1_2016", "raw", FIRST_OF_LATER)
    earlier_split = close_on("phase1_2016_earlier", "split", LAST_OF_EARLIER)
    later_split = close_on("phase1_2016", "split", FIRST_OF_LATER)

    change = later_raw / earlier_raw - 1
    factors = (round(earlier_split / earlier_raw, FACTOR_PLACES), round(later_split / later_raw, FACTOR_PLACES))
    within = abs(change) <= TOLERANCE
    same_factor = factors[0] == factors[1]
    passed = within and same_factor
    out = {"run": engine_pin.stamp(), "name": "WLY",
           "rule": {"tolerance": TOLERANCE, "factor_places": FACTOR_PLACES, "logged_in": "research/LOG.md, before the run"},
           "raw_close": {LAST_OF_EARLIER: earlier_raw, FIRST_OF_LATER: later_raw},
           "change": round(change, 6), "within_tolerance": within,
           "split_factor": {LAST_OF_EARLIER: factors[0], FIRST_OF_LATER: factors[1]}, "same_split_factor": same_factor,
           "the_join_passes": passed}
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())
    print(f"WLY raw close {LAST_OF_EARLIER}: {earlier_raw} | {FIRST_OF_LATER}: {later_raw} | change {change:+.4%} "
          f"| within {TOLERANCE:.0%}: {within}")
    print(f"split factor {LAST_OF_EARLIER}: {factors[0]} | {FIRST_OF_LATER}: {factors[1]} | the same: {same_factor}")
    print(f"THE JOIN PASSES: {passed}")
    print(f"wrote {OUT}")
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
