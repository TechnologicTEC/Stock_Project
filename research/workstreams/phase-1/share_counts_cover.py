"""What would other filing tags and a maximum age cover? (Plan task 2.10;
registry phase_1_plan_items, market_cap_share_count: "market cap is computed
from a share count dated at the as-of date". Then STOP: the owner picks the rule.)

A MEASUREMENT, NOT A RULE. Nothing here is chosen. It shows what each choice
would cover so that the owner can choose. Written and committed before it is run.

WHAT IS READ: the members lists and the saved SEC company-facts files. NO
PRICE and NO RETURN is read, and no score is computed, for any date. A share
count in a filing is not a return, so the pre-September-2021 lock is not
touched; the months before September 2021 are counted on their own below.

THE NAME-DATES: every row of the lab's two monthly membership tables (S&P 500
and S&P 400, months 2016-01 to the last one built). Each row has the day its
score is dated ("as_of"). The company a key meant in a month is the
predecessor company where predecessors.csv has one for the month's entry day,
and otherwise the key's own SEC company number (the dividend check's lists).

THE SOURCES, each read by research.lab.share_counts (annual and quarterly
reports only; first filed value kept; filed on or before the as-of day):
  engine tag   what the engine reads today: us-gaap
               CommonStockSharesOutstanding (and two IFRS tags for foreign
               filers), through the engine's own function. A balance-sheet
               count, dated at the period's end.
  cover page   dei EntityCommonStockSharesOutstanding: the count on a
               report's cover, dated a few weeks after the period's end.
  issued       us-gaap CommonStockSharesIssued: shares issued, which counts
               shares the company holds itself. Not the same thing.
  average      us-gaap WeightedAverageNumberOfSharesOutstandingBasic: the
               average over a period that earnings per share is worked on,
               dated at the period's end; the shortest period ending there.
               An average, not a count on a day.
AN INVENTORY comes first, so the four are not just the lead's picks: every
tag in the files counted in shares, by how many of the member companies have
a fact under it dated 2015 or later.

THE AGE of a count on a day: the days from the day it describes to the as-of
day. Maximum ages tried: none, 400 (Phase 0's figure), 270, 200, 160, 135 and
100 days. Why these: a company that reports each quarter and files within 45
days has a count at most about 135 days old; just before an annual report,
due within 60 days, about 150; a foreign filer that reports once a year, over
a year.

THE RULES SHOWN (none is recommended by this script):
  1. engine tag only                          (today's rule)
  2. cover page only
  3. engine tag, else cover page
  4. cover page, else engine tag
  5. the newer of engine tag and cover page
  6. the newer of engine tag and cover page, else the average
For each rule and each maximum age: the share of name-dates with a count, by
index, by the months before September 2021 and from it, and by year for the
age of 200 days.

DO THE SOURCES AGREE? Where two sources both have a count no more than 200
days old on a name-date: the second over the first. The median, and the share
of name-dates within 2%, 5% and 10% and beyond 50%. A split between the two
days is not allowed for, and no price file is read to find one; it shows in
the "beyond 50%" share. A company with two share classes may count one class
under one tag and all of them under another.

WHAT IS LEFT, named: the name-dates no rule covers at 200 days, by reason (no
SEC company number, no facts file, no count under any source, too old).

THE SECOND RUN (5 Dec 2026; the first is kept as
results/share_counts_cover_run1.json). One thing is added and nothing else
changes: "no count under any source" is split in two. The first run put
Exxon, BlackRock, Disney and Cigna there, whose filings do hold the tags
under today's company number. So for each such name-date the script now asks
whether the company number held has ANY annual or quarterly report filed by
that day. Where it has none, the number is a later company's (a new holding
company, say) and the name's earlier filings are under a number the lab does
not hold: that is missing filings, not a missing tag, and is the hand-over's
open item about other company numbers.

KNOWN BEFORE THE RUN AND NOT FIXED HERE: a key that was two companies (Q,
SKYD) is given its predecessor only on the days predecessors.csv lists, and
today's company number on every other day. That is the hand-over's open item
about such keys. It is a handful of name-dates.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/share_counts_cover.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402
from pathlib import Path  # noqa: E402
from statistics import median  # noqa: E402

import pandas as pd  # noqa: E402

from engine.data_sources import edgar_fundamentals  # noqa: E402
from research.lab import engine_pin, share_counts  # noqa: E402
from research.lab0 import edgar_raw  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "share_counts_cover.json"
INDEXES = ("sp500", "sp400")
MAX_AGES = (None, 400, 270, 200, 160, 135, 100)
AGREE_WITHIN_DAYS = 200
BY_YEAR_AGE = 200
LOCK_MONTH = "2021-09"                       # months before this are the 2016-2021 test's
SOURCES = ("engine tag", "cover page", "issued", "average")
PAIRS = (("engine tag", "cover page"), ("engine tag", "average"), ("engine tag", "issued"), ("cover page", "average"))
RULES = ("1. engine tag only", "2. cover page only", "3. engine tag, else cover page", "4. cover page, else engine tag",
         "5. the newer of engine tag and cover page", "6. the newer of engine tag and cover page, else the average")
EXAMPLE = ("sp500", "WMT", "2024-06")        # the Phase 0 report's example: Walmart on 1 June 2024


def rows_of(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def company_numbers() -> tuple[dict[str, str], dict[str, list[dict]]]:
    """({key: SEC company number}, {key: its predecessor rows}): the lists the dividend check uses."""
    listing = json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8"))
    number = dict(edgar_raw.ticker_map(listing))
    for path in (HERE.parent / "ws-00" / "past_members.csv", HERE / "new_members.csv"):
        for row in rows_of(path):
            if row["cik"]:
                number[row["key"]] = row["cik"]
    earlier: dict[str, list[dict]] = {}
    for row in rows_of(HERE / "predecessors.csv"):
        earlier.setdefault(row["key"], []).append(row)
    return number, earlier


def facts_file(cik: str) -> dict | None:
    for folder in (paths.raw("edgar", "companyfacts"), paths.raw("edgar_phase1", "companyfacts")):
        path = folder / f"CIK{cik}.json.gz"
        if path.is_file():
            return edgar_raw.read_json(path)
    return None


def sources_of(facts: dict) -> dict[str, list[dict]]:
    engine = edgar_fundamentals.pit_series_from_facts(facts).get("shares", [])
    return {"engine tag": [{"on": date.fromisoformat(f["end"]), "filed": date.fromisoformat(f["filed"]), "value": f["value"]}
                           for f in engine],
            "cover page": share_counts.point_series(facts, "dei", "EntityCommonStockSharesOutstanding"),
            "issued": share_counts.point_series(facts, "us-gaap", "CommonStockSharesIssued"),
            "average": share_counts.average_series(facts, "us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic")}


def first_report_filed(facts: dict) -> date | None:
    """The day the earliest annual or quarterly report with any fact in the file was filed."""
    days = [fact["filed"] for tags in (facts.get("facts") or {}).values() for node in tags.values()
            for unit in (node.get("units") or {}).values() for fact in unit
            if fact.get("filed") and (fact.get("form") or "").split("/")[0] in share_counts.ACCEPTED_FORMS]
    return date.fromisoformat(min(days)) if days else None


def tags_in_shares(facts: dict) -> set[str]:
    """Every tag with a fact counted in shares, from an annual or quarterly report, dated 2015 or later."""
    found = set()
    for taxonomy, tags in (facts.get("facts") or {}).items():
        for tag, node in tags.items():
            for fact in (node.get("units") or {}).get("shares", []):
                if (fact.get("form") or "").split("/")[0] in share_counts.ACCEPTED_FORMS and (fact.get("end") or "") >= "2015":
                    found.add(f"{taxonomy}:{tag}")
                    break
    return found


def by_rule(counts: dict[str, dict | None], day: date, max_age: int | None) -> dict[str, dict | None]:
    """The count each rule gives on `day`, by the lab's own tested choices (share_counts.first_of,
    newest_of). Each source is handed over as its one newest public count, already found: an older
    count of the same source is never used, so nothing is lost by it."""
    def source(name: str) -> tuple[str, list[dict]]:
        return name, ([counts[name]] if counts[name] is not None else [])

    engine, cover, average = source("engine tag"), source("cover page"), source("average")
    newer = share_counts.newest_of([engine, cover], day, max_age)
    return {RULES[0]: share_counts.first_of([engine], day, max_age), RULES[1]: share_counts.first_of([cover], day, max_age),
            RULES[2]: share_counts.first_of([engine, cover], day, max_age),
            RULES[3]: share_counts.first_of([cover, engine], day, max_age),
            RULES[4]: newer, RULES[5]: newer or share_counts.first_of([average], day, max_age)}


def main() -> int:
    number, earlier = company_numbers()
    name_dates = []
    for index in INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        name_dates += [(index, row.month, date.fromisoformat(str(row.as_of)[:10]), date.fromisoformat(str(row.entry)[:10]), row.key)
                       for row in table.itertuples()]

    def cik_for(key: str, entry: date) -> str | None:
        for row in earlier.get(key, []):
            if row["cik"] and row["first_day"] <= entry.isoformat() <= row["last_day"]:
                return row["cik"]
        return number.get(key)

    series_cache: dict[str, dict | None] = {}
    first_report: dict[str, date | None] = {}
    inventory: Counter = Counter()

    def series_for(cik: str) -> dict | None:
        if cik not in series_cache:
            facts = facts_file(cik)
            series_cache[cik] = sources_of(facts) if facts is not None else None
            if facts is not None:
                inventory.update(tags_in_shares(facts))
                first_report[cik] = first_report_filed(facts)
        return series_cache[cik]

    groups = [("all", lambda index, month: True)] + [(index, lambda i, m, index=index: i == index) for index in INDEXES] \
        + [(f"{index}, months before {LOCK_MONTH}", lambda i, m, index=index: i == index and m < LOCK_MONTH) for index in INDEXES] \
        + [(f"{index}, months from {LOCK_MONTH}", lambda i, m, index=index: i == index and m >= LOCK_MONTH) for index in INDEXES]
    total = Counter()
    has_source = {group: Counter() for group, _ in groups}                       # [group][(source, max_age)]
    covered = {group: Counter() for group, _ in groups}                          # [group][(rule, max_age)]
    by_year = {index: {} for index in INDEXES}                                   # [index][year][rule]
    ages = {source: [] for source in SOURCES}
    ratios = {pair: [] for pair in PAIRS}
    left = Counter()
    left_names: dict[str, Counter] = {}
    names_seen, names_with = set(), {rule: set() for rule in RULES}
    example = None

    for index, month, as_of, entry, key in name_dates:
        mine = [group for group, belongs in groups if belongs(index, month)]
        for group in mine:
            total[group] += 1
        year = by_year[index].setdefault(month[:4], Counter())
        year["name_dates"] += 1
        names_seen.add((index, key))
        cik = cik_for(key, entry)
        series = series_for(cik) if cik else None
        if series is None:
            why = "no SEC company number" if not cik else "no facts file"
            left[why] += 1
            left_names.setdefault(why, Counter())[key] += 1
            continue
        counts = {source: share_counts.as_of(series[source], as_of) for source in SOURCES}
        for source in SOURCES:
            if counts[source] is not None:
                ages[source].append(counts[source]["age_days"])
            for max_age in MAX_AGES:
                if counts[source] is not None and (max_age is None or counts[source]["age_days"] <= max_age):
                    for group in mine:
                        has_source[group][(source, max_age)] += 1
        for max_age in MAX_AGES:
            for rule, count in by_rule(counts, as_of, max_age).items():
                if count is not None:
                    for group in mine:
                        covered[group][(rule, max_age)] += 1
                    if max_age == BY_YEAR_AGE:
                        year[rule] += 1
                        names_with[rule].add((index, key))
        for first, second in PAIRS:
            a, b = counts[first], counts[second]
            if a and b and a["age_days"] <= AGREE_WITHIN_DAYS and b["age_days"] <= AGREE_WITHIN_DAYS and a["value"] > 0:
                ratios[(first, second)].append(b["value"] / a["value"])
        if by_rule(counts, as_of, BY_YEAR_AGE)[RULES[5]] is None:
            if any(counts[s] is not None for s in ("engine tag", "cover page", "average")):
                why = f"every count is over {BY_YEAR_AGE} days old"
            elif first_report[cik] is None or first_report[cik] > as_of:
                why = "the company number held has no annual or quarterly report filed by that day"
            else:
                why = "its reports hold no count under any source"
            left[why] += 1
            left_names.setdefault(why, Counter())[key] += 1
        if (index, key, month) == EXAMPLE:
            example = {"as_of": as_of.isoformat(),
                       **{source: (None if counts[source] is None else
                                   {"shares": counts[source]["value"], "describes": counts[source]["on"].isoformat(),
                                    "filed": counts[source]["filed"].isoformat(), "age_days": counts[source]["age_days"]})
                          for source in SOURCES}}

    def share(n: int, of: int) -> float | None:
        return round(100 * n / of, 1) if of else None

    def label(max_age) -> str:
        return "no limit" if max_age is None else f"{max_age} days"

    def spread(values: list[float]) -> dict:
        ordered = sorted(values)
        at = lambda q: ordered[min(len(ordered) - 1, int(q * len(ordered)))]  # noqa: E731
        return {"n": len(ordered), "median": round(median(ordered), 1), "p90": at(0.90), "p99": at(0.99), "largest": ordered[-1]} if ordered else {"n": 0}

    def agreement(values: list[float]) -> dict:
        n = len(values)
        within = lambda x: share(sum(abs(v - 1) <= x for v in values), n)  # noqa: E731
        return {"name_dates": n, "median_ratio": round(median(values), 4) if values else None, "within_2pct": within(0.02),
                "within_5pct": within(0.05), "within_10pct": within(0.10),
                "beyond_50pct": share(sum(abs(v - 1) > 0.5 for v in values), n)}

    companies = len([c for c in series_cache.values() if c is not None])
    out = {"run": engine_pin.stamp(),
           "what_this_is": "a measurement for the owner's choice of the share-count rule; no rule is chosen; no price, return "
                           "or score was read",
           "name_dates": dict(total), "companies_with_a_facts_file": companies,
           "names": len(names_seen),
           "inventory_tags_counted_in_shares_by_companies_using_them": [
               {"tag": tag, "companies": n, "share_of_companies": share(n, companies)} for tag, n in inventory.most_common(30)],
           "a_source_has_a_count_pct_of_name_dates": {
               group: {source: {label(a): share(has_source[group][(source, a)], total[group]) for a in MAX_AGES} for source in SOURCES}
               for group, _ in groups},
           "a_rule_gives_a_count_pct_of_name_dates": {
               group: {rule: {label(a): share(covered[group][(rule, a)], total[group]) for a in MAX_AGES} for rule in RULES}
               for group, _ in groups},
           f"by_year_at_{BY_YEAR_AGE}_days_pct_of_name_dates": {
               index: {year: {"name_dates": row["name_dates"], **{rule: share(row[rule], row["name_dates"]) for rule in RULES}}
                       for year, row in sorted(by_year[index].items())} for index in INDEXES},
           f"names_with_a_count_on_any_of_their_dates_at_{BY_YEAR_AGE}_days": {rule: len(names_with[rule]) for rule in RULES},
           "age_of_the_newest_public_count_days": {source: spread(ages[source]) for source in SOURCES},
           f"do_two_sources_agree_both_within_{AGREE_WITHIN_DAYS}_days": {f"{second} over {first}": agreement(ratios[(first, second)])
                                                                            for first, second in PAIRS},
           f"left_with_no_count_under_rule_6_at_{BY_YEAR_AGE}_days": {
               why: {"name_dates": n, "names": len(left_names[why]), "the_most": left_names[why].most_common(25)}
               for why, n in left.most_common()},
           "the_example_walmart_on_1_june_2024": example}
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())

    print(f"name-dates: {dict(total)}")
    print(f"names: {len(names_seen)} | companies with a facts file: {companies}")
    print("\nTAGS COUNTED IN SHARES, by companies using them (2015 on):")
    for row in out["inventory_tags_counted_in_shares_by_companies_using_them"][:14]:
        print(f"   {row['companies']:5d} ({row['share_of_companies']}%)  {row['tag']}")
    for group in ("all", *INDEXES, *(g for g, _ in groups[3:])):
        print(f"\n{group.upper()} ({total[group]} name-dates). Share with a count, by maximum age "
              f"({', '.join(label(a) for a in MAX_AGES)}):")
        for source in SOURCES:
            print(f"   source {source:11s} " + "  ".join(f"{share(has_source[group][(source, a)], total[group]):5.1f}" for a in MAX_AGES))
        for rule in RULES:
            print(f"   {rule:62s} " + "  ".join(f"{share(covered[group][(rule, a)], total[group]):5.1f}" for a in MAX_AGES))
    print(f"\nBY YEAR at {BY_YEAR_AGE} days, rules 1, 2, 5 and 6:")
    for index in INDEXES:
        for year, row in out[f"by_year_at_{BY_YEAR_AGE}_days_pct_of_name_dates"][index].items():
            print(f"   {index} {year}: {row['name_dates']:5d} name-dates | " + " | ".join(f"{row[RULES[i]]:5.1f}" for i in (0, 1, 4, 5)))
    print("\nAGE of the newest public count, days:")
    for source in SOURCES:
        print(f"   {source:11s} {out['age_of_the_newest_public_count_days'][source]}")
    print(f"\nDO TWO SOURCES AGREE (both within {AGREE_WITHIN_DAYS} days):")
    for name, row in out[f"do_two_sources_agree_both_within_{AGREE_WITHIN_DAYS}_days"].items():
        print(f"   {name:28s} {row}")
    print(f"\nLEFT with no count under rule 6 at {BY_YEAR_AGE} days:")
    for why, row in out[f"left_with_no_count_under_rule_6_at_{BY_YEAR_AGE}_days"].items():
        print(f"   {row['name_dates']:6d} name-dates, {row['names']:4d} names: {why}; the most: {row['the_most'][:12]}")
    print(f"\nWALMART, the month of June 2024: {example}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
