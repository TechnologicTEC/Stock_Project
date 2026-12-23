"""KEPT AS RUN, NOT TO BE RUN AGAIN AS IT IS. This was run on 5 Dec 2026 at
about 6:28pm NZ against the ruling as it then stood (the average at most 200
days old; Berkshire by its average). The owner's answers of about 7:25pm changed
the ruling (280 days; Berkshire read from its reports; the average always
wins) and research.lab.share_classes.count_on with it, so the call below no
longer fits that function. What the ruling covers now is counted when the
universe tables are built (results/build_universe.json).

What the ruling for names with more than one class of share would cover,
counted BEFORE it is put into the market cap (the owner's ruling of 5 Dec 2026;
research.lab.share_classes). A count of name-months. Nothing is changed.
Written and committed before it is run.

Two things the ruling's words do not settle, which this counts so that the owner
can settle them:

(1) WHERE A NAME OF THE GROUP ALSO HAS AN ORDINARY COUNT. Some of the 73
    names have a cover-page count or the engine's tag on some months. Is
    the quarter's average used on EVERY month of such a name, or only where
    the share-count rule gives no count? Counted: the name-months of the 73
    names (and Berkshire and Visa) with an ordinary count in age, with a
    ruling count in age, with both and with neither; and where both exist,
    the ordinary count over the ruling's count (within 2%, within 10%,
    beyond 2x), by name.

(2) THE MONTHS WITH NO QUARTER'S AVERAGE IN AGE. An annual report gives the
    year's average and no fourth-quarter average, so between it and the next
    quarterly report the newest quarter's average is the third quarter's,
    which passes 200 days. The older-report sample met this on 13 of 146
    months. Counted: the name-months of the group with no ordinary count and
    no ruling count, by calendar month of the year and by name.

The ordinary count here is the share-count rule as it stands (the newer of
the two sources, no more than 200 days old), with no acceptance rule. Lists
and saved SEC facts files only. No call. No price, return or score.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/share_classes_coverage.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, market_cap, paths, results, share_classes, share_counts  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "share_classes_coverage.json"


def main() -> int:
    rulings = share_classes.read_rulings(HERE / "share_class_rulings.csv")
    as_converted = share_classes.read_as_converted(HERE / "visa_as_converted.csv")
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    facts_of: dict[str, dict | None] = {}
    tally: dict[str, Counter] = {kind: Counter() for kind in ("average", "berkshire", "visa", "none")}
    by_name: dict[str, Counter] = {}
    gap_by_month_of_year: Counter = Counter()
    for index in cover.INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for item in table.itertuples():
            kind = rulings.get(item.key)
            if kind is None:
                continue
            as_of, entry = date.fromisoformat(str(item.as_of)[:10]), date.fromisoformat(str(item.entry)[:10])
            cik = numbers.number_for(item.key, as_of, entry, today, earlier)
            if cik and cik not in facts_of:
                facts_of[cik] = cover.facts_file(cik)
                if facts_of[cik] is not None:
                    facts_of[cik]["counts"] = market_cap.counts_from(facts_of[cik])
            facts = facts_of.get(cik) if cik else None
            ordinary = None
            if facts is not None:
                ordinary = share_counts.newest_of([(name, facts["counts"][name]) for name in market_cap.SOURCES], as_of, market_cap.MAX_AGE_DAYS)
            ruled = share_classes.count_on(item.key, as_of, rulings=rulings, companyfacts=facts, as_converted=as_converted, splits=[])
            what = ("both" if ordinary and ruled else "an ordinary count only" if ordinary else "the ruling's count only" if ruled else "neither")
            tally[kind]["name_months"] += 1
            tally[kind][what] += 1
            mine = by_name.setdefault(item.key, Counter())
            mine["name_months"] += 1
            mine[what] += 1
            if ordinary and ruled and ruled["value"]:
                ratio = ordinary["value"] / ruled["value"]
                band = "within 2%" if abs(ratio - 1) <= 0.02 else "within 10%" if abs(ratio - 1) <= 0.10 else \
                    "beyond 2x" if ratio > 2 or ratio < 0.5 else "between 10% and 2x"
                tally[kind][f"both: ordinary over ruling {band}"] += 1
                mine[f"both: {band}"] += 1
            if what == "neither" and kind == "average":
                gap_by_month_of_year[item.month[5:7]] += 1

    out = {"run": engine_pin.stamp(), "what_this_is": "a count of name-months before the ruling is put into the market cap; nothing is changed",
           "by_kind_of_ruling": {kind: dict(counter) for kind, counter in tally.items()},
           "the_group_months_with_neither_by_month_of_the_year": dict(sorted(gap_by_month_of_year.items())),
           "by_name": {key: dict(counter) for key, counter in sorted(by_name.items())}}
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    for kind, counter in tally.items():
        print(f"{kind:9s} {dict(counter)}")
    print(f"the group's months with neither, by month of the year: {out['the_group_months_with_neither_by_month_of_the_year']}")
    print("names of the group with an ordinary count on some month, and how it sits against the average:")
    for key, counter in sorted(by_name.items()):
        if rulings[key] == "average" and (counter["both"] or counter["an ordinary count only"]):
            print(f"   {key:7s} {dict(counter)}")
    print("names with the most months with neither:")
    for key, counter in sorted(by_name.items(), key=lambda kv: -kv[1]["neither"])[:25]:
        if rulings[key] != "none":
            print(f"   {key:7s} {counter['neither']:4d} of {counter['name_months']}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
