"""What the three splits found among the five unchecked jumps would change, and
what the two mergers leave as it is. A COUNT, made before any row is added to
split_list_fixes.csv. (the owner, 7 Dec 2026: "A split scales the count from its
date. A merger or share issue scales nothing, and the count steps up on the
deal date. Then say what it changes, Edwards February 2016 first.")

LEVELS ONLY: a share count and a market cap on a day. No return, no score.
Written and committed before it is run.

THE RULINGS, each from the company's own filing (results/
unchecked_jumps_filings.json holds the passages; read by the lead):
  SPLITS, two for one, none of them in the split lists because each is before
  the first price bar (4 January 2016):
    Global Payments   paid 2 November 2015
    Edwards           paid 11 December 2015
    Ross Stores       effective 11 June 2015
  MERGERS, shares issued, nothing to scale:
    Coty              409.7 million shares issued on 1 October 2016
    Envision          62,582,161 shares issued on 1 December 2016
The day a split is given here is the day the filing gives. A count describing
that day or a later one is on the new basis; one describing an earlier day is
scaled by 2.

WHAT IS COUNTED, on every member month of the five names:
  THE LAB'S MARKET CAP (version 1): the row as the universe build makes it
      (research.lab.universe.row), once with the key's splits as they stand
      and once with the split added. A name-month is CHANGED where its market
      cap, its share count or its reason for having none differs.
  PHASE 0'S FIXED CORRECTION (what WS00-H2016 uses): the engine's count
      public on the day (the engine's tag, however old) and the factor the
      fixed scaling gives it (research.lab.market_cap.split_scaling), with
      and without the split. A member month is CHANGED where the factor
      differs.
  FOR THE TWO MERGERS, where nothing is scaled: the member months scored on
      or after the deal's day on which the count in use still describes a day
      before it. On those the count is the one from before the deal, by about
      half. They are counted so the size is known; nothing is changed.
Each is split at 1 September 2021.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/jump_splits_effect.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, locks, market_cap, paths, prices, results, share_counts, universe  # noqa: E402
from research.lab import share_count_candidates as rules  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "jump_splits_effect.json"
SPLITS = [
    {"key": "EW", "day": "2015-12-11", "factor": 2.0, "accession": "0001099800-16-000044",
     "says": "declared a two-for-one stock split of our outstanding shares of common stock effected in the form of a stock dividend, "
             "paid on December 11, 2015 to shareholders of record on November 30, 2015"},
    {"key": "GPN", "day": "2015-11-02", "factor": 2.0, "accession": "0001123360-16-000045",
     "says": "The stock dividend was paid on November 2, 2015 to all shareholders of record as of October 21, 2015"},
    {"key": "ROST", "day": "2015-06-11", "factor": 2.0, "accession": "0000745732-16-000037",
     "says": "All share and per share amounts have been adjusted for the two-for-one stock split effective June 11, 2015"},
]
MERGERS = [
    {"key": "COTY", "day": "2016-10-01", "accession": "0001024305-17-000071",
     "says": "We issued 409.7 million shares of common stock to the former holders of Galleria common stock"},
    {"key": "EVHC", "day": "2016-12-01", "accession": "0001678531-17-000044",
     "says": "we issued 62,582,161 shares of common stock to the former stockholders of EHH"},
]


def the_day(value) -> date:
    return date.fromisoformat(str(value)[:10])


def by_lock(months: list[tuple[str, date]]) -> dict:
    return {"before_1_september_2021": sorted(m for m, entry in months if entry < locks.LOCK_DATE),
            "from_1_september_2021": sorted(m for m, entry in months if entry >= locks.LOCK_DATE)}


def main() -> int:
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    files = prices.default_files()
    members = pd.concat([pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
                         for index in cover.INDEXES])
    facts_of: dict[str, dict | None] = {}

    def facts(cik: str | None) -> dict | None:
        if cik and cik not in facts_of:
            facts_of[cik] = cover.facts_file(cik)
        return facts_of.get(cik) if cik else None

    rows = []
    for item in SPLITS:
        key, day = item["key"], date.fromisoformat(item["day"])
        as_they_stand = prices.share_splits(key, files)
        if any(when == day for when, _ in as_they_stand):
            raise SystemExit(f"{key}: the split lists already hold an event on {day}")
        with_it = sorted(as_they_stand + [(day, item["factor"])])
        bars = prices.own_bars(key, files)
        lab_changed, engine_changed, detail = [], [], []
        for got in members[members["key"] == key].itertuples():
            as_of, entry = the_day(got.as_of), the_day(got.entry)
            label = f"{got.month} {got.universe}"
            cik = numbers.number_for(key, as_of, entry, today, earlier)
            company = facts(cik)
            if company is None:
                continue
            sources = market_cap.counts_from(company)
            both = []
            for splits in (as_they_stand, with_it):
                both.append(universe.row(key=key, universe=got.universe, month=got.month, as_of=as_of, cik=cik, sic=None, industry=None,
                                         counts=market_cap.accepted_counts(sources, splits), bars=bars, splits=splits))
            was, now = both
            same = all((was[c] == now[c]) or (was[c] != was[c] and now[c] != now[c]) for c in ("market_cap", "shares", "no_market_cap_why"))
            series = rules.without_zero_counts(sources)["engine tag"]
            count = share_counts.as_of(series, as_of)
            factors = [market_cap.split_scaling(count, market_cap.count_before(count, series), splits, as_of)["factor"]
                       for splits in (as_they_stand, with_it)] if count else [None, None]
            if not same:
                lab_changed.append((label, entry))
            if factors[0] != factors[1]:
                engine_changed.append((label, entry))
            if not same or factors[0] != factors[1]:
                detail.append({"month": label, "scored_on": as_of.isoformat(),
                               "the_labs_market_cap": {"was": was["market_cap"], "now": now["market_cap"], "shares_was": was["shares"],
                                                       "shares_now": now["shares"], "how_was": was["share_count_how"], "how_now": now["share_count_how"],
                                                       "count_of": str(was["share_count_on"]), "count_of_now": str(now["share_count_on"]),
                                                       "why_none_was": was["no_market_cap_why"], "why_none_now": now["no_market_cap_why"]},
                               "the_engines_count": {"describes": count["on"].isoformat(), "filed": count["filed"].isoformat(),
                                                     "value": count["value"], "factor_was": factors[0], "factor_now": factors[1]} if count else None})
        rows.append({**item, "member_months_of_the_key": int((members["key"] == key).sum()),
                     "the_labs_market_cap_changed": by_lock(lab_changed), "phase0s_fixed_correction_changed": by_lock(engine_changed),
                     "each_changed_month": detail})

    merged = []
    for item in MERGERS:
        key, day = item["key"], date.fromisoformat(item["day"])
        lab_old, engine_old = [], []
        for got in members[members["key"] == key].itertuples():
            as_of, entry = the_day(got.as_of), the_day(got.entry)
            if as_of < day:
                continue
            label = f"{got.month} {got.universe}"
            cik = numbers.number_for(key, as_of, entry, today, earlier)
            company = facts(cik)
            if company is None:
                continue
            sources = market_cap.counts_from(company)
            splits = prices.share_splits(key, files)
            lab = universe.row(key=key, universe=got.universe, month=got.month, as_of=as_of, cik=cik, sic=None, industry=None,
                               counts=market_cap.accepted_counts(sources, splits), bars=prices.own_bars(key, files), splits=splits)
            if lab["share_count_on"] is not None and the_day(lab["share_count_on"]) < day and lab["market_cap"] == lab["market_cap"] \
                    and lab["market_cap"] is not None:
                lab_old.append((label, entry))
            count = share_counts.as_of(rules.without_zero_counts(sources)["engine tag"], as_of)
            if count is not None and count["on"] < day:
                engine_old.append((label, entry))
        merged.append({**item, "nothing_is_scaled": True,
                       "member_months_from_the_deal_on_a_count_from_before_it": {
                           "the_labs_market_cap": by_lock(lab_old), "the_engines_count": by_lock(engine_old)}})

    out = {"run": engine_pin.stamp(), "what_this_is": "a count of what three splits would change; levels only; nothing is changed by it",
           "rule": "this script's docstring, committed before the run", "splits": rows, "mergers": merged}
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    for row in rows:
        lab, engine = row["the_labs_market_cap_changed"], row["phase0s_fixed_correction_changed"]
        print(f"\n{row['key']} two for one, {row['day']} ({row['accession']})")
        print(f"   the lab's market cap changes on: {lab}")
        print(f"   Phase 0's fixed correction changes on: {engine}")
        for d in row["each_changed_month"]:
            cap, eng = d["the_labs_market_cap"], d["the_engines_count"]
            was = f"{cap['was'] / 1e9:.2f}bn" if cap["was"] == cap["was"] and cap["was"] is not None else f"none ({cap['why_none_was']})"
            now = f"{cap['now'] / 1e9:.2f}bn" if cap["now"] == cap["now"] and cap["now"] is not None else f"none ({cap['why_none_now']})"
            print(f"      {d['month']} scored {d['scored_on']} | lab: {was} -> {now} [{cap['how_was']} -> {cap['how_now']}; count of {cap['count_of']} -> {cap['count_of_now']}]"
                  f" | engine's count of {eng['describes'] if eng else None}: factor {eng['factor_was'] if eng else None} -> {eng['factor_now'] if eng else None}")
    for row in merged:
        got = row["member_months_from_the_deal_on_a_count_from_before_it"]
        print(f"\n{row['key']} merger, {row['day']}: nothing scaled. Member months from the deal on a count from before it: "
              f"lab {got['the_labs_market_cap']} | engine's count {got['the_engines_count']}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
