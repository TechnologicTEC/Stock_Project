"""What each split-list event that is NOT a plain split of the company's
shares touches (registry phase-1.yaml, P1-C2, what_follows_it (C); the owner, 7
Dec 2026). A COUNT from dates and levels, for his ruling. NOTHING IS FIXED.
Written and committed before it is run.

THE EVENTS: every row of split_list_rulings.csv whose
a_split_of_the_companys_shares is not plainly "yes" (the spin-offs, the three
splits whose listed factor is not the split's, the other kinds, the ones not
settled), and Silgan's split of May 2017, which is missing from the lists.

FOR EACH, members only, before 1 September 2021 and from then:
  (a) THE PRICE SERIES. The level of the close as traded over the
      split-adjusted close, and over the fully adjusted close, on the five
      bars before the day and the five from it: the step each file carries
      there. Two series on the same days; no price change is read.
  (b) THE LAB'S MARKET CAP (the universe tables, version 1): name-months
      whose share count describes a day before the event and whose month is
      scored on or after it, so that the count is scaled by the event.
  (c) PHASE 0'S CORRECTION (the engine's tag, however old): the same test on
      the engine's count public on the day, (i) for every member name-month
      of the lab's membership tables and (ii) for the rows of Phase 0's two
      panels entered from 1 September 2021.
  (d) BY THE CALENDAR ALONE: member name-months whose holding period of 21,
      63, 126 or 252 trading days has the event's day after its entry day and
      on or before its last day; and member name-months whose twelve-month
      momentum looks back over the day (the engine's own look-back,
      engine.screener.MOMENTUM_LOOKBACK_DAYS). No return is read to count
      these.

No return, no score. No call. No table is written.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/split_list_touch.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

import json  # noqa: E402
from bisect import bisect_left  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402
from statistics import median  # noqa: E402

import pandas as pd  # noqa: E402

from engine import screener  # noqa: E402
from research.lab import calendar, engine_pin, market_cap, paths, prices, results, share_counts  # noqa: E402
from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import share_count_candidates as rules  # noqa: E402
from research.lab0 import guard, past_prices  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "split_list_touch.json"
RULINGS = HERE / "split_list_rulings.csv"
LOCK = date(2021, 9, 1)
HOLDS = (21, 63, 126, 252)
WINDOW = 5


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def trading_days() -> list[date]:
    path = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))
    return sorted(date.fromisoformat(json.loads(line)["date"]) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def steps(key: str, day: date, files: prices.Files) -> dict:
    """The step each adjusted file carries at the day: the level of raw over adjusted before, over the level from it."""
    out = {}
    for piece, folder in (("first", files.first), ("earlier", files.earlier)):
        stem = past_prices.file_stem(key)
        got = {}
        for kind in ("raw", "split", "all"):
            path = folder / kind / f"{stem}.json"
            if path.is_file():
                got[kind] = {row[0]: float(row[1]) for row in json.loads(path.read_text(encoding="utf-8"))["rows"] if row[1]}
        if len(got) < 3:
            continue
        days = sorted(set(got["raw"]) & set(got["split"]) & set(got["all"]))
        at = bisect_left(days, day.isoformat())
        if at < WINDOW or at + WINDOW > len(days):
            continue
        for kind in ("split", "all"):
            before = median(got["raw"][d] / got[kind][d] for d in days[at - WINDOW:at])
            after = median(got["raw"][d] / got[kind][d] for d in days[at:at + WINDOW])
            out[f"{piece}: as traded over {kind}-adjusted"] = {"before": round(before, 4), "from_the_day": round(after, 4),
                                                              "step": round(before / after, 4)}
    return out


def split_by_lock(days: list[date]) -> dict:
    return {"before_1_september_2021": sum(day < LOCK for day in days), "from_1_september_2021": sum(day >= LOCK for day in days)}


def main() -> int:
    rulings = [row for row in cover.rows_of(RULINGS) if row["a_split_of_the_companys_shares"] != "yes"]
    missing = [row for row in cover.rows_of(RULINGS) if row["kind"] == "A SPLIT MISSING FROM THE LISTS"]
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    files = prices.default_files()
    market = calendar.covered(trading_days(), last_price_day=prices.last_price_day(files))
    look_back = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)

    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in cover.INDEXES}
    universe = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet"))) for index in cover.INDEXES}
    panels = {}
    for index in cover.INDEXES:
        frame = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")), columns=["date", "key", "entry", "in_D"])
        frame["date"], frame["entry"] = frame["date"].map(the_day), frame["entry"].map(the_day)
        panels[index] = frame[frame["entry"] >= LOCK]                      # the lock: the S&P 400 panel's one earlier month is dropped

    engine_of: dict[str, list | None] = {}

    def engine_count(cik: str | None, as_of: date) -> dict | None:
        if cik is None:
            return None
        if cik not in engine_of:
            facts = cover.facts_file(cik)
            engine_of[cik] = rules.without_zero_counts(market_cap.counts_from(facts))["engine tag"] if facts is not None else None
        return share_counts.as_of(engine_of[cik], as_of) if engine_of[cik] else None

    rows = []
    for row in rulings + missing:
        key, day = row["key"], date.fromisoformat(row["day"])
        item = {"key": key, "day": row["day"], "factor": float(row["factor"]), "kind": row["kind"],
                "a_split_of_the_companys_shares": row["a_split_of_the_companys_shares"], "the_price_series": steps(key, day, files)}
        lab_cap, engine_members, holds, momentum, member_months = [], [], {h: [] for h in HOLDS}, [], 0
        for index in cover.INDEXES:
            mine = members[index][members[index]["key"] == key]
            member_months += len(mine)
            table = universe[index][universe[index]["ticker"] == key]
            for got in table.itertuples():
                if got.share_count_on is not None and got.market_cap_unchecked == got.market_cap_unchecked \
                        and the_day(got.share_count_on) < day <= the_day(got.date):
                    lab_cap.append(the_day(got.date))
            for got in mine.itertuples():
                as_of, entry = the_day(got.as_of), the_day(got.entry)
                count = engine_count(numbers.number_for(key, as_of, entry, today, earlier), as_of)
                if count is not None and count["on"] < day <= as_of:
                    engine_members.append(as_of)
                if as_of - look_back < day <= as_of:
                    momentum.append(entry)
                at = bisect_left(market, entry)
                for hold in HOLDS:
                    if at + hold < len(market) and entry < day <= market[at + hold]:
                        holds[hold].append(entry)
        in_panels = {"rows": 0, "members_rows": 0}
        for index in cover.INDEXES:
            for got in panels[index][panels[index]["key"] == key].itertuples():
                count = engine_count(today.get(key), got.date)
                if count is not None and count["on"] < day <= got.date:
                    in_panels["rows"] += 1
                    in_panels["members_rows"] += bool(got.in_D)
        item.update({"member_months_of_the_key": member_months,
                     "the_labs_market_cap_scaled_by_it": split_by_lock(lab_cap),
                     "phase0s_correction_scaled_by_it_member_months": split_by_lock(engine_members),
                     "phase0s_panel_rows_from_september_2021_scaled_by_it": in_panels,
                     "momentum_months_that_look_back_over_it": split_by_lock(momentum),
                     "holds_that_contain_it": {str(hold): split_by_lock(holds[hold]) for hold in HOLDS}})
        rows.append(item)

    def total(field, part, sub=None):
        return sum((item[field][sub][part] if sub else item[field][part]) for item in rows)

    def carried(item: dict, kind: str) -> bool | None:
        got = [step["step"] for name, step in item["the_price_series"].items() if name.endswith(f"{kind}-adjusted")]
        return None if not got else any(abs(step - 1.0) > 0.01 for step in got)

    out = {"run": engine_pin.stamp(), "what_this_is": "a count from dates and levels; nothing is fixed, no return is read",
           "events": len(rows), "by_kind": dict(Counter(item["kind"] for item in rows).most_common()),
           "the_split_adjusted_file_carries_a_step": dict(Counter(str(carried(item, "split")) for item in rows)),
           "the_fully_adjusted_file_carries_a_step": dict(Counter(str(carried(item, "all")) for item in rows)),
           "totals": {
               "the_labs_market_cap_name_months": {p: total("the_labs_market_cap_scaled_by_it", p) for p in ("before_1_september_2021", "from_1_september_2021")},
               "phase0s_correction_member_months": {p: total("phase0s_correction_scaled_by_it_member_months", p) for p in ("before_1_september_2021", "from_1_september_2021")},
               "phase0s_panel_rows": sum(item["phase0s_panel_rows_from_september_2021_scaled_by_it"]["rows"] for item in rows),
               "phase0s_panel_members_rows": sum(item["phase0s_panel_rows_from_september_2021_scaled_by_it"]["members_rows"] for item in rows),
               "momentum_months": {p: total("momentum_months_that_look_back_over_it", p) for p in ("before_1_september_2021", "from_1_september_2021")},
               "holds": {str(hold): {p: total("holds_that_contain_it", p, str(hold)) for p in ("before_1_september_2021", "from_1_september_2021")}
                         for hold in HOLDS}},
           "each": rows}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())

    print(f"events {out['events']} | by kind {out['by_kind']}")
    print(f"split-adjusted file carries a step: {out['the_split_adjusted_file_carries_a_step']} | fully adjusted: {out['the_fully_adjusted_file_carries_a_step']}")
    print(f"TOTALS: {json.dumps(out['totals'])}")
    for item in rows:
        series = "; ".join(f"{name.split(': ')[1].replace('as traded over ', '')} {step['before']}->{step['from_the_day']}" for name, step in item["the_price_series"].items()) or "no file covers the day"
        print(f"   {item['key']:6s} {item['day']} f={item['factor']:<7.4f} {item['kind'][:22]:22s} | {series} | lab cap {list(item['the_labs_market_cap_scaled_by_it'].values())} "
              f"| P0 corr {list(item['phase0s_correction_scaled_by_it_member_months'].values())} panel {list(item['phase0s_panel_rows_from_september_2021_scaled_by_it'].values())} "
              f"| mom {list(item['momentum_months_that_look_back_over_it'].values())} | 21d {list(item['holds_that_contain_it']['21'].values())}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
