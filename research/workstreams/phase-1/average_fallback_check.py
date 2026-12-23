"""Is the quarter's average count within 2% of a real count on at least 90% of
the name-dates where both exist? (the owner's share-count rule, 5 Dec 2026: the
average is a marked fallback ONLY IF it is. Registry phase_1_decisions,
share_count_rule, where every term below was written before this was run.)

  a real count   the newer of the cover-page count and the engine's tag, no
                 more than 200 days old on the as-of day
  the quarter's  us-gaap WeightedAverageNumberOfSharesOutstandingBasic over a
  average        period of 75 to 100 days, dated at the period's end, first
                 filed value, no more than 200 days old on the as-of day
  within 2%      the average over the real count is between 0.98 and 1.02; a
                 split between the two days is not allowed for
  where          every row of the two monthly membership tables, 2016-01 to
                 2026-12, on which both exist. ONE FIGURE for the two indexes
                 together decides; each index is reported beside it
  90% or more    the fallback is in the rule. Under 90%: no fallback.

Beside it, not deciding anything: the same figure for the wider average task
2.10 measured (the shortest period ending on the day, years included), and how
many name-dates each fallback would add to the rule's coverage.

Lists and saved SEC facts files only. No price, no return, no score.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/average_fallback_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

import json  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import engine_pin, paths, share_counts  # noqa: E402
from research.lab0 import guard  # noqa: E402

OUT = cover.HERE / "results" / "average_fallback_check.json"
MAX_AGE = 200
QUARTER_DAYS = (75, 100)
WITHIN = 0.02
NEEDED = 90.0


def main() -> int:
    number, earlier = cover.company_numbers()
    cache: dict[str, dict | None] = {}

    def series_for(cik: str) -> dict | None:
        if cik not in cache:
            facts = cover.facts_file(cik)
            if facts is None:
                cache[cik] = None
            else:
                sources = cover.sources_of(facts)
                sources["quarter's average"] = [a for a in sources["average"] if QUARTER_DAYS[0] <= a["days"] <= QUARTER_DAYS[1]]
                cache[cik] = sources
        return cache[cik]

    tally = {index: {"name_dates": 0, "a real count": 0,
                     "quarter's average": {"both": 0, "within": 0, "would_add": 0},
                     "average": {"both": 0, "within": 0, "would_add": 0}} for index in cover.INDEXES}
    for index in cover.INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for row in table.itertuples():
            as_of, entry = date.fromisoformat(str(row.as_of)[:10]), str(row.entry)[:10]
            mine = tally[index]
            mine["name_dates"] += 1
            cik = next((r["cik"] for r in earlier.get(row.key, []) if r["cik"] and r["first_day"] <= entry <= r["last_day"]),
                       number.get(row.key))
            series = series_for(cik) if cik else None
            if series is None:
                continue
            real = share_counts.newest_of([("cover page", series["cover page"]), ("engine tag", series["engine tag"])], as_of, MAX_AGE)
            mine["a real count"] += real is not None
            for name in ("quarter's average", "average"):
                average = share_counts.as_of(series[name], as_of, MAX_AGE)
                if average is None:
                    continue
                if real is None:
                    mine[name]["would_add"] += 1
                elif real["value"] > 0:
                    mine[name]["both"] += 1
                    mine[name]["within"] += abs(average["value"] / real["value"] - 1) <= WITHIN

    def figure(name: str, indexes) -> dict:
        both = sum(tally[i][name]["both"] for i in indexes)
        within = sum(tally[i][name]["within"] for i in indexes)
        return {"name_dates_with_both": both, "within_2pct": within, "pct": round(100 * within / both, 2) if both else None,
                "name_dates_it_would_add": sum(tally[i][name]["would_add"] for i in indexes)}

    deciding = figure("quarter's average", cover.INDEXES)
    passes = deciding["pct"] is not None and deciding["pct"] >= NEEDED
    out = {"run": engine_pin.stamp(), "rule": {"max_age_days": MAX_AGE, "quarter_days": list(QUARTER_DAYS), "within": WITHIN,
                                              "needed_pct": NEEDED},
           "name_dates": sum(tally[i]["name_dates"] for i in cover.INDEXES),
           "name_dates_with_a_real_count": sum(tally[i]["a real count"] for i in cover.INDEXES),
           "the_deciding_figure_quarters_average_both_indexes": deciding,
           "the_fallback_is_in_the_rule": passes,
           "by_index": {i: figure("quarter's average", [i]) for i in cover.INDEXES},
           "beside_it_the_wider_average_of_task_2_10": {"both_indexes": figure("average", cover.INDEXES),
                                                        **{i: figure("average", [i]) for i in cover.INDEXES}}}
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"name-dates: {out['name_dates']} | with a real count: {out['name_dates_with_a_real_count']}")
    print(f"THE QUARTER'S AVERAGE within 2% of the real count: {deciding['within_2pct']} of {deciding['name_dates_with_both']} "
          f"= {deciding['pct']}% (needed {NEEDED}%) | it would add {deciding['name_dates_it_would_add']} name-dates")
    for index in cover.INDEXES:
        print(f"   {index}: {out['by_index'][index]}")
    print(f"beside it, the wider average: {out['beside_it_the_wider_average_of_task_2_10']}")
    print(f"THE FALLBACK IS IN THE RULE: {passes}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
