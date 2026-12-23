"""Visa's own as-converted share total, read from each of its reports (the owner,
5 Dec 2026: "Visa: use the company's own as-converted total", and at about
6:10pm NZ: "read Visa's as-converted totals from its ~44 reports"). Written
before any call.

WHY. Visa has several classes of share that convert into class A at rates
that change from report to report, and SEC's company-facts file holds no
count and no average for it (CHANGELOG.md, 5 Dec). Each report's Note on
stockholders' equity gives "as-converted class A common stock" for every
class and in total, preferred stock included. The key V is priced on the
class A share, so that total times the class A price is the market cap.

WHAT IS READ. Every annual and quarterly report (10-K, 10-Q) in Visa's saved
filing list filed from 1 July 2015: the report's XBRL data file, found from
the filing's folder listing (two SEC calls a report, 0.11 s apart, saved
once; the method tried on 5 Dec in share_classes_older.py). From it the
facts under Visa's own tag SharesOutstandingAsConvertedBasis:
  the total      the fact given for no class of share, on the newest day the
                 file has one for (the period's end)
  the check      the same tag's facts given for each class on that day,
                 added up: they must come to the total within 2 million
                 (the figures are filed in millions, so each can be half a
                 million out). A report where they do not is listed.
  a known figure the report filed 29 July 2026 must give 1,880,000,000 at 30
                 June 2026, which is what the lead read in it on 5 Dec.
A report with no such fact is LISTED, not filled in: the tag may not go back
to 2015, and that is what this run finds out.

WRITES visa_as_converted.csv, one row a report: the day the total describes,
the day the report was filed, the total. Nothing in the lab uses it until
the ruling for names with more than one class is built.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/visa_as_converted.py [--count-only]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_classes_older as older  # noqa: E402  (starts on the scratch database and reads the one identity line)

import csv  # noqa: E402
import json  # noqa: E402

from research.lab import engine_pin, paths, results, xbrl_instance  # noqa: E402
from research.lab0 import guard  # noqa: E402

succession, joins = older.succession, older.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "visa_as_converted.json"
TABLE = HERE / "visa_as_converted.csv"
KEY, CIK = "V", "0001403161"
FROM = "2015-07-01"
TAG = "SharesOutstandingAsConvertedBasis"
CLASSES_ADD_UP_WITHIN = 2_000_000
KNOWN = ("0001403161-26-000104", "2026-06-30", 1_880_000_000.0)          # read by the lead on 5 Dec 2026


def main(argv: list[str]) -> int:
    count_only = "--count-only" in argv
    if TABLE.is_file():
        raise results.ResultExistsError(f"{TABLE} is already there. Nothing is written over: move it aside first.")
    index, filings, not_saved = succession.on_disk(CIK)
    reports = sorted((f for f in filings if f["form"] in ("10-Q", "10-K") and f["filed"] >= FROM), key=lambda f: f["filed"])
    if count_only:
        calls = 0
        for report in reports:
            listing = older.saved_listing(CIK, report["accession"])
            if not listing.is_file():
                calls += 2
            else:
                chosen = xbrl_instance.instance_file(older.listing_names(json.loads(listing.read_text(encoding="utf-8"))), report["document"])
                calls += bool(chosen) and not older.saved_data(CIK, report["accession"], chosen).is_file()
        print(f"DRY RUN, no call made. Visa's 10-Q and 10-K reports filed from {FROM} in its saved filing list: {len(reports)} "
              f"({reports[0]['filed']} to {reports[-1]['filed']}) | older filing lists not saved (not needed: the saved list reaches "
              f"before {FROM}: {min(f['filed'] for f in filings) < FROM}): {not_saved} | SEC calls a run would make: {calls}")
        guard.assert_scratch(paths.scratch_db())
        return 0

    calls = {"filing_indexes": 0, "older_filing_lists": 0, "folder_listings": 0, "filings": 0}
    rows = []
    for report in reports:
        row = {"key": KEY, "cik": CIK, "form": report["form"], "filed": report["filed"], "accession": report["accession"]}
        names, chosen, data = older.data_file(CIK, report, calls)
        row["data_file"] = chosen
        if chosen is None:
            rows.append({**row, "read": "no single data file in the filing's folder"})
            continue
        try:
            found = xbrl_instance.facts(data, TAG)
        except xbrl_instance.InstanceError as error:
            rows.append({**row, "read": f"the data file could not be read: {error}"})
            continue
        totals = [f for f in found if not f["members"] and f["start"] is None and f["on"] is not None]
        if not totals:
            rows.append({**row, "read": f"no {TAG} fact for the whole company", "facts_under_the_tag": len(found)})
            continue
        newest = max(f["on"] for f in totals)
        total = [f["value"] for f in totals if f["on"] == newest]
        classes = {f["members"].get("StatementClassOfStockAxis"): f["value"] for f in found
                   if f["on"] == newest and f["start"] is None and list(f["members"]) == ["StatementClassOfStockAxis"]}
        row.update({"describes": newest.isoformat(), "as_converted_total": total[0], "classes": classes, "classes_sum": sum(classes.values()),
                    "read": "read" if len(set(total)) == 1 else "more than one total for the day"})
        row["classes_add_up"] = bool(classes) and abs(row["classes_sum"] - total[0]) <= CLASSES_ADD_UP_WITHIN
        rows.append(row)

    succession.record_what_was_saved(calls)
    read = [r for r in rows if r["read"] == "read"]
    known = [r for r in read if r["accession"] == KNOWN[0]]
    known_holds = bool(known) and known[0]["describes"] == KNOWN[1] and known[0]["as_converted_total"] == KNOWN[2]
    out = {"run": engine_pin.stamp(), "what_this_is": "Visa's own as-converted share total, read from each report; nothing in the lab uses it yet",
           "reports": len(reports), "sec_calls": calls, "read": len(read), "not_read": [r for r in rows if r["read"] != "read"],
           "classes_do_not_add_up_to_the_total": [r for r in read if not r["classes_add_up"]],
           "the_known_figure_of_29_july_2026_is_read_the_same": known_holds, "rows": rows}
    results.write_new(OUT, out, default=str)
    with open(TABLE, "x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["key", "cik", "describes", "filed", "as_converted_total", "report", "evidence"])
        for r in read:
            writer.writerow([KEY, CIK, r["describes"], r["filed"], f"{r['as_converted_total']:.0f}", f"{r['form']} {r['filed']} {r['accession']}",
                             f"its own fact {TAG} for the whole company in {r['data_file']}; the classes on that day add up to "
                             f"{r['classes_sum']:,.0f}"])
    guard.assert_scratch(paths.scratch_db())

    print(f"reports: {len(reports)} | SEC calls: {calls} | read: {len(read)} | not read: {len(rows) - len(read)}")
    for r in rows:
        if r["read"] == "read":
            print(f"   {r['form']:5s} filed {r['filed']} describes {r['describes']} total {r['as_converted_total']:,.0f} | classes add up: {r['classes_add_up']} ({r['classes_sum']:,.0f})")
        else:
            print(f"   {r['form']:5s} filed {r['filed']} NOT READ: {r['read']}")
    print(f"the known figure of 29 July 2026 is read the same: {known_holds}")
    print(f"wrote {OUT.name} and {TABLE.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
