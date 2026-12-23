"""The spin-offs left "as is" whose new company's first bar is BEFORE the listed
day: what the saved answers hold, and what the listed day's close would give.
NOT THE REGISTERED CHECK: a measurement for the owner's ruling. Written and
committed before it is run. NO CALL: it reads the answers saved by
spin_off_as_is_first_closes.py on 8 Dec 2026.

WHY. The check written on 7 Dec says the new company's FIRST BAR must be the
listed day; a first bar on any other day gives no factor. For three events
(CUZ on 7 October 2016, MET on 7 August 2017, and the Dow distribution of 2
April 2019 under DD and DWDP) the answer's first bar is earlier, so the
registered comparison gives them NO FACTOR (results/
spin_off_as_is_first_closes.json). The rules say a suggestion is measured
before it is put to the owner. This measures the one thing a ruling would turn on.

WHAT IS SHOWN for each such event, nothing more:
  - every bar of the answer: its day, close as traded and volume;
  - the bars before the listed day: how many, and their volume against the
    listed day's;
  - WHAT THE LISTED DAY'S CLOSE WOULD GIVE if it were used: the engine's
    factor, parent's close / (parent's close + rate x that close), and that
    factor times the table's list factor.
WHY there are bars before the day is NOT read here and nothing is claimed
about it: that needs a filing and a sentence. Nothing is applied to a series
and no ruling is made. Closes on one day are read: no price change, no
return, no score.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/spin_off_as_is_bars_before_the_day.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())      # no key is read

import csv  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin, prices, results, split_lists  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "spin_off_as_is_bars_before_the_day.json"
CHECKED = HERE / "results" / "spin_off_as_is_first_closes.json"
TERMS = HERE / "spin_off_terms_as_is.csv"
PULL = "phase1_spin_off_closes"


def main() -> int:
    checked = json.loads(CHECKED.read_text(encoding="utf-8"))
    no_factor = {(row["key"], row["day"]) for row in checked["each"] if row["the_engines_spin_off_factor"] is None}
    with open(TERMS, encoding="utf-8", newline="") as handle:
        terms = [row for row in csv.DictReader(handle) if (row["key"], row["day"]) in no_factor]
    list_factor = {(row["key"], row["day"]): row["list_factor"] for row in checked["each"]}
    files = prices.default_files()
    folder = paths.raw("alpaca", PULL)
    out = []
    for row in sorted(terms, key=lambda item: (item["day"], item["key"])):
        key, day = row["key"], row["day"]
        answer = json.loads((folder / f"{row['new_symbol']}.json").read_text(encoding="utf-8"))
        bars = [{"day": d, "close": close, "volume": volume} for d, close, volume in answer["rows"]]
        on_day = next((bar for bar in bars if bar["day"] == day), None)
        before = [bar for bar in bars if bar["day"] < day]
        parent = {d.isoformat(): close for d, close, _ in prices.own_bars(key, files)}.get(day)
        rate = split_lists._ratio(row["rate_per_share_after_the_day"])
        factor = split_lists.spin_off_factor(parent, [(rate, on_day["close"])]) if parent and on_day else None
        product = None if factor is None else factor * float(list_factor[(key, day)])
        item = {"key": key, "day": day, "new_symbol": row["new_symbol"], "asked": {k: answer[k] for k in ("asked_from", "asked_to", "asof", "adjustment")},
                "bars": bars, "first_bar": bars[0]["day"] if bars else None, "bars_before_the_listed_day": len(before),
                "volume_before_the_day": [bar["volume"] for bar in before], "volume_on_the_day": on_day["volume"] if on_day else None,
                "parents_close_on_the_day": parent, "rate_per_share_after_the_day": rate,
                "NOT_THE_REGISTERED_CHECK_what_the_listed_days_close_would_give": {
                    "close_on_the_day": on_day["close"] if on_day else None, "the_engines_factor": factor,
                    "list_factor": float(list_factor[(key, day)]), "the_engines_factor_times_the_list_factor": product,
                    "would_differ_by_more_than_1pct": None if product is None else bool(abs(product - 1.0) > 0.01)}}
        out.append(item)
        would = item["NOT_THE_REGISTERED_CHECK_what_the_listed_days_close_would_give"]
        print(f"{key:5s} {day} {row['new_symbol']:4s} first bar {item['first_bar']} | bars before the day {len(before)} "
              f"(volume {item['volume_before_the_day']}; on the day {item['volume_on_the_day']}) | closes {[bar['close'] for bar in bars]}")
        if factor is not None:
            print(f"      NOT THE REGISTERED CHECK: the day's close {would['close_on_the_day']} would give the engine's factor {factor:.4f}; "
                  f"times the list factor {product:.4f}")
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "a measurement for the owner's ruling, not the registered check; no call; nothing is applied to a series",
                            "events_with_no_factor_by_the_registered_check": sorted(f"{key} {day}" for key, day in no_factor), "each": out}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
