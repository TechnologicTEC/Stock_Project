"""The trading symbols of the companies handed out in the 13 spin-offs left "as
is" that have no cited symbol, READ IN THE COMPANY'S OWN FILINGS (the owner, 8 Dec
2026: "Yes to reading filings for the 13 with no cited symbol, calls counted
first."). It GATHERS passages for the lead to read. It rules nothing: a
symbol goes into spin_off_terms_as_is.csv by hand, with the filing's number
and the sentence. Written and committed before it is run.

THE 13 EVENTS are the ones results/spin_off_as_is_dry_run.json lists with no
cited symbol in the saved filings. For three of them (HPE's two, TT's) the
business was merged the same day into a company that already traded, and the
company read is that ACQUIRER (the owner's rule of 8 Dec, registry phase-1.yaml,
merged_the_same_day_into_a_company_that_already_traded).

THE COMPANY, never guessed: spin_off_symbol_companies.csv gives, for each
event, the name the PARENT'S saved filing uses (with that filing's number and
sentence) and every company number SEC's saved name list
(research/data/raw/edgar_names/cik-lookup-data.txt) holds under that name.
Where the list holds two (Livent), both are read and the filings decide.
Each number is confirmed here by its own filings: it must have filed an
annual report (10-K, 10-KT, 20-F or 40-F) within 500 days after the day.

WHAT IS READ for a company and the event's day E, the way SMTA's symbol was
cited on 7 Dec (spirit_mta_symbol.py) and with the windows of
split_list_filings.py:
  current reports   every 8-K, 8-K/A, 8-K12B, 8-K12G3 and 6-K it filed from
                    30 days before E to 10 days after it
  annual reports    the LAST one it filed before E, if any (a company that
                    already traded states its symbol there), and the FIRST
                    one it filed on or after E
For each document: how often the plain word "symbol" occurs, as a check on
the pattern, and every passage around it (the cover's "Trading Symbol(s)"
table included). AND THE RATE, for the events whose parent's saved filings do
not state one (XRX, HSIC, FMC, and TT's shares of the business a share): how
often "for each" and "for every" occur, and the passages that give shares of
one company for each or every share of another, a distribution ratio or an
exchange ratio.

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.
    --lists        fetch only the filing lists that are not saved, then stop
    (nothing)      the read

SEC: 0.11 s apart (the engine's own throttle), one script at a time. Filings
only. No price, no return, no score.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/spin_off_symbols.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import successor_filings as succession  # noqa: E402  (starts on the scratch database and reads the one identity line)

import csv  # noqa: E402
import re  # noqa: E402
from datetime import date, timedelta  # noqa: E402

from research.lab import engine_pin, paths, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

joins = succession.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "spin_off_symbols.json"
TABLE = HERE / "spin_off_symbol_companies.csv"
DAYS_BEFORE, DAYS_AFTER = 30, 10
ANNUAL_WITHIN = 500
CURRENT = {"8-K", "8-K/A", "8-K12B", "8-K12G3", "6-K"}
ANNUAL = {"10-K", "10-KT", "20-F", "40-F"}
SAYS = re.compile(r"[^.]{0,260}\b(?:symbols?|ticker)\b[^.]{0,200}", re.IGNORECASE)
SAYS_RATE = re.compile(r"[^.]{0,260}(?:shares? of [^.]{0,80}\bfor (?:each|every)\b|distribution ratio|exchange ratio)[^.]{0,220}", re.IGNORECASE)
MOST_PASSAGES = 12


def saved_path(cik: str, filing: dict) -> Path:
    return paths.raw("edgar_phase1", "filings_read") / f"CIK{cik}_{filing['accession']}_{filing['document'].replace('/', '_')}"


def chosen(filings: list[dict], day: date) -> dict:
    """What is read for one company and one day: its current reports in the window (nearest the day first),
    the last annual report it filed before the day and the first it filed on or after it. The same function
    counts and picks."""
    lo, hi = (day - timedelta(days=DAYS_BEFORE)).isoformat(), (day + timedelta(days=DAYS_AFTER)).isoformat()
    current = sorted((f for f in filings if f["form"] in CURRENT and lo <= f["filed"] <= hi and f["document"]),
                     key=lambda f: (abs((date.fromisoformat(f["filed"]) - day).days), f["filed"], f["accession"]))
    annual = sorted((f for f in filings if f["form"] in ANNUAL and f["document"]), key=lambda f: (f["filed"], f["accession"]))
    before = [f for f in annual if f["filed"] < day.isoformat()]
    after = [f for f in annual if f["filed"] >= day.isoformat()]
    confirmed = bool(after) and after[0]["filed"] <= (day + timedelta(days=ANNUAL_WITHIN)).isoformat()
    return {"current": current, "annual": before[-1:] + after[:1], "filed_an_annual_report_within_500_days_after": confirmed}


def _gathered(pattern: re.Pattern, flat: str) -> list[str]:
    found = []
    for match in pattern.finditer(flat):
        passage = match.group(0).strip()
        if passage[:80] not in [p[:80] for p in found]:
            found.append(passage[:520])
    return found[:MOST_PASSAGES]


def passages(text: str) -> dict:
    flat = " ".join(text.split())
    low = flat.lower()
    return {"chars": len(flat), "the_word_symbol_occurs": low.count("symbol"), "passages": _gathered(SAYS, flat),
            "the_words_for_each_or_for_every_occur": low.count("for each") + low.count("for every"), "rate_passages": _gathered(SAYS_RATE, flat)}


def main(argv: list[str]) -> int:
    count_only, lists_only = "--count-only" in argv, "--lists" in argv
    with open(TABLE, encoding="utf-8", newline="") as handle:
        table = list(csv.DictReader(handle))
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    plan = []
    for row in table:
        day = date.fromisoformat(row["day"])
        if count_only:
            index, filings, lists_not_saved = succession.on_disk(row["cik"])
        else:
            index = joins.index_of(row["cik"], calls)
            filings = joins.all_filings(index, calls)
            lists_not_saved = 0
        picked = chosen(filings, day)
        plan.append({**row, "company_name_in_its_filing_list": index.get("name") if index else None, "lists_to_fetch": lists_not_saved,
                     "filings_in_its_lists": len(filings), **picked})

    documents = [(item["cik"], f) for item in plan for f in item["current"] + item["annual"]]
    distinct = {(cik, f["accession"], f["document"]): (cik, f) for cik, f in documents}
    summary = {"events": len({(row["key"], row["day"]) for row in table}), "companies_to_read": len({row["cik"] for row in table}),
               "filing_lists_not_saved": sum(item["lists_to_fetch"] for item in plan),
               "current_reports": sum(len(item["current"]) for item in plan), "annual_reports": sum(len(item["annual"]) for item in plan),
               "documents": len(distinct), "documents_not_saved": sum(not saved_path(cik, f).is_file() for cik, f in distinct.values()),
               "not_confirmed_by_an_annual_report": [(item["key"], item["day"], item["cik"]) for item in plan
                                                     if not item["filed_an_annual_report_within_500_days_after"]]}
    if count_only or lists_only:
        print(("DRY RUN, no call made. " if count_only else f"FILING LISTS FETCHED: {calls}. ") + str(summary))
        for item in plan:
            print(f"   {item['key']:5s} {item['day']} {item['cik']} {str(item['company_name_in_its_filing_list'])[:34]:34s} lists to fetch "
                  f"{item['lists_to_fetch']} | current {len(item['current'])} | annual {[f['form'] + ' ' + f['filed'] for f in item['annual']]}")
        if count_only:
            print(f"calls a run would make: filing lists {summary['filing_lists_not_saved']} first (then count again); documents "
                  f"{summary['documents_not_saved']} of {summary['documents']}. 0.11 s apart.")
        if lists_only:
            succession.record_what_was_saved(calls)
        guard.assert_scratch(paths.scratch_db())
        return 0

    rows = []
    for item in plan:
        read = []
        for filing in item["current"] + item["annual"]:
            text = joins.filing_text(item["cik"], filing, calls)
            read.append({"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"], "document": filing["document"],
                         **passages(text)})
        rows.append({**{k: item[k] for k in ("key", "day", "handed_out", "cik", "company_name_in_its_filing_list", "read_as",
                                             "filed_an_annual_report_within_500_days_after")}, "documents": read})
    succession.record_what_was_saved(calls)
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "passages gathered for the lead to read; nothing is decided here",
                            "sec_calls": calls, "summary": summary, "rows": rows})
    guard.assert_scratch(paths.scratch_db())
    print(f"companies read: {len(rows)} | SEC calls: {calls} | wrote {OUT.name}")
    for row in rows:
        print(f"{row['key']} {row['day']} {row['cik']} {row['company_name_in_its_filing_list']} ({row['read_as']}) | confirmed by an annual report: "
              f"{row['filed_an_annual_report_within_500_days_after']}")
        for document in row["documents"]:
            print(f"   {document['form']} {document['filed']} {document['accession']} | 'symbol' occurs {document['the_word_symbol_occurs']} times")
            for passage in document["passages"][:3]:
                print("        ...", passage.encode("ascii", "replace").decode()[:330])
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
