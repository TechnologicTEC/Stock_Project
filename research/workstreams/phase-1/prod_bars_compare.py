"""What do production's stored bars show for CR and SW? (the owner, 7 Dec 2026,
11pm: "For CR and SW, run the comparison again reading production's stored
rows through prod_read only, with no engine price call at all. Add to the
Phase 4 list only what that read shows.") Written and committed before it is
run.

THIS REPLACES the first version of this script, which asked the engine for
bars with no price source named and so fetched from Yahoo Finance. That
version is kept beside this one as prod_bars_compare_first_version.py.txt
(it cannot be run by mistake) and its result as
results/prod_bars_compare_run1.json, which is NOT TO BE USED.

NO CALL OF ANY KIND IS MADE HERE, AND NONE CAN BE: the whole run is inside
research.lab.pull.no_network(), and no price function of the engine is
imported. It reads two things from disk:
  PRODUCTION   the rows prod_bars_read.py read through research.lab0
               .prod_read at 09:14 UTC on 7 Dec 2026 and saved
               (raw/prod_bars/2026-12-07/<TICKER>.json). No new statement is
               sent: those rows are what production stored then.
  THE LAB      the lab's own price files for the keys CR, SW and WRK: the
               split-adjusted closes and the closes as traded of the first
               pull's file, and which days the lab's rulings call the key's
               own (research.lab.prices.own_bars).
Decision B for Q and SKYD is settled by his word from the read and is only
restated in the result: P1-G1 hands the engine Q's bars from 3 November 2025
and SKYD's from 7 August 2025.

LEVELS ONLY: a close on a day in one place against the close of the SAME day
in another; "the same" is within a hundredth of a cent. Reported for CR and
SW:
  - production's first and last stored day and its number of bars;
  - how many stored bars fall on days the lab rules are NOT the key's own
    (before 4 April 2023 for CR; before 8 July 2024 for SW);
  - on those days, how many of production's closes are the close of the same
    day in the lab's file for the key, split-adjusted and as traded; and for
    SW, in the lab's WRK file (the same day's close as traded): that is what
    would show whose bars they are;
  - the closes production holds on the last trading day before the pass and
    on the day of it (3 and 4 April 2023; 5 and 8 July 2024), beside the
    lab's. Both passes are after September 2021. No return is computed.

WHAT GOES ON THE PHASE 4 LIST: a ticker goes on only if production's STORE
holds bars on days the lab rules are another company's. What the monthly job
may fetch from Alpaca on top of its store, for days the store lacks, is NOT
shown by this read and is said so.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/prod_bars_compare.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import engine_pin, paths, prices, pull, results  # noqa: E402
from research.lab0 import guard, past_prices  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "prod_bars_compare.json"
READ = HERE / "results" / "prod_bars_read.json"
SAME_WITHIN = 0.0001
PASSES = {"CR": {"first_own_day": "2023-04-04", "around": ("2023-04-03", "2023-04-04"), "other": None},
          "SW": {"first_own_day": "2024-07-08", "around": ("2024-07-05", "2024-07-08"), "other": "WRK"}}
SETTLED = {"Q": "bars only from 2025-11-03", "SKYD": "bars only from 2025-08-07"}


def same(one: dict, other: dict, days) -> dict:
    shared = [day for day in days if day in one and day in other]
    differ = [day for day in shared if abs(one[day] - other[day]) > SAME_WITHIN]
    return {"days_in_both": len(shared), "same_close": len(shared) - len(differ), "differ": len(differ),
            "first_differ": differ[0] if differ else None, "last_differ": differ[-1] if differ else None}


def lab_closes(key: str, kind: str, files) -> dict:
    rows = json.loads((files.first / kind / f"{past_prices.file_stem(key)}.json").read_text(encoding="utf-8"))["rows"]
    return {row[0]: float(row[1]) for row in rows if row[1]}


def main() -> int:
    read = json.loads(READ.read_text(encoding="utf-8"))
    files = prices.default_files()
    each, phase_4 = {}, []
    for ticker, about in read["each"].items():
        saved = json.loads(paths.must_exist(paths.raw(*about["saved_as"].split("/")[1:])).read_text(encoding="utf-8"))
        production = {row["date"][:10]: float(row["close"]) for row in saved["rows"] if row["source"] == "alpaca"}
        days = sorted(production)
        got = {"production": {"bars": len(days), "first_day": days[0], "last_day": days[-1], "sources": sorted({row["source"] for row in saved["rows"]})}}
        if ticker in SETTLED:
            got["what_p1_g1_hands_the_engine"] = SETTLED[ticker]
            got["the_stores_first_day_is_that_day"] = days[0] == SETTLED[ticker][-10:]
        if ticker in PASSES:
            about_pass = PASSES[ticker]
            own = {day.isoformat() for day, _, _ in prices.own_bars(ticker, files)}
            not_own = [day for day in days if day < about_pass["first_own_day"]]
            split, raw = lab_closes(ticker, "split", files), lab_closes(ticker, "raw", files)
            got.update({"the_labs_first_own_day": min(own),
                        "stored_bars_on_days_the_lab_rules_not_the_keys_own": len(not_own),
                        "first_of_them": not_own[0] if not_own else None, "last_of_them": not_own[-1] if not_own else None,
                        "on_those_days_against_the_labs_split_adjusted_file": same(production, split, not_own),
                        "on_those_days_against_the_labs_closes_as_traded": same(production, raw, not_own),
                        "on_the_keys_own_days_against_the_labs_split_adjusted_file": same(production, split, [d for d in days if d in own]),
                        "closes_at_the_pass": {day: {"production": production.get(day), "the_labs_split_adjusted": split.get(day),
                                                     "the_labs_as_traded": raw.get(day)} for day in about_pass["around"]}})
            if about_pass["other"]:
                other_raw = lab_closes(about_pass["other"], "raw", files)
                got[f"on_those_days_against_the_labs_{about_pass['other']}_file_as_traded"] = same(production, other_raw, not_own)
            if not_own:
                phase_4.append(ticker)
        each[ticker] = got
        print(f"{ticker}: {json.dumps(got)}")
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "the_read": {"file": READ.name, "read_at_utc": read["read_at_utc"], "statements_sent_then": read["statements_sent"]},
                            "calls_made_by_this_script": 0, "same_close_within": SAME_WITHIN, "each": each,
                            "goes_on_the_phase_4_list": phase_4,
                            "not_shown_by_this_read": "what the monthly job fetches from Alpaca for days production's store lacks"})
    guard.assert_scratch(paths.scratch_db())
    print(f"goes on the Phase 4 list: {phase_4} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                                # no call of any kind can be made from here
        raise SystemExit(main())
