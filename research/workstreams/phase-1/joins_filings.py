"""What each company's own filings say happened at a join between two price
files (the owner, 4 Dec 2026; registry phase_1_decisions, joins_between_two_files).

A name's bars can come from two price files: an earlier ticker, then today's
(price_pieces.csv). The owner's rule: a return crosses the join only where it is
shown to be the same shares. One way to show it is the company's own filing
saying one share became one share with nothing handed out to shareholders at
the join. Every other join gives no return.

This script gathers. For each of the 12 joins not yet ruled it lists what the
companies on the two sides filed in the days around the join (current reports,
delisting notices), fetches the current reports once, and prints the sentences
about exchange terms, distributions and ticker symbols. The lead then reads
them and writes each ruling, with the filing it rests on, in price_pieces.csv.
Nothing is decided here.

SEC calls: filing indexes and older filing lists not yet saved, and the main
document of each current report listed, saved once under
research/data/raw/edgar_phase1/filings_read/. Start-up reads the one identity
line from the main folder's .env. No price, score or return is read.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/joins_filings.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import pull  # noqa: E402

pull.start_up_sec()

import json  # noqa: E402
import os  # noqa: E402
import re  # noqa: E402
from datetime import date, datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import annual_reports as reports  # noqa: E402
from research.lab import engine_pin, paths  # noqa: E402
from research.lab0 import edgar_raw, guard, manifest  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "joins_filings.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"
DAYS_BEFORE, DAYS_AFTER = 12, 8
MOST_REPORTS = 6                  # current reports read for one company at one join, nearest the join first
READ = {"8-K", "8-K12B", "8-K12G3", "8-K/A"}
LISTED = READ | {"25", "25-NSE", "15-12B", "15-12G", "10-12B", "10-12B/A", "S-4", "424B3", "425"}
WORDS = re.compile(
    r"exchange ratio|converted into|right to receive|was converted|were converted|one[- ]for[- ]one|"
    r"spin-?off|distribut|separation|ticker|symbol|(?:begin|began|commence[ds]?|ceased?) trading|"
    r"stock dividend|class c|transfer(?:red)? (?:its|the) (?:stock exchange )?listing|listing of (?:its|the)",
    re.IGNORECASE)

# key, the join's two days (price_pieces.csv), and the SEC company number on each side.
JOINS = [
    {"key": "BBWI", "last": "2021-08-02", "first": "2021-08-03", "ciks": ["0000701985"]},
    {"key": "SKYD", "last": "2025-08-06", "first": "2025-08-07", "ciks": ["0000813828", "0002041610"]},
    {"key": "CXT", "last": "2023-04-03", "first": "2023-04-04", "ciks": ["0000025445"]},
    # WLY and UAA: nothing was filed in the usual window, so the window before the join is widened to
    # 75 days (a ticker change and a share dividend are announced weeks ahead).
    # WLY again: its one current report in that window (results, 8 March 2022) does not speak of the
    # ticker. So its next annual report is read too (filed within 120 days after the join).
    {"key": "WLY", "last": "2022-03-31", "first": "2022-04-01", "ciks": ["0000107140"], "days_before": 75,
     "days_after": 120, "also_read": ["10-K"]},
    {"key": "VTRS", "last": "2020-11-16", "first": "2020-11-17", "ciks": ["0001623613", "0001792044"]},
    {"key": "PRG", "last": "2020-11-30", "first": "2020-12-01", "ciks": ["0001808834"]},
    {"key": "LIN", "last": "2018-10-30", "first": "2018-10-31", "ciks": ["0000884905", "0001707925"]},
    {"key": "JHG", "last": "2017-05-26", "first": "2017-05-30", "ciks": ["0001065865", "0001274173"]},
    {"key": "XL", "last": "2016-07-22", "first": "2016-07-25", "ciks": ["0000875159"]},
    {"key": "DHC", "last": "2016-06-30", "first": "2016-07-01", "ciks": ["0001075415"]},
    {"key": "SVC", "last": "2016-06-30", "first": "2016-07-01", "ciks": ["0000945394"]},
    {"key": "UAA", "last": "2016-04-07", "first": "2016-04-08", "ciks": ["0001336917"], "days_before": 75},
]


def index_of(cik: str, counter: dict) -> dict:
    """The company's filing index: Phase 0's saved copy, else the lab's, else fetched once into the lab's."""
    for folder in (paths.raw("edgar", "submissions"), paths.raw("edgar_phase1", "submissions")):
        path = folder / f"CIK{cik}.submissions.json.gz"
        if path.is_file():
            return edgar_raw.read_json(path)
    counter["filing_indexes"] += 1
    return edgar_raw.read_json(edgar_raw.submissions_path(cik, paths.raw("edgar_phase1", "submissions")))


def all_filings(index: dict, counter: dict) -> list[dict]:
    from engine.data_sources import edgar_client

    folder = paths.raw("edgar_phase1", "submissions_older")
    blocks = [index["filings"]["recent"]]
    for part in index["filings"].get("files", []):
        path = folder / part["name"]
        if not path.is_file():
            path.write_bytes(edgar_client._throttled_get(f"https://data.sec.gov/submissions/{part['name']}").content)
            counter["older_filing_lists"] += 1
        blocks.append(json.loads(path.read_text(encoding="utf-8")))
    out = []
    for block in blocks:
        items = block.get("items") or [""] * len(block.get("form", []))
        for form, day, accession, document, item in zip(block.get("form", []), block.get("filingDate", []),
                                                        block.get("accessionNumber", []), block.get("primaryDocument", []), items):
            out.append({"form": form, "filed": day, "accession": accession, "document": document, "items": item})
    return out


def filing_text(cik: str, filing: dict, counter: dict) -> str:
    from engine.data_sources import edgar_client

    folder = paths.raw("edgar_phase1", "filings_read")
    path = folder / f"CIK{cik}_{filing['accession']}_{filing['document'].replace('/', '_')}"
    if not path.is_file():
        url = (f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/"
               f"{filing['accession'].replace('-', '')}/{filing['document']}")
        body = edgar_client._throttled_get(url).content
        partial = path.with_name(path.name + ".part")
        partial.write_bytes(body)
        os.replace(partial, path)
        counter["filings"] += 1
    return reports.as_text(path.read_text(encoding="utf-8", errors="replace"))


def sentences(text: str) -> list[str]:
    found = []
    for part in re.split(r"(?<=[.;])\s+(?=[A-Z(])", text):
        part = " ".join(part.split())
        if WORDS.search(part) and 40 <= len(part) and part[:300] not in [f[:300] for f in found]:
            found.append(part[:700])
    return found


def main() -> int:
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    errors: dict[str, str] = {}
    out_rows = []
    for join in JOINS:
        last, first = date.fromisoformat(join["last"]), date.fromisoformat(join["first"])
        lo = (last - timedelta(days=join.get("days_before", DAYS_BEFORE))).isoformat()
        hi = (first + timedelta(days=join.get("days_after", DAYS_AFTER))).isoformat()
        read_forms = READ | set(join.get("also_read", []))
        row = {**join, "window": [lo, hi], "companies": []}
        for cik in join["ciks"]:
            entry = {"cik": cik}
            try:
                index = index_of(cik, calls)
                entry["sec_name"] = index.get("name")
                entry["former_names"] = [f"{f.get('name')} (to {str(f.get('to'))[:10]})" for f in index.get("formerNames", [])]
                near = sorted((f for f in all_filings(index, calls)
                               if f["form"] in LISTED | read_forms and lo <= f["filed"] <= hi), key=lambda f: f["filed"])
                entry["filed_near_the_join"] = [f"{f['filed']} {f['form']} {f['accession']} items {f['items']}" for f in near]
                to_read = sorted((f for f in near if f["form"] in read_forms and f["document"]),
                                 key=lambda f: abs((date.fromisoformat(f["filed"]) - first).days))[:MOST_REPORTS]
                entry["read"] = []
                for filing in sorted(to_read, key=lambda f: f["filed"]):
                    entry["read"].append({"filed": filing["filed"], "form": filing["form"], "accession": filing["accession"],
                                          "items": filing["items"], "sentences": sentences(filing_text(cik, filing, calls))})
            except Exception as exc:  # noqa: BLE001 - named in the report
                errors[f"{join['key']} {cik}"] = f"{type(exc).__name__}: {str(exc)[:160]}"
            row["companies"].append(entry)
        out_rows.append(row)

    folder = paths.raw("edgar_phase1", "filings_read")
    if calls["filings"]:
        files = sorted(p.name for p in folder.glob("*") if p.is_file() and p.name != manifest.MANIFEST)
        made = manifest.record(folder, pulled_at=datetime.now(timezone.utc),
                               source="SEC EDGAR, single filings read for a fact (research/workstreams/phase-1)",
                               entries=[{"file": f, "rows": 1, "query": "GET sec.gov/Archives, see the script"} for f in files])
        home = REPO_RAW / "edgar_phase1" / "filings_read"
        if home.resolve() != folder.resolve():
            home.mkdir(parents=True, exist_ok=True)
            os.replace(made, home / manifest.MANIFEST)
    for name, counted in (("submissions", "filing_indexes"), ("submissions_older", "older_filing_lists")):
        if calls[counted]:
            where = paths.raw("edgar_phase1", name)
            files = sorted(p.name for p in where.glob("*") if p.is_file() and p.name != manifest.MANIFEST)
            made = manifest.record(where, pulled_at=datetime.now(timezone.utc),
                                   source=f"SEC EDGAR, {name}, for the lab's new names (research/workstreams/phase-1)",
                                   entries=[{"file": f, "rows": 1, "query": "GET sec.gov, see the script"} for f in files])
            home = REPO_RAW / "edgar_phase1" / name
            if home.resolve() != where.resolve():
                os.replace(made, home / manifest.MANIFEST)

    out = {"run": engine_pin.stamp(), "joins": len(out_rows), "sec_calls": calls, "errors": errors, "rows": out_rows}
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())
    print(f"joins: {len(out_rows)} | SEC calls: {calls} | errors: {errors}")
    for row in out_rows:
        print(f"\n=== {row['key']}: {row['last']} -> {row['first']}")
        for company in row["companies"]:
            print(f"  {company['cik']} {company.get('sec_name')} | former {str(company.get('former_names'))[:160]}")
            for line in company.get("filed_near_the_join", []):
                print(f"     filed: {line}")
            for filing in company.get("read", []):
                print(f"     READ {filing['filed']} {filing['form']} {filing['accession']}: {len(filing['sentences'])} sentence(s)")
    print(f"\nwrote {OUT}")
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
