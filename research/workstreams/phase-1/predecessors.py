"""The SEC company numbers of the PREDECESSOR companies (the owner, 4 Dec 2026;
HANDOFF step 4; before the coverage gate).

Eleven names on today's lists were, for some of their member months in
2016-2021, an earlier company with a different SEC company number
(price_requests_earlier.csv, the rows marked DIFFERENT, and PRG). The filings
of today's company do not cover those months, so the earlier company's number
is needed.

The method is the one the owner set for the new names (CHANGELOG.md, 4 Dec 2026):
  - candidates BY NAME, former names included, against SEC's full name list
    (the exact name; then with legal words dropped; then SEC names containing
    it), widening only when a tier finds nothing;
  - each candidate judged on ITS OWN annual reports filed in the member
    months: does the report state the ticker the name traded under then;
  - exactly one candidate stating it: that is the company (AUTOMATIC);
  - anything else is read by the lead and cited (READINGS), or left unsettled
    and listed. Nothing is guessed.
The name each company is searched under comes from a source already cited in
price_requests_earlier.csv (S&P's release, an SEC former name, the log).

Then the filings (XBRL company facts) of each settled number are fetched,
saved once under research/data/raw/edgar_phase1/companyfacts/.

SEC calls: a filing index per new candidate, older filing lists where needed,
the first 2.5 MB of at most two annual reports per candidate, and one
company-facts file per settled number. Start-up reads the one identity line
from the main folder's .env. No price, score or return is read.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/predecessors.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import pull  # noqa: E402

pull.start_up_sec()

import csv  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
from datetime import date, datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import annual_reports as reports  # noqa: E402
from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, paths  # noqa: E402
from research.lab0 import edgar_raw, guard, manifest  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "predecessors.json"
TABLE = HERE / "predecessors.csv"
REPO_RAW = HERE.parents[1] / "data" / "raw"
HEAD_BYTES = 2_500_000
ANNUAL = {"10-K", "10-K405", "10-KT"}
MOST_CANDIDATES = 15            # more than this for one name: listed, not fetched

# key: today's name on the lists. names: what the earlier company was called, each from the source given.
# tickers: what it traded under then. first, last: the days it was the index member under that company
# (the earlier price piece's own days, price_pieces.csv).
PREDECESSORS = [
    {"key": "SKYD", "names": ["CBS Corp", "ViacomCBS Inc."], "tickers": ["CBS", "VIAC"],
     "first": "2016-01-04", "last": "2021-08-31",
     "names_from": "S&P's release of 27 Nov 2019 ('CBS Corp. (NYSE: CBS)'); SEC's dated ticker lists ('ViacomCBS Inc.' as VIAC)"},
    {"key": "VTRS", "names": ["Mylan N.V."], "tickers": ["MYL"], "first": "2016-01-04", "last": "2020-11-16",
     "names_from": "Alpha Vantage's delisted list ('Mylan N.V.', MYL)"},
    {"key": "LIN", "names": ["Praxair Inc"], "tickers": ["PX"], "first": "2016-01-04", "last": "2018-10-30",
     "names_from": "Alpha Vantage's delisted list ('Praxair Inc', PX)"},
    {"key": "JHG", "names": ["Janus Capital Group Inc"], "tickers": ["JNS"], "first": "2016-01-04", "last": "2017-05-26",
     "names_from": "Alpha Vantage's delisted list ('Janus Capital Group Inc', JNS)"},
    {"key": "FTI", "names": ["FMC Technologies"], "tickers": ["FTI"], "first": "2016-01-04", "last": "2017-01-13",
     "names_from": "the S&P 500 log's name for FTI in 2016"},
    {"key": "AA", "names": ["Alcoa Inc."], "tickers": ["AA"], "first": "2016-01-04", "last": "2016-10-31",
     "names_from": "S&P's release of 24 Oct 2016 ('Alcoa Inc. (NYSE: AA)')"},
    {"key": "ASH", "names": ["Ashland Inc."], "tickers": ["ASH"], "first": "2016-01-04", "last": "2016-09-19",
     "names_from": "the company before SEC's record of 'ASHLAND GLOBAL HOLDINGS INC' (registered 2016-05-31)"},
    {"key": "SNDK", "names": ["SanDisk Corp"], "tickers": ["SNDK"], "first": "2016-01-04", "last": "2016-05-12",
     "names_from": "S&P's release of 10 May 2016 ('SanDisk Corp. (NASD: SNDK)')"},
    {"key": "Q", "names": ["Quintiles IMS Holdings Inc."], "tickers": ["Q"], "first": "2017-08-29", "last": "2017-11-14",
     "names_from": "S&P's release of 24 Aug 2017 ('Quintiles IMS Holdings Inc. (NYSE: Q)')"},
    # The first run searched 'E. I. du Pont de Nemours and Company' and 'DuPont' and found no candidate:
    # SEC's list writes DUPONT as one word. S&P's release of 24 Aug 2017 names 'E. I. du Pont de Nemours
    # and Co.' beside DD. SEC's list has that name spelt four ways (every line of the list holding the
    # word NEMOURS, less today's 'DUPONT DE NEMOURS, INC.', which is the key DWDP, and a foundation). All
    # four are candidates and each is judged on its own annual reports.
    {"key": "DD", "names": ["DUPONT E I DE NEMOURS & CO", "E I DUPONT DENEMOURS & CO",
                            "E I DUPONT DENEMOURS & COMPANY/132-129/", "EI DU PONT DE NEMOURS & CO"],
     "tickers": ["DD"], "first": "2016-01-04", "last": "2017-08-31",
     "names_from": "S&P's release of 24 Aug 2017 ('E. I. du Pont de Nemours and Co.'), in the four spellings SEC's list has for it"},
    # PRG's last day under Aaron's, Inc.: the exchange's delisting notice for 0000706688 (Form 25-NSE) is
    # dated 2020-10-19, a Monday, and its Form 15-12B 2020-10-29; its last quarterly report was filed
    # 2020-07-29. So Aaron's, Inc. was the company under AAN to Friday 2020-10-16. From then to
    # 2020-11-30 the company under AAN was Aaron's Holdings, today's number 0001808834.
    {"key": "PRG", "names": ["Aaron's, Inc.", "Aaron's Inc"], "tickers": ["AAN"], "first": "2016-01-04", "last": "2020-10-16",
     "names_from": "S&P's release of 25 Nov 2020 names the successor 'Aaron's Holdings Co. (NYSE: AAN)'; the earlier company's name is that without 'Holdings'"},
]

# key -> (company number, what was read). Filled in only after the evidence was printed and read; each
# cites the filing it rests on. Empty means every name settled automatically or is listed as unsettled.
READINGS: dict[str, tuple[str, str]] = {
    "VTRS": ("0001623613",
             "Rule 2, old company against successor. Two companies' reports state MYL. 0000069499 (Mylan Inc.) "
             "states it once, in the report filed 2015-03-02 (0000069499-15-000003), whose cover says the shares "
             "trading under MYL are Mylan N.V.'s, 'not Mylan Inc.', and that they 'began trading on the NASDAQ Stock "
             "Market under the symbol \"MYL\" on March 2, 2015'. It filed no annual report after that. 0001623613 "
             "(then Mylan N.V., SEC former name to 2020-11-06) filed an annual report in every year of the member "
             "months, 2016 to 2020, and states MYL in the first and the last (0001623613-16-000046; "
             "0001623613-20-000011, on the cover)."),
    "ASH": ("0001305014",
            "Rule 2, old company against successor. Two companies' reports state ASH. 0001305014 (now Ashland LLC, "
            "SEC former name 'ASHLAND INC.' to 2016-09-20) states it in the report filed 2015-11-20 "
            "(0001305014-15-000119), the last annual report before the member months end. 0001674862 (today's "
            "company) states it in its first annual report, filed 2016-11-21 (0001674862-16-000008), which says "
            "'Ashland Global Holdings Inc.'s common stock began trading on NYSE under the symbol \"ASH\" on September "
            "20, 2016'. So to 19 September 2016 the company under ASH was 0001305014."),
}


def all_filings(index: dict, folder: Path, counter: dict) -> list[dict]:
    """Every filing the index lists, older pages included (each older page is one call, saved once)."""
    from engine.data_sources import edgar_client

    out = []
    blocks = [index["filings"]["recent"]]
    for part in index["filings"].get("files", []):
        path = folder / part["name"]
        if not path.is_file():
            body = edgar_client._throttled_get(f"https://data.sec.gov/submissions/{part['name']}").content
            path.write_bytes(body)
            counter["older_filing_lists"] += 1
        blocks.append(json.loads(path.read_text(encoding="utf-8")))
    for block in blocks:
        for form, day, accession, document in zip(block.get("form", []), block.get("filingDate", []),
                                                  block.get("accessionNumber", []), block.get("primaryDocument", [])):
            out.append({"form": form, "filed": day, "accession": accession, "document": document})
    return out


def report_head(cik: str, filing: dict, folder: Path, counter: dict) -> str:
    """The first HEAD_BYTES of an annual report as text. Saved once."""
    from engine.data_sources import edgar_client

    path = folder / f"CIK{cik}_{filing['accession']}.head.htm"
    if not path.is_file():
        url = (f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/"
               f"{filing['accession'].replace('-', '')}/{filing['document']}")
        response = edgar_client._throttled_get(url, stream=True)
        body = b""
        for block in response.iter_content(1 << 16):
            body += block
            if len(body) >= HEAD_BYTES:
                break
        response.close()
        partial = path.with_name(path.name + ".part")
        partial.write_bytes(body[:HEAD_BYTES])
        os.replace(partial, path)
        counter["annual_reports"] += 1
    return reports.as_text(path.read_text(encoding="utf-8", errors="replace"))


def record(folder: Path, name: str, source: str, query: str, pattern: str = "*") -> None:
    files = sorted(p.name for p in folder.glob(pattern) if p.is_file() and p.name != manifest.MANIFEST)
    made = manifest.record(folder, pulled_at=datetime.now(timezone.utc), source=source,
                           entries=[{"file": f, "rows": 1, "query": query} for f in files])
    home = REPO_RAW / "edgar_phase1" / name
    if home.resolve() != folder.resolve():
        home.mkdir(parents=True, exist_ok=True)
        os.replace(made, home / manifest.MANIFEST)


def main() -> int:
    with open(paths.must_exist(paths.raw("edgar_names", "cik-lookup-data.txt")), "rb") as handle:
        name_list = numbers.read_name_list(handle)
    index_folder = paths.raw("edgar_phase1", "submissions")
    older_folder = paths.raw("edgar_phase1", "submissions_older")
    report_folder = paths.raw("edgar_phase1", "annual_reports")
    facts_folder = paths.raw("edgar_phase1", "companyfacts")
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "annual_reports": 0, "company_facts": 0}
    errors: dict[str, str] = {}

    rows = []
    for item in PREDECESSORS:
        first, last = date.fromisoformat(item["first"]), date.fromisoformat(item["last"])
        ciks, tier = [], None
        for tier in ("exact", "loose", "contains"):
            ciks = numbers.candidates_at(item["names"], name_list, tier) or []
            if ciks:
                break
        row = {**item, "name_tier": tier if ciks else None, "candidates_found": len(ciks), "candidates": []}
        if len(ciks) > MOST_CANDIDATES:
            row["too_many_candidates"] = ciks
            ciks = []
        for cik in ciks:
            entry = {"cik": cik, "annual_reports": []}
            try:
                calls["filing_indexes"] += not (index_folder / f"CIK{cik}.submissions.json.gz").is_file()
                index = edgar_raw.read_json(edgar_raw.submissions_path(cik, index_folder))
                entry["sec_name"] = index.get("name")
                entry["former_names"] = [f"{f.get('name')} (to {str(f.get('to'))[:10]})" for f in index.get("formerNames", [])]
                entry["tickers_today"] = index.get("tickers")
                lo, hi = (first - numbers.BEFORE).isoformat(), (last + numbers.AFTER).isoformat()
                annual = sorted((f for f in all_filings(index, older_folder, calls)
                                 if f["form"] in ANNUAL and lo <= f["filed"] <= hi), key=lambda f: f["filed"])
                entry["annual_reports_in_span"] = [f["filed"] for f in annual]
                for filing in ([annual[0], annual[-1]] if len(annual) > 1 else annual):
                    text = report_head(cik, filing, report_folder, calls)
                    stated = {ticker: reports.states_ticker(text, ticker) for ticker in item["tickers"]}
                    entry["annual_reports"].append({
                        **filing, "chars_read": len(text),
                        "states_ticker": {t: [{"where": h["where"], "snippet": h["snippet"]} for h in hits[:3]]
                                          for t, hits in stated.items() if hits},
                        "registered_shares": reports.registered_shares_section(text)[:500]})
            except Exception as exc:  # noqa: BLE001 - named in the report
                errors[f"{item['key']} {cik}"] = f"{type(exc).__name__}: {str(exc)[:140]}"
            row["candidates"].append(entry)

        stating = reports.companies_stating(row["candidates"])
        by_cik = {c["cik"]: c for c in row["candidates"]}
        if item["key"] in READINGS:
            cik, what = READINGS[item["key"]]
            row.update({"cik": cik, "how": "read by the lead", "evidence": what})
        elif len(stating) == 1:
            cik = stating[0]["cik"]
            shown = "; ".join(f"filed {r['filed']} ({r['accession']}, {r['where']})" for r in stating[0]["reports"])
            others = sum(1 for c in row["candidates"] if c["cik"] != cik and c.get("annual_reports"))
            row.update({"cik": cik, "how": "automatic",
                        "evidence": f"The only candidate whose own annual report states {' or '.join(item['tickers'])}: "
                                    f"{shown}." + (f" {others} other candidate(s) with annual reports in those "
                                                   f"months do not state it." if others else "")})
        else:
            row.update({"cik": None, "how": "NOT SETTLED",
                        "evidence": f"{len(stating)} candidate(s) state the ticker in their own annual reports; "
                                    f"{len(row['candidates'])} candidate(s) by name."})
        row["sec_name"] = by_cik.get(row["cik"], {}).get("sec_name") if row["cik"] else None
        if row["cik"]:
            # When this company itself last filed an annual or quarterly report: where its own filings stop.
            index = edgar_raw.read_json(edgar_raw.submissions_path(row["cik"], index_folder))
            periodic = sorted(f["filed"] for f in all_filings(index, older_folder, calls)
                              if f["form"] in numbers.ANNUAL_OR_QUARTERLY)
            row["periodic_reports"] = {"count": len(periodic), "first_filed": periodic[0] if periodic else None,
                                       "last_filed": periodic[-1] if periodic else None}
        rows.append(row)

    # the filings of each settled number
    facts_folder.mkdir(parents=True, exist_ok=True)
    for row in rows:
        if not row["cik"]:
            continue
        path = facts_folder / f"CIK{row['cik']}.json.gz"
        row["filings_already_held"] = path.is_file()
        if not path.is_file():
            calls["company_facts"] += 1
            try:
                edgar_raw.companyfacts_path(row["cik"], facts_folder)
            except Exception as exc:  # noqa: BLE001 - named in the report
                errors[f"{row['key']} company facts"] = f"{type(exc).__name__}: {str(exc)[:140]}"
        row["filings_saved"] = path.is_file()

    if calls["filing_indexes"]:
        record(index_folder, "submissions", "SEC EDGAR, submissions, for the lab's new names (research/workstreams/phase-1)",
               "GET sec.gov, see the script")
    if calls["older_filing_lists"]:
        record(older_folder, "submissions_older", "SEC EDGAR, submissions_older, for the lab's new names (research/workstreams/phase-1)",
               "GET sec.gov, see the script")
    if calls["annual_reports"]:
        record(report_folder, "annual_reports", "SEC EDGAR, annual_reports, for the lab's new names (research/workstreams/phase-1)",
               "GET sec.gov, see the script")
    if calls["company_facts"]:
        record(facts_folder, "companyfacts",
               "SEC EDGAR XBRL company facts (data.sec.gov/api/xbrl/companyfacts), by research/workstreams/phase-1",
               "GET data.sec.gov/api/xbrl/companyfacts/<file>", "*.json.gz")

    with open(TABLE, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["key", "traded_as", "first_day", "last_day", "cik", "sec_name", "its_last_periodic_report",
                         "how", "name_searched", "evidence"])
        for row in rows:
            writer.writerow([row["key"], "/".join(row["tickers"]), row["first"], row["last"], row["cik"] or "",
                             row["sec_name"] or "", (row.get("periodic_reports") or {}).get("last_filed") or "",
                             row["how"], " | ".join(row["names"]), row["evidence"]])
    out = {"run": engine_pin.stamp(), "names": len(rows), "settled": sum(bool(r["cik"]) for r in rows),
           "sec_calls": calls, "errors": errors, "rows": rows}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"predecessors: {len(rows)} | settled: {out['settled']} | SEC calls: {calls} | errors: {errors}")
    for row in rows:
        print(f"\n{row['key']} (then {row['names']}, traded as {row['tickers']}, {row['first']} to {row['last']}): "
              f"{row['candidates_found']} candidate(s) at tier {row['name_tier']} -> {row['cik']} {row['sec_name']} [{row['how']}]"
              + (f" filings saved: {row.get('filings_saved')}" if row["cik"] else ""))
        if row.get("too_many_candidates"):
            print(f"   more than {MOST_CANDIDATES} companies of that name: not fetched")
        for c in row["candidates"]:
            shows = [f"{r['filed']} " + ("+".join(sorted({h['where'] for hits in r['states_ticker'].values() for h in hits})) or "NOT STATED")
                     for r in c["annual_reports"]]
            print(f"   {c['cik']} {str(c.get('sec_name'))[:38]:38s} former {str(c.get('former_names'))[:70]} | annual reports "
                  f"in span: {len(c.get('annual_reports_in_span', []))} | ticker stated: {shows}")
    print(f"\nwrote {OUT} and {TABLE}")
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
