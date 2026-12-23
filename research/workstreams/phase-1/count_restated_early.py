"""First Financial's kind, counted (the owner, 7 Dec 2026: "First Financial's
kind: count it before WS00-H2016"). A COUNT; nothing is fixed. Written and
committed before it is run.

THE FAULT. First Financial Bankshares split two for one on 3 June 2019. Its
cover count of 30 April 2019, filed that day, already stands at 135.7
million, the level AFTER the split: the company restated the count before
the split took effect. The lab and Phase 0 scale a count by every split
after the day the count describes, so that count is doubled a second time.
The fix of 5 Dec (split_scaling) looks only at a split on or before the day
the count was FILED; here the split came after the filing.

THE RULE, written before any count is read. For each event the rulings keep
as a split of the company's shares (research.lab.prices.share_splits: day E,
factor f) and each source on its own (cover page; the engine's tag; zeros
left out), a count C is RESTATED EARLY when
  - it describes a day before E and was filed before E,
  - it describes a day no more than 200 days before E, and
  - it has a count P before it in the same series, and C / P (with any
    OTHER listed split between the two divided out) is within 20% of f and
    nearer f than 1 on a ratio scale: the count already jumped by the
    split's factor before the split's day.
The self-check, fixed beforehand: First Financial's cover count of 30 April
2019 must be found, or the script stops without a result.

WHAT IS COUNTED for each such count, members only, before 1 September 2021
and from then: the name-months of the universe tables (the third build)
whose count is C and whose month is scored on or after E; and the member
months on which the engine's count public that day is C and the day is on
or after E (what Phase 0's correction, and so WS00-H2016, would scale twice).

Share counts and the days of listed splits. No price, no return, no score.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/count_restated_early.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

import math  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, market_cap, paths, prices, results, share_counts, split_lists  # noqa: E402
from research.lab import share_count_candidates as rules  # noqa: E402
from research.lab0 import guard, splits  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "count_restated_early.json"
LOCK = date(2021, 9, 1)
KNOWN = ("FFIN", date(2019, 6, 4), "cover page", date(2019, 4, 30))


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def main() -> int:
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    files = prices.default_files()
    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in cover.INDEXES}
    universe = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet"))) for index in cover.INDEXES}
    keys = sorted({key for table in members.values() for key in table["key"]})
    sources_of: dict[str, dict | None] = {}

    def sources(cik: str | None) -> dict | None:
        if cik is None:
            return None
        if cik not in sources_of:
            facts = cover.facts_file(cik)
            sources_of[cik] = rules.without_zero_counts(market_cap.counts_from(facts)) if facts is not None else None
        return sources_of[cik]

    found, n_events = [], 0
    for key in keys:
        events = prices.share_splits(key, files)
        for day, factor in events:
            n_events += 1
            got = sources(numbers.number_for(key, day, day, today, earlier))
            if got is None:
                continue
            for name in market_cap.SOURCES:
                series = got[name]
                for count in series:
                    if not (count["on"] < day and count["filed"] < day and (day - count["on"]).days <= split_lists.MAX_DAYS):
                        continue
                    before = market_cap.count_before(count, series)
                    if before is None:
                        continue
                    others = splits.factor_between(events, before["on"], count["on"])
                    ratio = count["value"] / (before["value"] * others)
                    if abs(ratio / factor - 1.0) <= split_lists.WITHIN and abs(math.log(ratio / factor)) < abs(math.log(ratio)):
                        found.append({"key": key, "split_day": day, "factor": factor, "source": name, "count": count, "the_count_before": before,
                                      "ratio": ratio})
    if not any((item["key"], item["split_day"], item["source"], item["count"]["on"]) == KNOWN for item in found):
        print(f"THE SELF-CHECK FAILS: {KNOWN} is not found. No result is written.")
        guard.assert_scratch(paths.scratch_db())
        return 2

    rows = []
    for item in found:
        key, day, count = item["key"], item["split_day"], item["count"]
        lab, engine = [], []
        for index in cover.INDEXES:
            table = universe[index][universe[index]["ticker"] == key]
            for got in table.itertuples():
                if got.share_count_on is not None and got.share_count_source == item["source"] and the_day(got.share_count_on) == count["on"] \
                        and the_day(got.date) >= day and got.market_cap_unchecked == got.market_cap_unchecked:
                    lab.append(the_day(got.date))
            if item["source"] == "engine tag":
                for got in members[index][members[index]["key"] == key].itertuples():
                    as_of, entry = the_day(got.as_of), the_day(got.entry)
                    mine = sources(numbers.number_for(key, as_of, entry, today, earlier))
                    used = share_counts.as_of(mine["engine tag"], as_of) if mine else None
                    if used is not None and used["on"] == count["on"] and as_of >= day:
                        engine.append(as_of)
        rows.append({"key": key, "split_day": day.isoformat(), "factor": item["factor"], "source": item["source"],
                     "count_describes": count["on"].isoformat(), "count_filed": count["filed"].isoformat(), "count": count["value"],
                     "the_count_before": item["the_count_before"]["value"], "ratio": round(item["ratio"], 4),
                     "the_labs_market_cap_name_months": {"before_1_september_2021": sum(d < LOCK for d in lab), "from_1_september_2021": sum(d >= LOCK for d in lab)},
                     "the_engines_count_member_months": {"before_1_september_2021": sum(d < LOCK for d in engine), "from_1_september_2021": sum(d >= LOCK for d in engine)}})
    total = lambda field, part: sum(row[field][part] for row in rows)  # noqa: E731
    out = {"run": engine_pin.stamp(), "what_this_is": "a count; nothing is fixed",
           "splits_looked_at": n_events, "counts_restated_early": len(rows), "names": len({row["key"] for row in rows}),
           "by_source": {name: sum(row["source"] == name for row in rows) for name in market_cap.SOURCES},
           "the_labs_market_cap_name_months": {p: total("the_labs_market_cap_name_months", p) for p in ("before_1_september_2021", "from_1_september_2021")},
           "the_engines_count_member_months": {p: total("the_engines_count_member_months", p) for p in ("before_1_september_2021", "from_1_september_2021")},
           "each": sorted(rows, key=lambda row: (row["split_day"], row["key"], row["source"]))}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"splits looked at {n_events} | counts restated early {out['counts_restated_early']} in {out['names']} names {out['by_source']}")
    print(f"the lab's market cap, name-months scaled twice: {out['the_labs_market_cap_name_months']} | the engine's count, member months: {out['the_engines_count_member_months']}")
    for row in out["each"]:
        print(f"   {row['key']:6s} split {row['split_day']} f={row['factor']:<7.4f} {row['source']:10s} count for {row['count_describes']} filed {row['count_filed']} "
              f"{row['count']:>15,.0f} (before it {row['the_count_before']:>15,.0f}, x{row['ratio']}) | lab {list(row['the_labs_market_cap_name_months'].values())} "
              f"engine {list(row['the_engines_count_member_months'].values())}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
