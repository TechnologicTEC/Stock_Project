"""WRK's Ingevity day (16 May 2016) through the loader (the owner, 7 Dec 2026:
"Confirm the WRK key's own series treats Ingevity's spin-off (16 May 2016)
the same way as the other spin-offs."). Written and committed before it is
run.

LEVELS ONLY. NO RETURN AND NO SCORE IS COMPUTED. An adjusted close is
compared with the close as traded on the same day, on two days of May 2016.

WHAT WAS DONE ALREADY. The price-series door was checked on this row on 7 Dec
(results/price_door_level_check.json: after the fix, WRK's split-adjusted
close of 13 May 2016 is 38.240297, where the close as traded times the
engine's factor for Ingevity gives 38.240314). The record of that evening
says the row "is read again through the loader once that is built". This is
that reading: what research.lab.loader.Lab HANDS THE ENGINE for WRK.

THE RULE. The loader is asked for WRK on 16 May 2016 (the day of the
spin-off) and on 31 May 2016. With B = 13 May 2016, the last traded day
before, and E = 16 May 2016:
  1. the close handed for B must equal
       (the close as traded on B) x (the engine's spin-off factor for the day,
       results/spin_off_first_closes.json) x (the split-adjusted close of E /
       the close as traded on E)
     within what rounding each of the four closes to a cent allows (each may
     be off by half a cent), worked out for the row and no wider: the rule
     of the door's own level check;
  2. it must be the door's figure in results/price_door_level_check.json to
     0.000001 (the loader hands on what the door makes; it does not make its
     own);
  3. the close handed for E is the split-adjusted file's own close of E, and
     the close as traded handed with it is the raw file's;
  4. NO CUT: the bars handed on 16 May and on 31 May begin with the name's
     first bar (4 January 2016) and include B: a spin-off's factor is applied
     to the closes, and the series is not cut at the day ("the same way as
     the other spin-offs" with a factor: the door's level check found every
     one of them treated so);
  5. nothing dated after the day asked for is handed over.
PASS: all five, on both days. ANYTHING ELSE: STOP, and bring the owner the row.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/wrk_ingevity_loader_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import loader, paths, prices, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from datetime import date  # noqa: E402

from research.lab import engine_pin  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "wrk_ingevity_loader_check.json"
KEY, B, E = "WRK", date(2016, 5, 13), date(2016, 5, 16)
ASKED = (date(2016, 5, 16), date(2016, 5, 31))
FIRST_BAR = date(2016, 1, 4)


def main() -> int:
    files = prices.default_files()
    factor = prices.spin_off_factors(files.spin_off_factors)[KEY][E]
    door = next(row for row in json.loads((HERE / "results" / "price_door_level_check.json").read_text(encoding="utf-8"))["each"]
                if row["key"] == KEY and row["day"] == E.isoformat())
    raw = {day: close for day, close, _ in prices.own_bars(KEY, files)}
    source = loader.Lab(files, today={}, earlier={}, carried=set(), facts_of=lambda cik: None, profile_of=lambda key, cik: None)
    each, passes = [], True
    for as_of in ASKED:
        handed = source.name(KEY, as_of, as_of)
        closes = handed.prices["close"]
        adjusted_e = float(closes[E])
        expected = raw[B] * factor * adjusted_e / raw[E]
        allowed = 0.005 * (factor * adjusted_e / raw[E] + raw[B] * factor / raw[E] + raw[B] * factor * adjusted_e / raw[E] ** 2 + 1.0)
        got = float(closes[B])
        one = abs(got - expected) <= allowed
        two = abs(got - float(door["split_adjusted"]["after_the_fix_the_day_before"])) <= 1e-6
        three = abs(adjusted_e - float(door["split_adjusted"]["before_the_fix"]["the_day"])) <= 1e-9 and (
            as_of != E or handed.raw_close == raw[E])
        four = closes.index[0] == FIRST_BAR and B in closes.index and handed.notes.get("cut_before") is None
        five = max(closes.index) <= as_of
        try:
            loader.check_nothing_after(handed)
        except loader.HandedOverLate:
            five = False
        each.append({"asked_for": as_of.isoformat(), "bars_handed": int(len(closes)), "first_bar_handed": closes.index[0].isoformat(),
                     "last_bar_handed": max(closes.index).isoformat(), "close_as_traded": {"13_may": raw[B], "16_may": raw[E]},
                     "the_engines_factor_for_the_day": factor, "close_handed_for_13_may": got, "expected": expected,
                     "gap": abs(got - expected), "rounding_allows": allowed, "the_doors_figure_of_7_dec": door["split_adjusted"]["after_the_fix_the_day_before"],
                     "close_handed_for_16_may": adjusted_e, "close_as_traded_handed_with_it": handed.raw_close,
                     "how_the_bars_before_end": handed.notes.get("cut_before"),
                     "1_equal_within_rounding": one, "2_the_doors_figure": two, "3_the_day_itself_unchanged": three, "4_no_cut": four,
                     "5_nothing_later": five})
        passes = passes and one and two and three and four and five
        print(f"asked for {as_of}: {len(closes)} bars, {closes.index[0]} to {max(closes.index)} | close handed for 13 May {got:.6f}, expected "
              f"{expected:.6f} (gap {abs(got - expected):.6f}, rounding allows {allowed:.5f}) | the door's figure {door['split_adjusted']['after_the_fix_the_day_before']} | "
              f"16 May handed {adjusted_e} | 1 {one} 2 {two} 3 {three} 4 {four} 5 {five}", flush=True)
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "levels only: what the loader hands the engine for WRK around Ingevity's spin-off; no return, no score",
                            "each": each, "passes": passes}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"{'PASSES' if passes else 'DOES NOT PASS: STOP'} | wrote {OUT.name}")
    return 0 if passes else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
