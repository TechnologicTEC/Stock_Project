"""Berkshire Hathaway's share count from each of its reports (the owner, 5 Dec
2026, about 7:25pm NZ: "Berkshire: read its ~45 reports as for Visa, cite
them"). Written before any call.

WHY. Berkshire has two classes of share and SEC's company-facts file holds
neither a cover-page count nor (on 128 of 132 months) a quarter's average
for it, because both are filed by class. Each report's own data file holds
the cover-page count of each class.

THE COUNT, in class B shares because the key BRK-B is priced on the class B
share: class A x 1,500 + class B. That is the owner's ruling of 5 Dec, 4:20pm,
and the ratio is the one already cited in share_class_rulings.csv from the
report filed 9 November 2026 ("Each share of Class A common stock is
convertible, at the option of the holder, into 1,500 shares of Class B
common stock"). THE RATIO IS NOT READ AGAIN IN EACH REPORT: a data file
holds figures, not that sentence.

WHAT IS READ. Every annual and quarterly report (10-K, 10-Q) in Berkshire's
filing lists filed from 1 July 2015: its data file, found from the filing's
folder listing (two SEC calls a report, 0.11 s apart, saved once). From it:
  the cover counts  dei EntityCommonStockSharesOutstanding for class A and
                    for class B (research.lab.xbrl_instance.class_counts;
                    research.lab.share_classes.class_b_terms adds them up,
                    and gives nothing unless the cover holds exactly one
                    count of each for one day)
  a check on 1,500  the report's own average share counts (us-gaap
                    WeightedAverageNumberOfSharesOutstandingBasic, every
                    fact, with what each is given for). Berkshire gives an
                    average in "equivalent class A" shares. The script
                    prints, for each report, the average nearest to the
                    cover total divided by 1,500, and the ratio of the two.
                    Near 1 in every report says the 1,500 held in that
                    report. It is printed beside the count and does not
                    change it. A report where no average is within 5% is
                    LISTED.
A report whose cover does not read as one class A and one class B count is
LISTED, not filled in.

Berkshire's saved filing list starts in February 2017. "--lists-only"
fetches the older list first, so that "--count-only" can count the reports
exactly before any is fetched.

WRITES berkshire_class_b_terms.csv, one row a report. Nothing in the lab
uses it until the market cap is built.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/berkshire_class_b_terms.py [--lists-only | --count-only]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_classes_older as older  # noqa: E402  (starts on the scratch database and reads the one identity line)

import csv  # noqa: E402
import json  # noqa: E402

from research.lab import engine_pin, paths, results, share_classes, xbrl_instance  # noqa: E402
from research.lab0 import guard  # noqa: E402

succession, joins = older.succession, older.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "berkshire_class_b_terms.json"
TABLE = HERE / "berkshire_class_b_terms.csv"
KEY, CIK = "BRK-B", "0001067983"
FROM = "2015-07-01"
AVERAGE = "WeightedAverageNumberOfSharesOutstandingBasic"
RATIO_CITED = "10-Q 2026-11-09 0001193125-26-452412"
NEAR = 0.05


def main(argv: list[str]) -> int:
    count_only = "--count-only" in argv
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "folder_listings": 0, "filings": 0}
    if "--lists-only" in argv:
        joins.all_filings(joins.index_of(CIK, calls), calls)
        succession.record_what_was_saved(calls)
        guard.assert_scratch(paths.scratch_db())
        print(f"FILING LISTS ONLY. SEC calls: {calls}")
        return 0
    if TABLE.is_file():
        raise results.ResultExistsError(f"{TABLE} is already there. Nothing is written over: move it aside first.")
    index, filings, not_saved = succession.on_disk(CIK)
    reports = sorted((f for f in filings if f["form"] in ("10-Q", "10-K") and f["filed"] >= FROM), key=lambda f: f["filed"])
    if count_only:
        to_call = 0
        for report in reports:
            listing = older.saved_listing(CIK, report["accession"])
            if not listing.is_file():
                to_call += 2
            else:
                chosen = xbrl_instance.instance_file(older.listing_names(json.loads(listing.read_text(encoding="utf-8"))), report["document"])
                to_call += bool(chosen) and not older.saved_data(CIK, report["accession"], chosen).is_file()
        print(f"DRY RUN, no call made. Berkshire's 10-Q and 10-K reports filed from {FROM} in its saved filing lists: {len(reports)} "
              f"({reports[0]['filed']} to {reports[-1]['filed']}) | older filing lists not saved: {not_saved} | SEC calls a run would make: {to_call}")
        guard.assert_scratch(paths.scratch_db())
        return 0

    rows = []
    for report in reports:
        row = {"key": KEY, "cik": CIK, "form": report["form"], "filed": report["filed"], "accession": report["accession"]}
        names, chosen, data = older.data_file(CIK, report, calls)
        row["data_file"] = chosen
        if chosen is None:
            rows.append({**row, "read": "no single data file in the filing's folder"})
            continue
        try:
            cover = xbrl_instance.class_counts(data)
            averages = xbrl_instance.facts(data, AVERAGE)
        except xbrl_instance.InstanceError as error:
            rows.append({**row, "read": f"the data file could not be read: {error}"})
            continue
        total = share_classes.class_b_terms(cover)
        row["cover"] = [{**c, "on": str(c["on"])} for c in cover]
        if total is None:
            rows.append({**row, "read": "the cover does not read as one class A count and one class B count"})
            continue
        equivalent_a = total["value"] / share_classes.CLASS_B_FOR_ONE_CLASS_A
        nearest = min((a for a in averages if a["value"]), key=lambda a: abs(a["value"] / equivalent_a - 1), default=None)
        row.update({"describes": total["on"].isoformat(), "class_a": total["class_a"], "class_b": total["class_b"], "class_b_terms": total["value"],
                    "equivalent_class_a": equivalent_a, "read": "read",
                    "nearest_own_average": None if nearest is None else
                    {"value": nearest["value"], "given_for": nearest["members"], "period": f"{nearest['start']} to {nearest['on']}",
                     "over_the_cover_total_in_class_a": round(nearest["value"] / equivalent_a, 4)}})
        row["an_own_average_is_near"] = nearest is not None and abs(nearest["value"] / equivalent_a - 1) <= NEAR
        rows.append(row)

    succession.record_what_was_saved(calls)
    read = [r for r in rows if r["read"] == "read"]
    out = {"run": engine_pin.stamp(), "what_this_is": "Berkshire's cover-page counts from each report, in class B shares at 1,500 for one class A; "
                                                      "nothing in the lab uses it yet",
           "the_ratio_is_cited_from": RATIO_CITED, "reports": len(reports), "sec_calls": calls, "read": len(read),
           "not_read": [r for r in rows if r["read"] != "read"],
           "no_own_average_within_5pct": [r for r in read if not r["an_own_average_is_near"]], "rows": rows}
    results.write_new(OUT, out, default=str)
    with open(TABLE, "x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["key", "cik", "describes", "filed", "class_a", "class_b", "class_b_terms", "report", "evidence"])
        for r in read:
            writer.writerow([KEY, CIK, r["describes"], r["filed"], f"{r['class_a']:.0f}", f"{r['class_b']:.0f}", f"{r['class_b_terms']:.0f}",
                             f"{r['form']} {r['filed']} {r['accession']}",
                             f"the cover-page counts of class A and class B in {r['data_file']}; class A x 1,500 + class B, the ratio cited "
                             f"from {RATIO_CITED}"])
    guard.assert_scratch(paths.scratch_db())

    print(f"reports: {len(reports)} | SEC calls: {calls} | read: {len(read)} | not read: {len(rows) - len(read)}")
    for r in rows:
        if r["read"] == "read":
            near = r["nearest_own_average"]
            print(f"   {r['form']:5s} filed {r['filed']} describes {r['describes']} A {r['class_a']:,.0f} B {r['class_b']:,.0f} -> {r['class_b_terms']:,.0f} class B "
                  f"({r['equivalent_class_a']:,.0f} class A) | nearest own average: "
                  + (f"{near['value']:,.0f} x{near['over_the_cover_total_in_class_a']} {near['given_for']}" if near else "none"))
        else:
            print(f"   {r['form']:5s} filed {r['filed']} NOT READ: {r['read']} {r.get('cover', '')}")
    print(f"no own average within 5%: {len(out['no_own_average_within_5pct'])}")
    print(f"wrote {OUT.name} and {TABLE.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
