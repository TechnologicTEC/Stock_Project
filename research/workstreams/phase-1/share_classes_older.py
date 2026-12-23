"""Do the classes' cover-page counts add up to the quarter's average count on
OLDER reports too? (the owner, 5 Dec 2026, about 4:50pm NZ: for the names with
more than one class of share "use the quarter's average count, marked ...
since it matched the class sum for 62 of 73. Check that agreement on a sample
of older reports too.") A MEASUREMENT. Nothing is changed and the ruling is
not built by this. The sample rule is written here BEFORE any call.

THE NAMES. The 73 names ruled "add the classes up" in
share_class_rulings.csv: the ones whose classes' counts matched their average
on their newest report. That this is "the group" is the lead's reading and
is for the owner to confirm. Berkshire and Visa keep their own ratios and are not
sampled; the 16 names with no market cap are not sampled.

THE SAMPLE, fixed from lists and filing dates only. No share count is read
to choose it.
  - For each name: its name-months with no share count under the rule as it
    stands (as share_classes_cover.py found them), in date order.
  - TWO of them are sampled: the EARLIEST, and the MIDDLE one (place n // 2
    of n). They are months the ruling would really be used on.
  - For each sampled month, THE REPORT is the newest quarterly or annual
    report (10-Q or 10-K) filed on or before the month's as-of day by the
    company the name was that month.
  - A report that was already read on 5 Dec (the name's newest) is not an
    older report and is left out. Two months that lead to one report count
    once.

WHAT IS READ. Each report's XBRL data file, found from the filing's own
folder listing: TWO SEC calls a report (the listing, then the file), 0.11 s
apart, each saved once under research/data/raw/edgar_phase1/filings_read/
(the data file compressed). From it every cover-page count with the class of
share it is given for (research.lab.xbrl_instance, tested).
THIS METHOD HAS NOT BEEN TRIED. On 5 Dec the counts were read from the
report's page, which holds them only in reports from about mid-2019. So
"--try-one" reads ONE report first (the first of the sample in name order)
and prints the folder's files, the file chosen and what was read from it.
The wider run is made only after that has been looked at.

WHAT IS MEASURED for each sampled month:
  the sum       the classes' counts added up, one share of each class
                counted as one share (as on 5 Dec)
  the average   the quarter's average AS THE RULING WOULD USE IT on that
                month's as-of day: us-gaap
                WeightedAverageNumberOfSharesOutstandingBasic over a period
                of 75 to 100 days, first filed value, the newest one public
                on the as-of day, and no more than 200 days old (the
                registry's own reading of "the quarter's average",
                share_count_rule)
  the test      the sum over the average: within 2%, within 5%, within 10%.
                On the newest reports (5 Dec): 62, 68 and 73 of the 73.
  beside it     the sum over the newest average of ANY period public on the
                day the report was filed, which is how 5 Dec compared them.
A split between the day the cover describes and the average's period is not
allowed for: it shows as a miss and is listed.
NO PASS MARK IS SET HERE. Whether the agreement is good enough for the
ruling is the owner's. Every sampled month is listed with its figures, and a
month that could not be measured says why (no report, no single data file,
one count or none on the cover, no quarter's average in age).

SEC calls: counted by "--count-only", which makes none. No price, score or
return.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/share_classes_older.py [--count-only | --try-one]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import successor_filings as succession  # noqa: E402  (starts on the scratch database and reads the one identity line)

import csv  # noqa: E402
import gzip  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, market_cap, paths, results, share_counts, xbrl_instance  # noqa: E402
from research.lab0 import guard  # noqa: E402

joins, cover = succession.joins, succession.cover
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "share_classes_older.json"
OUT_TRIAL = HERE / "results" / "share_classes_older_try_one.json"
RULINGS = HERE / "share_class_rulings.csv"
THE_GROUP = "add the classes up"
QUARTER_DAYS = (75, 100)
BANDS = (0.02, 0.05, 0.10)
INLINE_FROM = "2019-07-01"                 # about when a report's page began to hold these facts


def saved_listing(cik: str, accession: str) -> Path:
    return paths.raw("edgar_phase1", "filings_read") / f"CIK{cik}_{accession}_index.json"


def saved_data(cik: str, accession: str, name: str) -> Path:
    return paths.raw("edgar_phase1", "filings_read") / f"CIK{cik}_{accession}_{name}.gz"


def write_once(path: Path, body: bytes) -> None:
    partial = path.with_name(path.name + ".part")
    partial.write_bytes(body)
    os.replace(partial, path)


def folder_url(cik: str, accession: str) -> str:
    return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}"


def listing_names(listing: dict) -> list[str]:
    return [item["name"] for item in listing["directory"]["item"]]


def data_file(cik: str, filing: dict, calls: dict) -> tuple[list[str], str | None, bytes | None]:
    """(the filing folder's file names, the data file chosen, its bytes). Fetched once, then read from disk."""
    from engine.data_sources import edgar_client

    listing_path = saved_listing(cik, filing["accession"])
    if not listing_path.is_file():
        write_once(listing_path, edgar_client._throttled_get(f"{folder_url(cik, filing['accession'])}/index.json").content)
        calls["folder_listings"] += 1
    names = listing_names(json.loads(listing_path.read_text(encoding="utf-8")))
    chosen = xbrl_instance.instance_file(names, filing["document"])
    if chosen is None:
        return names, None, None
    path = saved_data(cik, filing["accession"], chosen)
    if not path.is_file():
        write_once(path, gzip.compress(edgar_client._throttled_get(f"{folder_url(cik, filing['accession'])}/{chosen}").content))
        calls["filings"] += 1
    return names, chosen, gzip.decompress(path.read_bytes())


def the_sample() -> tuple[list[dict], dict]:
    """The sampled months, [{"key", "cik", "month", "as_of", "which"}], and the companies' facts."""
    with open(RULINGS, encoding="utf-8", newline="") as handle:
        group = {row["key"]: row["report_read"].split()[-1] for row in csv.DictReader(handle) if row["ruling"] == THE_GROUP}
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    facts_of: dict[str, dict | None] = {}
    without: dict[str, dict[date, tuple[str, str]]] = {key: {} for key in group}
    for index in cover.INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for item in table.itertuples():
            if item.key not in group:
                continue
            as_of, entry = date.fromisoformat(str(item.as_of)[:10]), date.fromisoformat(str(item.entry)[:10])
            cik = numbers.number_for(item.key, as_of, entry, today, earlier)
            if not cik:
                continue
            if cik not in facts_of:
                facts_of[cik] = cover.facts_file(cik)
                if facts_of[cik] is not None:
                    facts_of[cik]["counts"] = market_cap.counts_from(facts_of[cik])
            facts = facts_of[cik]
            if facts is None:
                continue
            order = [(name, facts["counts"][name]) for name in market_cap.SOURCES]
            if share_counts.newest_of(order, as_of, market_cap.MAX_AGE_DAYS) is None:
                without[item.key][as_of] = (cik, item.month)
    sample = []
    for key in sorted(group):
        days = sorted(without[key])
        for which, place in (("earliest", 0), ("middle", len(days) // 2)):
            if days and (which == "earliest" or days[place] != days[0]):
                cik, month = without[key][days[place]]
                sample.append({"key": key, "cik": cik, "month": month, "as_of": days[place], "which": which,
                               "name_months_without_a_count": len(days), "read_on_5_dec": group[key]})
    return sample, facts_of


def report_for(filings: list[dict], as_of: date) -> dict | None:
    """The newest 10-Q or 10-K filed on or before the day; the quarterly one where both were filed that day."""
    reports = [f for f in filings if f["form"] in ("10-Q", "10-K") and f["filed"] <= as_of.isoformat()]
    return max(reports, key=lambda f: (f["filed"], f["form"] == "10-Q")) if reports else None


def quarters_average(facts: dict, as_of: date) -> dict | None:
    series = [a for a in share_counts.average_series(facts, "us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic")
              if QUARTER_DAYS[0] <= a["days"] <= QUARTER_DAYS[1]]
    return share_counts.as_of(series, as_of, market_cap.MAX_AGE_DAYS)


def main(argv: list[str]) -> int:
    count_only, try_one = "--count-only" in argv, "--try-one" in argv
    sample, facts_of = the_sample()
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "folder_listings": 0, "filings": 0}

    if count_only:
        seen: set[tuple[str, str]] = set()
        to_call = Counter()
        no_report = same_as_5_dec = unknown = 0
        by_era = Counter()
        for row in sample:
            index, filings, not_saved = succession.on_disk(row["cik"])
            if not index:
                to_call["filing indexes not saved"] += row["cik"] not in {c for c, _ in seen}
                seen.add((row["cik"], ""))
                unknown += 1
                continue
            if (row["cik"], "lists") not in seen:
                seen.add((row["cik"], "lists"))
                to_call["older filing lists not saved"] += not_saved
            report = report_for(filings, row["as_of"])
            if report is None:
                no_report += 1
                continue
            if report["accession"] == row["read_on_5_dec"]:
                same_as_5_dec += 1
                continue
            if (row["cik"], report["accession"]) in seen:
                continue
            seen.add((row["cik"], report["accession"]))
            by_era["filed before July 2019" if report["filed"] < INLINE_FROM else "filed from July 2019"] += 1
            listing = saved_listing(row["cik"], report["accession"])
            if not listing.is_file():
                to_call["folder listings"] += 1
                to_call["data files"] += 1
            else:
                chosen = xbrl_instance.instance_file(listing_names(json.loads(listing.read_text(encoding="utf-8"))), report["document"])
                to_call["data files"] += bool(chosen) and not saved_data(row["cik"], report["accession"], chosen).is_file()
        reports = sum(by_era.values())
        print(f"DRY RUN, no call made. names in the group: {len({r['key'] for r in sample})} | sampled months: {len(sample)} "
              f"({dict(Counter(r['which'] for r in sample))})")
        print(f"   older reports to read: {reports} {dict(by_era)} | months whose report is the one read on 5 Dec (left out): {same_as_5_dec} "
              f"| months with no report in the saved lists: {no_report} | months whose company has no saved filing index: {unknown}")
        print(f"   SEC calls a full run would make: {sum(to_call.values())} {dict(to_call)}")
        print("   (a month whose filing index or older list is not saved may add a report: at most 2 more calls each)")
        guard.assert_scratch(paths.scratch_db())
        return 0

    if "--lists-only" in argv:
        # Added 5 Dec 2026 after the dry run: 25 sampled months had no report in the SAVED filing lists. This
        # fetches the lists that are not saved and nothing else, so that the reports can be counted exactly
        # (--count-only) before any of them is fetched.
        for cik in sorted({row["cik"] for row in sample}):
            joins.all_filings(joins.index_of(cik, calls), calls)
        succession.record_what_was_saved(calls)
        guard.assert_scratch(paths.scratch_db())
        print(f"FILING LISTS ONLY. SEC calls: {calls}")
        return 0

    rows, done = [], {}
    for row in sample:
        cik, as_of = row["cik"], row["as_of"]
        out = {**row, "as_of": as_of.isoformat()}
        report = report_for(joins.all_filings(joins.index_of(cik, calls), calls), as_of)
        if report is None:
            rows.append({**out, "read": "no quarterly or annual report filed by the day in its filing lists"})
            continue
        out["report"] = f"{report['form']} {report['filed']} {report['accession']}"
        if report["accession"] == row["read_on_5_dec"]:
            rows.append({**out, "read": "its report is the one read on 5 Dec: not an older report"})
            continue
        if (cik, report["accession"]) in done:
            rows.append({**out, "read": f"the same report as its {done[(cik, report['accession'])]} month: counted once"})
            continue
        done[(cik, report["accession"])] = row["which"]
        names, chosen, data = data_file(cik, report, calls)
        out["data_file"] = chosen
        if chosen is None:
            rows.append({**out, "read": "no single data file in the filing's folder", "folder": names})
            if try_one:
                break
            continue
        try:
            counts = xbrl_instance.class_counts(data)
        except xbrl_instance.InstanceError as error:           # said in the result, not hidden: one bad file must not lose the run
            rows.append({**out, "read": "the data file could not be read", "error": str(error)})
            continue
        total = sum(c["shares"] for c in counts)
        quarter = quarters_average(facts_of[cik], as_of)
        any_period = share_counts.as_of(share_counts.average_series(facts_of[cik], "us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic"),
                                        date.fromisoformat(report["filed"]))
        out.update({"classes": len(counts), "counts": [{**c, "on": str(c["on"])} for c in counts], "sum": total,
                    "quarters_average": quarter["value"] if quarter else None,
                    "quarters_average_describes": str(quarter["on"]) if quarter else None,
                    "sum_over_quarters_average": round(total / quarter["value"], 4) if quarter and quarter["value"] and counts else None,
                    "sum_over_newest_average_of_any_period": round(total / any_period["value"], 4)
                    if any_period and any_period["value"] and counts else None})
        if not counts:
            out["read"] = "no cover-page count in the data file"
        elif len(counts) == 1:
            out["read"] = "one count on the cover"
        elif out["sum_over_quarters_average"] is None:
            out["read"] = "more than one class; no quarter's average in age on the as-of day"
        else:
            out["read"] = "more than one class; measured"
        if try_one:
            out["folder"] = names
        rows.append(out)
        if try_one:
            break

    succession.record_what_was_saved(calls)
    measured = [r for r in rows if r["read"] == "more than one class; measured"]

    def bands(chosen: list[dict], field: str) -> dict:
        got = [r[field] for r in chosen if r.get(field) is not None]
        return {"months": len(got), **{f"within_{int(band * 100)}pct": sum(abs(v - 1) <= band for v in got) for band in BANDS}}

    def era(r: dict) -> str:
        return "report filed before July 2019" if r["report"].split()[1] < INLINE_FROM else "report filed from July 2019"

    result = {"run": engine_pin.stamp(), "what_this_is": "a measurement on a sample of older reports; nothing is changed; no pass mark is set",
              "trial_of_one_report": try_one, "sampled_months": len(sample), "sec_calls": calls,
              "what_was_found": dict(Counter(r["read"].split(":")[0] if r["read"].startswith("the same report") else r["read"]
                                             for r in rows).most_common()),
              "sum_over_the_quarters_average": {"all": bands(measured, "sum_over_quarters_average"),
                                                **{name: bands([r for r in measured if era(r) == name], "sum_over_quarters_average")
                                                   for name in ("report filed before July 2019", "report filed from July 2019")},
                                                **{which: bands([r for r in measured if r["which"] == which], "sum_over_quarters_average")
                                                   for which in ("earliest", "middle")}},
              "sum_over_the_newest_average_of_any_period": bands(measured, "sum_over_newest_average_of_any_period"),
              "rows": rows}
    if try_one:
        results.write_new(OUT_TRIAL, result, default=str)
    else:
        results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())

    if try_one:
        last = rows[-1]
        print(f"TRIAL OF ONE REPORT. SEC calls: {calls}")
        print(f"   {last['key']} month {last['month']} | {last.get('report')} | data file chosen: {last.get('data_file')}")
        print(f"   the folder's files: {last.get('folder')}")
        for c in last.get("counts", []):
            print(f"   {c['class']} {c['shares']:,.0f} on {c['on']}")
        print(f"   sum {last.get('sum')} | quarter's average {last.get('quarters_average')} ({last.get('quarters_average_describes')}) | "
              f"sum over it {last.get('sum_over_quarters_average')} | read: {last['read']}")
        print(f"wrote {OUT_TRIAL.name}")
        return 0

    print(f"sampled months: {len(sample)} | SEC calls: {calls}")
    for what, n in result["what_was_found"].items():
        print(f"   {n:4d}  {what}")
    for name, got in result["sum_over_the_quarters_average"].items():
        print(f"SUM OVER THE QUARTER'S AVERAGE, {name}: {got}")
    print(f"sum over the newest average of any period (the 5 Dec comparison): {result['sum_over_the_newest_average_of_any_period']}")
    print("\nMEASURED AND NOT WITHIN 2%:")
    for r in sorted(measured, key=lambda r: -abs(r["sum_over_quarters_average"] - 1)):
        if abs(r["sum_over_quarters_average"] - 1) > BANDS[0]:
            shown = "; ".join(f"{c['class']} {c['shares']:,.0f}" for c in r["counts"])
            print(f"   {r['key']:6s} {r['month']} ({r['which']}) | {r['report']} | sum/quarter's average {r['sum_over_quarters_average']} | {shown[:140]}")
    print("\nNOT MEASURED:")
    for r in rows:
        if r["read"] != "more than one class; measured" and not r["read"].startswith("the same report"):
            print(f"   {r['key']:6s} {r['month']} ({r['which']}) | {r.get('report')} | {r['read']}")
    print(f"\nwrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
