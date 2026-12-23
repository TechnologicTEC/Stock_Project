"""How many name-months does the split-timing fault touch? (the owner, 5 Dec 2026:
"measure how many name-months it affects, in Phase 0's panels and in
2016-2021. Then fix it, test first.") A COUNT. Nothing is re-scored here and
no Phase 0 file is changed. Written and committed before it is run.

THE FAULT. Phase 0's market-cap correction (WS00-S1) scales a share count by
every split that took effect after the day the count describes. A company
restates its count for a split that happens before it files, so such a count
is already on the new basis, and the split is then applied twice (Alphabet,
the count for 30 June 2022 filed on 26 July after the 20-for-1 split of 18
July: a market cap 20 times too large).

WHAT IS COUNTED: a name-month is TOUCHED when the fixed scaling
(research.lab.market_cap.split_scaling: a split on or before the count's
filing day that the count already stands on is not applied again) gives a
different factor from the registered one for the count used that month.
  (a) PHASE 0'S PANELS, the engine's count, as Phase 0 used it: the number
      Phase 0 held for the name, its first-filed share counts, Phase 0's own
      split events (its raw and split-adjusted closes). Rows entered from 1
      September 2021 only: the S&P 400 panel's one earlier month is dropped
      as the file is read, as the lock requires. Members' rows counted apart.
  (b) 2016 TO AUGUST 2021, the engine's count, as the one-time test will use
      it: every member name-month of the lab's membership tables before
      September 2021, the month's company by the corrected mapping, the
      lab's own split events. A share count and a split day are read; no
      score and no return.
  (c) THE LAB'S OWN RULE (cover page or engine's tag), every month of
      2016-2026: the same count, for the universe table.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/split_timing_count.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

import json  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, market_cap, paths, prices, results, share_counts  # noqa: E402
from research.lab0 import guard, past_prices, splits  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "split_timing_count.json"
LOCK = date(2021, 9, 1)


def phase0_splits(key: str) -> list:
    path = paths.raw("alpaca", "raw_and_split") / f"{past_prices.file_stem(key)}.json"
    if not path.is_file():
        return []
    saved = json.loads(path.read_text(encoding="utf-8"))
    days = [date.fromisoformat(r[0]) for r in saved["rows"]]
    return splits.split_events(pd.Series([r[1] for r in saved["rows"]], index=days, dtype="float64"),
                               pd.Series([r[2] for r in saved["rows"]], index=days, dtype="float64"))


def touched(series: list[dict], as_of: date, events: list, max_age: int | None = None) -> dict | None:
    """The count public on the day and what the fixed scaling leaves out of it, or None where the two
    scalings agree (or there is no count)."""
    count = share_counts.as_of(series, as_of, max_age)
    if count is None:
        return None
    fixed = market_cap.split_scaling(count, market_cap.count_before(count, series), events, as_of)
    if not fixed["already_in_the_count"]:
        return None
    return {"count_describes": count["on"].isoformat(), "filed": count["filed"].isoformat(), "value": count["value"],
            "registered_factor": splits.factor_between(events, count["on"], as_of), "fixed_factor": fixed["factor"],
            "splits_already_in_the_count": [d.isoformat() for d in fixed["already_in_the_count"]]}


def main() -> int:
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    files = prices.default_files()
    engine_of: dict[str, dict | None] = {}

    def sources(cik: str) -> dict | None:
        if cik not in engine_of:
            facts = cover.facts_file(cik)
            engine_of[cik] = market_cap.counts_from(facts) if facts is not None else None
        return engine_of[cik]

    out = {"run": engine_pin.stamp(), "what_this_is": "a count of name-months; nothing is re-scored and no Phase 0 file is changed"}

    # (a) Phase 0's panels
    part_a = {}
    for index in cover.INDEXES:
        frame = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")),
                                columns=["date", "key", "entry", "in_D", "status"])
        frame["date"] = frame["date"].map(lambda v: v if type(v) is date else date.fromisoformat(str(v)[:10]))
        frame["entry"] = frame["entry"].map(lambda v: v if type(v) is date else date.fromisoformat(str(v)[:10]))
        frame = frame[frame["entry"] >= LOCK]
        events_of: dict[str, list] = {}
        rows, members, names = 0, 0, Counter()
        examples = {}
        for row in frame.itertuples():
            cik = today.get(row.key)
            got = sources(cik) if cik else None
            if got is None:
                continue
            if row.key not in events_of:
                events_of[row.key] = phase0_splits(row.key)
            hit = touched(got["engine tag"], row.date, events_of[row.key])
            if hit:
                rows += 1
                members += bool(row.in_D)
                names[row.key] += 1
                examples.setdefault(row.key, {**hit, "first_month": row.date.isoformat()})
        part_a[index] = {"rows_read": len(frame), "rows_touched": rows, "members_rows_touched": members,
                         "names": len(names), "by_name": names.most_common(), "what": examples}
    out["a_phase0_panels_from_september_2021"] = part_a

    # (b) and (c) the lab's membership
    part_b, part_c = {}, {}
    splits_of: dict[str, list] = {}
    for index in cover.INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        b_names, c_names, b_examples, c_examples = Counter(), Counter(), {}, {}
        n_b = n_c = 0
        for item in table.itertuples():
            as_of, entry = date.fromisoformat(str(item.as_of)[:10]), date.fromisoformat(str(item.entry)[:10])
            cik = numbers.number_for(item.key, as_of, entry, today, earlier)
            got = sources(cik) if cik else None
            if got is None:
                continue
            if item.key not in splits_of:
                try:
                    splits_of[item.key] = prices.own_splits(item.key, files)
                except FileNotFoundError:
                    splits_of[item.key] = []
            events = splits_of[item.key]
            if item.month < cover.LOCK_MONTH:
                n_b += 1
                hit = touched(got["engine tag"], as_of, events)
                if hit:
                    b_names[item.key] += 1
                    b_examples.setdefault(item.key, {**hit, "first_month": item.month})
            n_c += 1
            used = share_counts.newest_of([("cover page", got["cover page"]), ("engine tag", got["engine tag"])], as_of, market_cap.MAX_AGE_DAYS)
            if used:
                hit = touched(got[used["source"]], as_of, events, market_cap.MAX_AGE_DAYS)
                if hit and hit["count_describes"] == used["on"].isoformat():
                    c_names[item.key] += 1
                    c_examples.setdefault(item.key, {**hit, "source": used["source"], "first_month": item.month})
        part_b[index] = {"name_months_read": n_b, "name_months_touched": sum(b_names.values()), "names": len(b_names),
                         "by_name": b_names.most_common(), "what": b_examples}
        part_c[index] = {"name_months_read": n_c, "name_months_touched": sum(c_names.values()), "names": len(c_names),
                         "by_name": c_names.most_common(), "what": c_examples}
    out["b_2016_to_august_2021_the_engines_count"] = part_b
    out["c_the_labs_rule_2016_to_2026"] = part_c
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    for title, part, rows_key in (("(a) PHASE 0'S PANELS, from September 2021", part_a, "rows_touched"),
                                  ("(b) 2016 TO AUGUST 2021, the engine's count", part_b, "name_months_touched"),
                                  ("(c) THE LAB'S RULE, 2016 to 2026", part_c, "name_months_touched")):
        print(f"\n{title}")
        for index, got in part.items():
            read = got.get("rows_read", got.get("name_months_read"))
            extra = f", members' rows {got['members_rows_touched']}" if "members_rows_touched" in got else ""
            print(f"   {index}: {got[rows_key]} of {read} touched{extra}, {got['names']} names: {got['by_name'][:16]}")
            for key, what in list(got["what"].items())[:6]:
                print(f"        {key}: count for {what['count_describes']} filed {what['filed']} = {what['value']:,.0f}; split(s) "
                      f"{what['splits_already_in_the_count']} already in it; registered factor {what['registered_factor']}, fixed {what['fixed_factor']}")
    print(f"\nwrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
