"""The names with no share count: how many have more than one class of share,
and does adding up the classes' cover-page counts give a usable count?
(the owner, 5 Dec 2026: "measure how many of the names with no count have more
than one share class, and test summing the per-class cover-page counts. List
classes with a conversion ratio (e.g. Berkshire, Visa) for me; don't guess
ratios.") A MEASUREMENT. Nothing is changed. Written before it is run.

WHY THE COUNTS ARE MISSING, as far as is known: SEC's company-facts files
leave out a fact that is reported for one class of share only. A company with
several classes reports a cover-page count for each class, so the facts file
holds none. The per-class counts are in the report itself.

WHICH NAMES. Every name with 12 or more name-months that have no share count
under the rule because no count is filed or the newest is over 200 days old
(the 12 is the lead's cut: a year or more of the gap; names under it are
counted and not read).

WHAT IS READ. One report a name: the newest annual or quarterly report (10-Q,
else 10-K) in the saved filing index of the company the name was in its last
such month. From it, every cover-page fact "shares outstanding"
(dei:EntityCommonStockSharesOutstanding) with the class of share it is given
for. ONE REPORT A NAME, AND THE NEWEST: older reports, before about 2019,
carry these facts in a separate file and are not read here.

WHAT IS MEASURED for each name:
  classes    how many classes its cover gives a count for
  the sum    the classes' counts added up, one share of each class counted as
             one share
  the test   the sum against the company's newest basic AVERAGE share count
             public when the report was filed (from the facts file). Within
             10%: the classes add up. Otherwise: they DO NOT ADD UP, which is
             what a conversion ratio between classes would look like
             (Berkshire's class B is a fraction of a class A share). Those
             names are LISTED with each class and its count. NO RATIO IS
             GUESSED OR APPLIED.
  A name with no average to test against is listed apart.

SEC calls: one report for each name read, saved once under
research/data/raw/edgar_phase1/filings_read/, 0.11 s apart. A dry run makes
no call. No price, score or return.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/share_classes_cover.py [--count-only]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import successor_filings as succession  # noqa: E402  (starts on the scratch database and reads the one identity line)

import re  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, market_cap, paths, results, share_counts  # noqa: E402
from research.lab0 import guard  # noqa: E402

joins, cover = succession.joins, succession.cover
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "share_classes_cover.json"
READ_FROM = 12                       # name-months without a count from which a name's report is read
ADD_UP_WITHIN = 0.10
CONTEXT = re.compile(r"<xbrli:context\b[^>]*\bid=\"([^\"]+)\"[^>]*>(.*?)</xbrli:context>", re.IGNORECASE | re.DOTALL)
MEMBER = re.compile(r"<xbrldi:explicitMember\b[^>]*dimension=\"([^\"]+)\"[^>]*>\s*([^<\s]+)\s*</xbrldi:explicitMember>", re.IGNORECASE)
FACT = re.compile(r"<ix:nonFraction\b([^>]*)>(.*?)</ix:nonFraction>", re.IGNORECASE | re.DOTALL)
ATTRIBUTE = re.compile(r"([\w:\-]+)=\"([^\"]*)\"")
NAME = "dei:EntityCommonStockSharesOutstanding"


def cover_counts(page: str) -> list[dict]:
    """[{"class", "shares"}] for every cover-page count in one report's page (inline XBRL). "class" is
    the member of the class-of-stock axis the fact is given for, or None where it is given for none."""
    classes = {}
    for context_id, body in CONTEXT.findall(page):
        members = [member for axis, member in MEMBER.findall(body) if "classofstock" in axis.lower()]
        classes[context_id] = members[0].split(":")[-1] if members else None
    out = []
    for attributes, inner in FACT.findall(page):
        given = dict(ATTRIBUTE.findall(attributes))
        if given.get("name") != NAME:
            continue
        text = re.sub(r"<[^>]+>", "", inner).replace(",", "").replace("\xa0", "").strip()
        try:
            shares = float(text) * 10 ** int(given.get("scale") or 0)
        except ValueError:
            continue
        found = {"class": classes.get(given.get("contextRef")), "shares": shares}
        if found not in out:
            out.append(found)
    return out


def main(argv: list[str]) -> int:
    count_only = "--count-only" in argv
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    facts_cache: dict[str, dict | None] = {}
    months: Counter = Counter()
    last_company: dict[str, str] = {}
    for index in cover.INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for item in table.itertuples():
            as_of, entry = date.fromisoformat(str(item.as_of)[:10]), date.fromisoformat(str(item.entry)[:10])
            cik = numbers.number_for(item.key, as_of, entry, today, earlier)
            if not cik:
                continue
            if cik not in facts_cache:
                facts_cache[cik] = cover.facts_file(cik)
            facts = facts_cache[cik]
            if facts is None:
                continue
            if "counts" not in facts:
                facts["counts"] = market_cap.counts_from(facts)
            order = [("cover page", facts["counts"]["cover page"]), ("engine tag", facts["counts"]["engine tag"])]
            if share_counts.newest_of(order, as_of, market_cap.MAX_AGE_DAYS) is None:
                months[item.key] += 1
                last_company[item.key] = cik

    read = sorted(key for key, n in months.items() if n >= READ_FROM)
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    to_fetch = no_index = 0
    rows = []
    for key in read:
        cik = last_company[key]
        index, filings, _ = succession.on_disk(cik)
        reports = sorted((f for f in filings if f["form"] in ("10-Q", "10-K")), key=lambda f: (f["filed"], f["form"] == "10-Q"))
        newest = next((f for f in reversed(reports) if f["form"] == "10-Q"), reports[-1] if reports else None)
        row = {"key": key, "cik": cik, "name": index.get("name"), "name_months_without_a_count": months[key],
               "report": f"{newest['form']} {newest['filed']} {newest['accession']}" if newest else None}
        if newest is None:
            no_index += 1
            row["read"] = "no annual or quarterly report in its saved filing index"
            rows.append(row)
            continue
        saved = paths.raw("edgar_phase1", "filings_read") / f"CIK{cik}_{newest['accession']}_{newest['document'].replace('/', '_')}"
        if count_only:
            to_fetch += not saved.is_file()
            rows.append(row)
            continue
        joins.filing_text(cik, newest, calls)
        found = cover_counts(saved.read_text(encoding="utf-8", errors="replace"))
        average = share_counts.as_of(share_counts.average_series(facts_cache[cik], "us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic"),
                                     date.fromisoformat(newest["filed"]))
        total = sum(c["shares"] for c in found)
        row.update({"classes": len(found), "counts": found, "sum": total,
                    "average": average["value"] if average else None, "average_describes": str(average["on"]) if average else None,
                    "sum_over_average": round(total / average["value"], 4) if average and average["value"] and found else None})
        if not found:
            row["read"] = "no cover-page count found in the report"
        elif len(found) == 1:
            row["read"] = "one count on the cover"
        elif row["sum_over_average"] is None:
            row["read"] = "more than one class; no average to test the sum against"
        elif abs(row["sum_over_average"] - 1) <= ADD_UP_WITHIN:
            row["read"] = "more than one class; the classes add up to the average"
        else:
            row["read"] = "more than one class; the classes DO NOT add up to the average"
        rows.append(row)

    below = {key: n for key, n in months.items() if n < READ_FROM}
    if count_only:
        print(f"DRY RUN, no call made. names with a name-month without a count: {len(months)} | read (12 or more): {len(read)} "
              f"({sum(months[k] for k in read)} name-months) | under 12, not read: {len(below)} ({sum(below.values())} name-months) | "
              f"reports to fetch: {to_fetch} | names with no report in a saved index: {no_index}")
        guard.assert_scratch(paths.scratch_db())
        return 0

    succession.record_what_was_saved(calls)
    out = {"run": engine_pin.stamp(), "what_this_is": "a measurement; nothing is changed; no ratio between classes is guessed or applied",
           "names_with_a_name_month_without_a_count": len(months), "names_read": len(read),
           "name_months_of_the_names_read": sum(months[k] for k in read),
           "names_under_12_not_read": len(below), "name_months_of_those": sum(below.values()), "sec_calls": calls,
           "what_was_found": {what: {"names": n, "name_months": sum(r["name_months_without_a_count"] for r in rows if r["read"] == what)}
                              for what, n in Counter(r["read"] for r in rows).most_common()},
           "rows": rows}
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"names read: {len(read)} | SEC calls: {calls}")
    for what, got in out["what_was_found"].items():
        print(f"   {got['names']:4d} names {got['name_months']:6d} name-months  {what}")
    for what in ("more than one class; the classes DO NOT add up to the average", "more than one class; no average to test the sum against",
                 "one count on the cover", "no cover-page count found in the report"):
        print(f"\n{what.upper()}:")
        for r in sorted((r for r in rows if r["read"] == what), key=lambda r: -r["name_months_without_a_count"])[:40]:
            shown = "; ".join(f"{c['class']} {c['shares']:,.0f}" for c in r.get("counts", []))
            print(f"   {r['key']:6s} {r['name_months_without_a_count']:4d} months | {r['report']} | sum/average {r.get('sum_over_average')} | {shown[:150]}")
    print(f"\nwrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
