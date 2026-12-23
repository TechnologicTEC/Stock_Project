"""WHAT MOVES when Varex's and DT Midstream's days take the engine's factor,
and WHETHER TECHNIPFMC HAS MEMBER MONTHS WHOSE MOMENTUM READS ACROSS ITS DAY:
a count FROM DAYS ALONE, made before any series is changed. (the owner, 10 Dec
2026: "Varex and DT Midstream: yes, the 3 calls, before the test ... the
engine's factor goes into both series, and the step in Alpaca's own adjusted
series is taken out. Count what moves, record it under WS00-H2016, build,
level check. Technip Energies: if TechnipFMC has member months whose momentum
reads across its day, apply the step Alpaca's own adjusted series carries to
the closes used for momentum; otherwise record it by the materiality rule.")
Written and committed before it is run.

THE THREE DAYS are spin-offs of WS00-H2016's window that are in NO list of
the lab's (results/steps_2016_2021_filings.json, read on 8 Dec): on each the
split-adjusted file carries no factor and the fully adjusted file carries a
step, Alpaca's own adjustment.
  VAR  30 January 2017   Varex Imaging (VREX)       the engine's factor
  DTE  1 July 2021       DT Midstream (DTM)         the engine's factor
  FTI  16 February 2021  Technip Energies (Paris)   no first close; the
                                                    series' own step
The engine's factor of VAR and DTE is read from
results/spin_off_no_list_first_closes.json (the pull of 10 Dec). An event
with no factor there (its close did not pass its check) STOPS this script:
nothing is applied for it and it is brought to the owner.

WHAT WOULD BE DONE TO A SERIES, for the closes BEFORE the day:
  VAR, DTE  the split-adjusted closes (momentum, the price in the market
            cap) x the engine's factor; the fully adjusted closes (returns)
            x the engine's factor x the step the fully adjusted file carries
            on the day (Alpaca's own adjustment out, the engine's in)
  FTI       ONLY IF a member month's momentum looks back over the day: the
            split-adjusted closes / the step the fully adjusted file carries
            on the day; the fully adjusted closes are not touched
The steps are LEVELS, measured in the lab's own files by
research.lab.prices.series_step. The split-adjusted file must carry no step
on the day (1 to within 5e-5), or STOP: the day would be in a list after all.
A cash dividend of the parent with that ex-day would sit inside the fully
adjusted step: the saved list of cash dividends is read for one and it is
said. With one, nothing can be taken out as "the step": brought to the owner.

WHAT IS COUNTED, for each day and in all, members only, by the calendar (the
rule and the functions of as_is_moves_count.py, 8 Dec):
  HOLDS      member months whose hold of 21, 63, 126 or 252 trading days has
             the day after its entry day and on or before its last day
  MOMENTUM   member months whose twelve-month momentum looks back over the
             day (the engine's own look-back,
             engine.screener.MOMENTUM_LOOKBACK_DAYS)
each split at 1 September 2021 by the month's entry day: before it is
WS00-H2016's window, from it the years already measured. The months are
listed.

No return is read and no score. No call: the whole run is inside
research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/no_list_moves_count.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from bisect import bisect_left  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from engine import screener  # noqa: E402
from research.lab import calendar, engine_pin, prices, results  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "no_list_moves_count.json"
CLOSES = HERE / "results" / "spin_off_no_list_first_closes.json"
DIVIDENDS = "cash_dividends_2016-01-01_to_2026-11-30.json"
LOCK = date(2021, 9, 1)
HOLDS = (21, 63, 126, 252)
INDEXES = ("sp500", "sp400")
ENGINE, OWN_STEP = "the engine's factor", "the series' own step, for momentum only"
NO_STEP_WITHIN = 5e-5
# (key, day, the new company, what would be done)
DAYS = (("VAR", "2017-01-30", "Varex Imaging (VREX)", ENGINE), ("DTE", "2021-07-01", "DT Midstream (DTM)", ENGINE),
        ("FTI", "2021-02-16", "Technip Energies (listed in Paris)", OWN_STEP))


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def by_lock(days: list[date]) -> dict:
    return {"before_1_september_2021": sum(day < LOCK for day in days), "from_1_september_2021": sum(day >= LOCK for day in days)}


def main() -> int:
    pulled = {(event["key"], event["day"]): event for event in json.loads(paths.must_exist(CLOSES).read_text(encoding="utf-8"))["each"]}
    no_factor = [(key, day) for key, day, _, kind in DAYS if kind == ENGINE and (pulled.get((key, day)) or {}).get("the_engines_spin_off_factor") is None]
    if no_factor:
        print(f"STOP: no engine's factor in {CLOSES.name} for {no_factor}. Nothing is counted; nothing is applied for it. For the owner.")
        return 2

    files = prices.default_files()
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    market = calendar.covered(all_days, last_price_day=prices.last_price_day(files))
    look_back = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}
    listed = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", DIVIDENDS)).read_text(encoding="utf-8"))["rows"]

    rows, stops = [], []
    for key, text, company, kind in DAYS:
        day = date.fromisoformat(text)
        step = prices.series_step(key, day, files)
        if step is None:
            stops.append(f"{key} {text}: the day is not one of the key's own traded days, or has no own bar before it")
            continue
        if abs(step["split_adjusted_step"] - 1.0) > NO_STEP_WITHIN:
            stops.append(f"{key} {text}: the split-adjusted file carries a step of {step['split_adjusted_step']:.6f} on the day")
        dividends = [float(row["rate"]) for row in listed if row["symbol"] == key and str(row["ex_date"])[:10] == text]
        full = step["fully_adjusted_step"]
        if kind == ENGINE:
            engine = float(pulled[(key, text)]["the_engines_spin_off_factor"])
            split_by, full_by = engine, engine * full
        else:
            engine, split_by, full_by = None, 1.0 / full, 1.0
        holds = {index: {hold: [] for hold in HOLDS} for index in INDEXES}
        momentum, member_months = {index: [] for index in INDEXES}, {index: 0 for index in INDEXES}
        for index in INDEXES:
            mine = members[index][members[index]["key"] == key]
            member_months[index] = int(len(mine))
            for got in mine.itertuples():
                as_of, entry = the_day(got.as_of), the_day(got.entry)
                if as_of - look_back < day <= as_of:
                    momentum[index].append(entry)
                at = bisect_left(market, entry)
                for hold in HOLDS:
                    if at + hold < len(market) and entry < day <= market[at + hold]:
                        holds[index][hold].append(entry)
        rows.append({"key": key, "day": text, "new_company": company, "what_would_be_done": kind,
                     "the_day_before": step["the_day_before"], "close_as_traded_the_day_before": step["close_as_traded_the_day_before"],
                     "close_as_traded_on_the_day": step["close_as_traded_on_the_day"], "file_that_holds_the_day": step["piece"],
                     "the_step_the_fully_adjusted_file_carries": full, "the_step_the_split_adjusted_file_carries": step["split_adjusted_step"],
                     "a_cash_dividend_of_the_parent_with_that_ex_day": dividends, "the_engines_factor": engine,
                     "the_series_own_factor_one_over_its_step": 1.0 / full,
                     "split_adjusted_closes_before_the_day_would_be_multiplied_by": split_by, "split_adjusted_by_pct": 100.0 * (split_by - 1.0),
                     "fully_adjusted_closes_before_the_day_would_be_multiplied_by": full_by, "fully_adjusted_by_pct": 100.0 * (full_by - 1.0),
                     "member_months_of_the_key": member_months,
                     "holds_that_contain_the_day": {index: {str(hold): by_lock(found) for hold, found in holds[index].items()} for index in INDEXES},
                     "holds_that_contain_the_day_months": {index: {str(hold): [str(d) for d in found] for hold, found in holds[index].items()} for index in INDEXES},
                     "momentum_months_that_look_back_over_the_day": {index: by_lock(momentum[index]) for index in INDEXES},
                     "momentum_months": {index: [str(d) for d in momentum[index]] for index in INDEXES}})

    technip = next((row for row in rows if row["key"] == "FTI"), None)
    technip_months = sum(len(found) for found in technip["momentum_months"].values()) if technip else None
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "a count from days alone, before any series is changed, and the steps the files carry (levels); no return and no score is read",
           "the_momentum_look_back_in_days": screener.MOMENTUM_LOOKBACK_DAYS, "stops": stops,
           "technipfmc_member_months_whose_momentum_looks_back_over_its_day": technip_months,
           "technipfmc_takes_the_series_own_step_for_momentum": bool(technip_months) if technip_months is not None else None,
           "each": rows}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"days: {len(rows)} | the momentum look-back: {screener.MOMENTUM_LOOKBACK_DAYS} days")
    for row in rows:
        held = {index: [row["holds_that_contain_the_day"][index][str(hold)]["before_1_september_2021"] for hold in HOLDS] for index in INDEXES}
        later = {index: [row["holds_that_contain_the_day"][index][str(hold)]["from_1_september_2021"] for hold in HOLDS] for index in INDEXES}
        print(f"   {row['key']:4s} {row['day']} {row['new_company']} | as traded {row['close_as_traded_the_day_before']} -> {row['close_as_traded_on_the_day']} | "
              f"the fully adjusted file's step {row['the_step_the_fully_adjusted_file_carries']:.4f}, the split-adjusted file's "
              f"{row['the_step_the_split_adjusted_file_carries']:.4f} | a dividend of the parent that day: "
              f"{row['a_cash_dividend_of_the_parent_with_that_ex_day'] or 'none'} | {row['what_would_be_done']}"
              + (f" {row['the_engines_factor']:.4f}" if row["the_engines_factor"] is not None else "")
              + f" | split-adjusted closes before the day x {row['split_adjusted_closes_before_the_day_would_be_multiplied_by']:.4f} "
              f"({row['split_adjusted_by_pct']:+.2f}%), fully adjusted x {row['fully_adjusted_closes_before_the_day_would_be_multiplied_by']:.4f} "
              f"({row['fully_adjusted_by_pct']:+.2f}%)")
        print(f"        member months {row['member_months_of_the_key']} | holds 21/63/126/252 before Sep 2021 {held}, from it {later} | "
              f"momentum months {row['momentum_months_that_look_back_over_the_day']}")
        print(f"        momentum months, by entry day: {row['momentum_months']}")
    print(f"TECHNIPFMC: member months whose momentum looks back over 16 February 2021: {technip_months}")
    if stops:
        print(f"STOPS, FOR THE OWNER: {stops}")
    print(f"wrote {OUT.name}")
    return 2 if stops else 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
