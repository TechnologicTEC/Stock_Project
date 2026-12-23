"""Evidence for the names with no single SEC company number (the owner's rules of
4 Dec 2026): which candidate company's own annual report, filed in the name's
membership years, shows the traded ticker.

Candidates for a name come from three places, each by NAME against SEC's full
name list: the name matches already found; the name S&P's own press releases
give the company beside that ticker; and the name on Alpha Vantage's delisted
list for that ticker and exit date. A candidate is then judged only on its own
filings: for each, the annual report filed nearest the start and nearest the
end of the membership years is read for the ticker (the cover's trading-symbol
column, or "under the symbol ..." in the text).

This script gathers and prints. The rules are applied in settle_names.py.

SEC calls: a filing index for each new candidate, and the first 2.5 MB of at
most two annual reports per candidate, saved once under
research/data/raw/edgar_phase1/annual_reports/. Start-up reads the one
identity line from the main folder's .env. No price, score or return is read.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/settle_names_evidence.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import pull  # noqa: E402

pull.start_up_sec()

import csv  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
from datetime import date, datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import annual_reports as reports  # noqa: E402
from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, paths  # noqa: E402
from research.lab0 import edgar_raw, guard, manifest  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "settle_names_evidence.json"
NUMBERS = HERE / "results" / "company_numbers_2016.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"
HEAD_BYTES = 2_500_000
ANNUAL = {"10-K", "10-K405", "10-KT"}
# The ticker a name TRADED under, where the log's key is not it. 21st Century Fox traded as FOXA and
# FOX until 19 March 2019 and as TFCFA and TFCF for its last day (the S&P 500 log's own note).
TRADED_AS = {"TFCF": ["FOX", "TFCF"], "TFCFA": ["FOXA", "TFCFA"], "CZR@2020-07-24": ["CZR"]}
# Names where two candidates' reports both state the ticker at some time: every annual report in the
# membership years is read, to see who stated it when.
EVERY_YEAR = {"ARNC", "TCF", "DLPH", "CZR@2020-07-24"}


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


def main() -> int:
    rows = [row for row in json.loads(NUMBERS.read_text(encoding="utf-8"))["rows"] if row["status"] != "matched"]
    with open(paths.must_exist(paths.raw("edgar_names", "cik-lookup-data.txt")), "rb") as handle:
        name_list = numbers.read_name_list(handle)
    releases = [(path.name[:10], reports.as_text(path.read_text(encoding="utf-8", errors="replace")))
                for path in sorted(paths.must_exist(paths.raw("spglobal_press", "releases")).glob("*.html"))]
    from research.lab import press_releases

    table_events = [event for path in sorted(paths.raw("spglobal_press", "releases").glob("*.html"))
                    for event in press_releases.read_summary(path.read_text(encoding="utf-8", errors="replace"))]
    membership = json.loads((HERE / "results" / "membership_2016.json").read_text(encoding="utf-8"))
    row_indexes = {r["key"]: tuple(r["member_months_before_2021_09"])
                   for r in membership["names_before_2021_09"]["new_names"]}
    with open(paths.must_exist(paths.raw("alphavantage", "2026-12-02", "listing_status_delisted.csv")),
              encoding="utf-8", newline="") as handle:
        delisted = list(csv.DictReader(handle))
    index_folder = paths.raw("edgar_phase1", "submissions")
    older_folder = paths.raw("edgar_phase1", "submissions_older")
    report_folder = paths.raw("edgar_phase1", "annual_reports")
    report_folder.mkdir(parents=True, exist_ok=True)
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "annual_reports": 0}
    errors: dict[str, str] = {}

    def by_name(phrases: list[str]) -> tuple[list[str], str | None]:
        """Company numbers for the longest tail of any phrase that SEC's list knows, and that tail."""
        for phrase in phrases:
            for tail in reports.name_tails(phrase):
                if len(tail) < 3:
                    continue
                for tier in ("exact", "loose"):
                    found = numbers.candidates_at([tail], name_list, tier)
                    if found:
                        return found, tail
        return [], None

    out_rows = []
    for row in rows:
        first, last = (date.fromisoformat(d) for d in row["span"])
        tickers = TRADED_AS.get(row["key"], [row["ticker"]])
        sources: dict[str, list[str]] = {}
        for cik in row.get("confirmed") or []:
            sources.setdefault(cik, []).append("name match")
        if row.get("shared_number"):
            sources.setdefault(row["shared_number"], []).append("name match (number shared with another name)")
        release_names = []
        for day, text in releases:
            if (first - timedelta(days=60)).isoformat() <= day <= (last + timedelta(days=60)).isoformat():
                for ticker in tickers:
                    release_names += [n for n in reports.names_for_ticker(text, ticker) if n not in release_names]
        found, used = by_name(release_names)
        for cik in found:
            sources.setdefault(cik, []).append(f"S&P release name '{used}'")
        # The names S&P's summary tables give the companies deleted from the index within a week of the
        # day the log removes this one (a release table has no ticker before mid-2020, so every company
        # deleted then is a candidate; only its own annual report can confirm it).
        table_names = sorted({event["company"] for event in table_events
                              if event["action"] == "removed" and abs((event["date"] - last).days) <= 7
                              and event["index"] in row_indexes.get(row["key"], ())})
        for name in table_names:
            for tier in ("exact", "loose"):
                found = numbers.candidates_at([name], name_list, tier)
                if found:
                    for cik in found:
                        sources.setdefault(cik, []).append(f"S&P release table name '{name}'")
                    break
        av_names = [item["name"] for item in delisted if item["symbol"] in tickers and item["delistingDate"] not in ("", "null")
                    and abs((date.fromisoformat(item["delistingDate"]) - last).days) <= 60]
        found, used = by_name(av_names)
        for cik in found:
            sources.setdefault(cik, []).append(f"Alpha Vantage delisted name '{used}'")

        candidates = []
        for cik in sorted(sources):
            entry = {"cik": cik, "found_by": sources[cik], "annual_reports": []}
            try:
                calls["filing_indexes"] += not (index_folder / f"CIK{cik}.submissions.json.gz").is_file()
                index = edgar_raw.read_json(edgar_raw.submissions_path(cik, index_folder))
                entry["sec_name"] = index.get("name")
                entry["former_names"] = [f.get("name") for f in index.get("formerNames", [])]
                entry["tickers_today"] = index.get("tickers")
                lo, hi = (first - numbers.BEFORE).isoformat(), (last + numbers.AFTER).isoformat()
                annual = sorted((f for f in all_filings(index, older_folder, calls)
                                 if f["form"] in ANNUAL and lo <= f["filed"] <= hi), key=lambda f: f["filed"])
                entry["annual_reports_in_span"] = [f["filed"] for f in annual]
                # Old company against successor needs every year, not just the two ends.
                chosen = annual if row["key"] in EVERY_YEAR else ([annual[0], annual[-1]] if len(annual) > 1 else annual)
                for filing in chosen:
                    text = report_head(cik, filing, report_folder, calls)
                    stated = {ticker: reports.states_ticker(text, ticker) for ticker in tickers}
                    entry["annual_reports"].append({
                        **filing, "chars_read": len(text),
                        "states_ticker": {t: [{"where": h["where"], "snippet": h["snippet"]} for h in hits[:3]]
                                          for t, hits in stated.items() if hits},
                        "registered_shares": reports.registered_shares_section(text)[:700]})
            except Exception as exc:  # noqa: BLE001 - named in the report
                errors[f"{row['key']} {cik}"] = f"{type(exc).__name__}: {str(exc)[:140]}"
            candidates.append(entry)
        out_rows.append({"key": row["key"], "tickers_traded": tickers, "log_names": row["log_names"],
                         "was": row["status"], "span": row["span"], "release_names": release_names,
                         "alpha_vantage_names": av_names, "candidates": candidates})

    for name, where in (("submissions", index_folder), ("submissions_older", older_folder),
                        ("annual_reports", report_folder)):
        files = sorted(p.name for p in where.glob("*") if p.is_file() and p.name != manifest.MANIFEST)
        made = manifest.record(where, pulled_at=datetime.now(timezone.utc),
                               source=f"SEC EDGAR, {name}, for the lab's new names (research/workstreams/phase-1)",
                               entries=[{"file": f, "rows": 1, "query": "GET sec.gov, see the script"} for f in files])
        home = REPO_RAW / "edgar_phase1" / name
        if home.resolve() != where.resolve():
            home.mkdir(parents=True, exist_ok=True)
            os.replace(made, home / manifest.MANIFEST)

    out = {"run": engine_pin.stamp(), "names": len(out_rows), "sec_calls": calls, "errors": errors, "rows": out_rows}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"names: {len(out_rows)} | SEC calls: {calls} | errors: {errors}")
    for row in out_rows:
        print(f"\n{row['key']} (traded as {row['tickers_traded']}; log name {row['log_names']}; was {row['was']}; "
              f"member {row['span'][0]} to {row['span'][1]})")
        if row["release_names"] or row["alpha_vantage_names"]:
            print(f"   S&P release names: {row['release_names'][:3]} | Alpha Vantage: {row['alpha_vantage_names'][:2]}")
        for c in row["candidates"]:
            shows = [f"{r['filed']} {'+'.join(sorted({h['where'] for hits in r['states_ticker'].values() for h in hits})) or 'NOT STATED'}"
                     for r in c["annual_reports"]]
            print(f"   {c['cik']} {str(c.get('sec_name'))[:40]:40s} annual reports in span: "
                  f"{len(c.get('annual_reports_in_span', []))} | ticker stated: {shows} | found by {c['found_by'][0][:40]}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
