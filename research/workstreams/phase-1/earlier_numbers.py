"""The EARLIER SEC company numbers of names the lab holds under a later
company's number (the owner, 5 Dec 2026: "The 56 names: approved. Fix their SEC
numbers (dry run first, show me the call count, same pacing)"; registry
phase_1_decisions, company_numbers_of_the_56_names).

WHAT IS WRONG. For 56 names the company number the lab holds has no annual or
quarterly report filed on some of the name's member days (CHANGELOG.md, 5 Dec
2026; 1,008 name-dates). Today's number is a later company's, mostly a new
holding company (Exxon's number first reports on 3 August 2026). The name's
filings on those days are under an earlier number the lab does not hold.

WHICH NAMES ARE LOOKED AT. Worked out here from the lists and the saved facts
files, not typed in: a name-date is "without a report" when the number held
for it has no annual or quarterly report filed by its as-of day.
  - A name with 5 or more such name-dates is searched for an earlier number.
  - A name with 4 or fewer is LISTED AND NOT SEARCHED. Told to the owner on 5 Dec:
    35 names, 61 name-dates, mostly a new company in the months before its
    first report (a spin-off has no earlier filer). A real earlier company can
    hide among them for up to four months; each is named in the result.

THE METHOD is the one the owner set on 4 Dec 2026 for the predecessors
(predecessors.py; research/lab/company_numbers.py, annual_reports.py):
  1. CANDIDATES, never guessed:
     (a) from SEC's dated ticker lists (monthly copies from January 2021,
         research/data/raw/sec_ticker_history): every other company number
         that one of the name's tickers pointed to on a copy dated before
         today's number first reported. The name's tickers are its key and
         every ticker the alias lists give for it.
     (b) only where (a) finds none (the change came before 2021): by NAME
         against SEC's full name list, former names included: the name SEC
         gives today's number, its former names and the names the logs gave
         the key; the exact name, then with legal words dropped, then SEC
         names containing it, widening only when a tier finds nothing but
         today's number. More than 15 candidates: listed, not fetched.
  2. Each candidate is judged on ITS OWN annual reports filed in the months
     without a report: does the first and the last of them state a ticker the
     name traded under.
  3. Exactly one candidate stating it: that is the earlier company
     (AUTOMATIC). Anything else is read by the lead and cited (READINGS), or
     left unsettled and listed. Nothing is guessed.
  4. The filings (XBRL company facts) of each settled number are fetched and
     saved once under research/data/raw/edgar_phase1/companyfacts/.

WHAT IS WRITTEN: earlier_numbers.csv, in predecessors.csv's columns. A row
says: from first_day to last_day the key's company was this number. last_day
is the day before today's number filed its first annual or quarterly report,
so the row covers exactly the days the held number has nothing. This is the owner's
rule 2 (old company against successor: the company filing reports under that
ticker in the membership months), by dates read from the filings.
NOT DECIDED HERE: after the change the lab uses today's number alone, whose
first reports hold only part of the earlier history, so a twelve-month sum can
be missing for up to a year after a change. Whether the earlier company's
filings are carried on across the change is for the owner.

SEC calls, each saved once and never asked for again, through the engine's own
client (0.11 s between calls, declared identity): a filing index per new
candidate, its older filing lists where needed, the first 2.5 MB of at most
two annual reports per candidate, one company-facts file per settled number.
Start-up reads the one identity line from the main folder's .env. No price,
score or return is read.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/earlier_numbers.py [--count-only]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import predecessors as pred  # noqa: E402  (starts on the scratch database and reads the one identity line)

import csv  # noqa: E402
import json  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

import share_counts_cover as cover  # noqa: E402
from research.lab import annual_reports as reports  # noqa: E402
from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, paths  # noqa: E402
from research.lab0 import edgar_raw, guard, identity  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "earlier_numbers.json"
TABLE = HERE / "earlier_numbers.csv"
ALIAS_FILES = [HERE.parent / "ws-00" / "aliases.csv", HERE / "aliases_2016_2021.csv"]
SEARCH_FROM = 5                 # name-dates without a report from which a name is searched (the opening note)
MOST_CANDIDATES = 15
FIRST_DAY = "2016-01-04"

# The dry run found no candidate for two names, because the lists the script reads do not hold what they
# traded as or were called. Each addition cites where it comes from; nothing is from memory.
EXTRA_TICKERS = {
    # price_pieces.csv, SKYD's earlier piece, ruled 4 Dec 2026: "CBS then ViacomCBS then Paramount Global
    # under CBS/VIAC/PARA", its own bars to 2025-08-06.
    "SKYD": ["VIAC", "PARA"],
}
EXTRA_NAMES = {
    # The S&P 500 change log (research/data/raw/wikipedia/2026-12-02/sp500_changes.wikitext): "The Dow
    # Chemical Company renamed to DowDuPont Inc." and "The Dow Chemical Company acquired DuPont."
    "DOW": ["The Dow Chemical Company", "Dow Chemical Company"],
}

# key -> (company number, what was read). Filled in only after the evidence was printed and read; each
# cites the filing it rests on.
READINGS: dict[str, tuple[str, str]] = {
    "STE": ("0001624899",
            "Rule 2, old company against successor. Two companies' annual reports state STE. 0000815065 (STERIS "
            "CORP) states it in the report filed 2015-05-27 (0000815065-15-000004); it filed its last annual or "
            "quarterly report on 2015-10-30 and none in the months without a report. 0001624899 (now STERIS Ltd; "
            "SEC former names 'New STERIS Ltd' to 2015-11-02 and 'STERIS plc' to 2019-04-08) filed 13 annual and "
            "quarterly reports from 2016-02-09 to 2019-02-11, every one of them in those months, and states STE in "
            "the first and the last annual report of the span (0001624899-16-000005; 0001624899-18-000003). So "
            "from 2016 to the day today's number 0001757898 first reported, the company under STE was 0001624899. "
            "Its first report is dated 2016-02-09, so the first two member months of 2016 still have none."),
}


def names_without_a_report() -> dict[str, dict]:
    """{key: {"held", "first_report", "dates": [(index, month, as_of, entry)]}} for every key with a
    name-date whose held number has no annual or quarterly report filed by its as-of day."""
    number, earlier = cover.company_numbers()
    first_report: dict[str, date | None] = {}
    found: dict[str, dict] = {}
    for index in cover.INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for row in table.itertuples():
            as_of, entry = date.fromisoformat(str(row.as_of)[:10]), str(row.entry)[:10]
            cik = next((r["cik"] for r in earlier.get(row.key, []) if r["cik"] and r["first_day"] <= entry <= r["last_day"]),
                       number.get(row.key))
            if not cik:
                continue
            if cik not in first_report:
                facts = cover.facts_file(cik)
                first_report[cik] = cover.first_report_filed(facts) if facts is not None else date.min
            if first_report[cik] == date.min:                      # no facts file at all: another matter
                continue
            if first_report[cik] is None or first_report[cik] > as_of:
                item = found.setdefault(row.key, {"held": cik, "first_report": first_report[cik], "dates": []})
                item["dates"].append((index, row.month, as_of.isoformat(), entry))
    return found


def tickers_of(key: str) -> list[str]:
    """The key and every ticker the alias lists give for it."""
    out = [key]
    for path in ALIAS_FILES:
        for row in cover.rows_of(path):
            if row["canonical"] == key and row["ticker"] not in out:
                out.append(row["ticker"])
    return out + [ticker for ticker in EXTRA_TICKERS.get(key, []) if ticker not in out]


def log_names_of(key: str) -> list[str]:
    out = list(EXTRA_NAMES.get(key, []))
    for path in (HERE.parent / "ws-00" / "past_members.csv", HERE / "new_members.csv"):
        for row in cover.rows_of(path):
            if row["key"] == key and row.get("log_name"):
                out += [name.strip() for name in row["log_name"].split(" / ") if name.strip()]
    return out


def saved_index(cik: str) -> dict | None:
    for folder in (paths.raw("edgar", "submissions"), paths.raw("edgar_phase1", "submissions")):
        path = folder / f"CIK{cik}.submissions.json.gz"
        if path.is_file():
            return edgar_raw.read_json(path)
    return None


def main(argv: list[str]) -> int:
    count_only = "--count-only" in argv
    with open(paths.must_exist(paths.raw("edgar_names", "cik-lookup-data.txt")), "rb") as handle:
        name_list = numbers.read_name_list(handle)
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))
    index_folder = paths.raw("edgar_phase1", "submissions")
    older_folder = paths.raw("edgar_phase1", "submissions_older")
    report_folder = paths.raw("edgar_phase1", "annual_reports")
    facts_folder = paths.raw("edgar_phase1", "companyfacts")
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "annual_reports": 0, "company_facts": 0}
    errors: dict[str, str] = {}

    every = names_without_a_report()
    searched = {key: item for key, item in every.items() if len(item["dates"]) >= SEARCH_FROM}
    not_searched = [{"key": key, "held": item["held"], "first_report_of_the_held_number": str(item["first_report"]),
                     "name_dates_without_a_report": len(item["dates"]), "months": [d[1] for d in item["dates"]]}
                    for key, item in sorted(every.items()) if len(item["dates"]) < SEARCH_FROM]

    rows, to_fetch = [], {"filing_indexes": 0, "annual_reports_at_most": 0, "company_facts_at_most": 0}
    for key, item in sorted(searched.items(), key=lambda kv: -len(kv[1]["dates"])):
        held, first_report = item["held"], item["first_report"]
        first = date.fromisoformat(min(d[3] for d in item["dates"]))
        last = date.fromisoformat(max(d[2] for d in item["dates"]))
        tickers = tickers_of(key)
        held_index = saved_index(held) or {}
        names = [n for n in dict.fromkeys([held_index.get("name") or ""] + [f.get("name") or "" for f in held_index.get("formerNames", [])]
                                          + log_names_of(key)) if n]
        row = {"key": key, "held": held, "held_name": held_index.get("name"), "first_report_of_the_held_number": str(first_report),
               "name_dates_without_a_report": len(item["dates"]),
               "before_2021_09": sum(d[1] < cover.LOCK_MONTH for d in item["dates"]),
               "first": first.isoformat(), "last": last.isoformat(), "tickers": tickers, "names": names, "candidates": []}

        # (a) SEC's dated ticker lists: other numbers a ticker of the name pointed to before today's number reported
        listed: dict[str, dict] = {}
        for copy_day, listing in history:
            if first_report is not None and copy_day >= first_report:
                continue
            for ticker in tickers:
                hit = listing.get(identity._norm(ticker))
                if hit and hit[0] != held:
                    seen = listed.setdefault(hit[0], {"ticker": ticker, "title": hit[1], "copies": 0, "first_copy": copy_day.isoformat()})
                    seen["copies"] += 1
                    seen["last_copy"], seen["title"] = copy_day.isoformat(), hit[1]
        row["from_dated_ticker_lists"] = listed
        ciks, route = sorted(listed), "dated ticker lists"
        if not ciks:                                                # (b) by name, the change came before 2021
            route = None
            for tier in ("exact", "loose", "contains"):
                ciks = [c for c in (numbers.candidates_at(names, name_list, tier) or []) if c != held]
                if ciks:
                    route = f"by name ({tier})"
                    break
        row.update({"route": route, "candidates_found": len(ciks)})
        if len(ciks) > MOST_CANDIDATES:
            row["too_many_candidates"] = ciks
            ciks = []

        for cik in ciks:
            entry = {"cik": cik, "annual_reports": []}
            have_index = (index_folder / f"CIK{cik}.submissions.json.gz").is_file()
            if count_only:
                to_fetch["filing_indexes"] += not have_index
                to_fetch["annual_reports_at_most"] += 2
                row["candidates"].append(entry)
                continue
            try:
                calls["filing_indexes"] += not have_index
                index = edgar_raw.read_json(edgar_raw.submissions_path(cik, index_folder))
                entry["sec_name"] = index.get("name")
                entry["former_names"] = [f"{f.get('name')} (to {str(f.get('to'))[:10]})" for f in index.get("formerNames", [])]
                entry["tickers_today"] = index.get("tickers")
                filings = pred.all_filings(index, older_folder, calls)
                lo, hi = (first - numbers.BEFORE).isoformat(), (last + numbers.AFTER).isoformat()
                annual = sorted((f for f in filings if f["form"] in pred.ANNUAL and lo <= f["filed"] <= hi), key=lambda f: f["filed"])
                periodic = sorted(f["filed"] for f in filings if f["form"] in numbers.ANNUAL_OR_QUARTERLY)
                entry["annual_reports_in_span"] = [f["filed"] for f in annual]
                entry["periodic_reports"] = {"count": len(periodic), "first_filed": periodic[0] if periodic else None,
                                             "last_filed": periodic[-1] if periodic else None,
                                             "filed_in_the_months_without_a_report": sum(first.isoformat() <= d <= last.isoformat() for d in periodic)}
                for filing in ([annual[0], annual[-1]] if len(annual) > 1 else annual):
                    text = pred.report_head(cik, filing, report_folder, calls)
                    stated = {ticker: reports.states_ticker(text, ticker) for ticker in tickers}
                    entry["annual_reports"].append({
                        **filing, "chars_read": len(text),
                        "states_ticker": {t: [{"where": h["where"], "snippet": h["snippet"]} for h in hits[:3]]
                                          for t, hits in stated.items() if hits},
                        "registered_shares": reports.registered_shares_section(text)[:500]})
            except Exception as exc:  # noqa: BLE001 - named in the report
                errors[f"{key} {cik}"] = f"{type(exc).__name__}: {str(exc)[:140]}"
            row["candidates"].append(entry)
        if count_only:
            to_fetch["company_facts_at_most"] += bool(ciks)
            rows.append(row)
            continue

        stating = reports.companies_stating(row["candidates"])
        by_cik = {c["cik"]: c for c in row["candidates"]}
        if key in READINGS:
            cik, what = READINGS[key]
            row.update({"cik": cik, "how": "read by the lead", "evidence": what})
        elif len(stating) == 1:
            cik = stating[0]["cik"]
            shown = "; ".join(f"filed {r['filed']} ({r['accession']}, {r['where']})" for r in stating[0]["reports"])
            copies = listed.get(cik)
            row.update({"cik": cik, "how": "automatic", "evidence": (
                (f"SEC's dated ticker lists carry {copies['ticker']} as this number on {copies['copies']} copies, "
                 f"{copies['first_copy']} to {copies['last_copy']}. " if copies else f"Found {route}. ")
                + f"The only candidate whose own annual report states {' or '.join(tickers)}: {shown}. "
                + f"Its annual and quarterly reports: {by_cik[cik]['periodic_reports']['count']}, filed "
                  f"{by_cik[cik]['periodic_reports']['first_filed']} to {by_cik[cik]['periodic_reports']['last_filed']}. "
                + f"Today's number {held} first reported on {first_report}.")})
        else:
            row.update({"cik": None, "how": "NOT SETTLED",
                        "evidence": f"{len(stating)} candidate(s) state a ticker in their own annual reports; "
                                    f"{len(row['candidates'])} candidate(s) ({route})."})
        row["sec_name"] = by_cik.get(row["cik"], {}).get("sec_name") if row["cik"] else None
        row["last_day"] = (first_report - timedelta(days=1)).isoformat() if first_report else None
        rows.append(row)

    if count_only:
        total = to_fetch["filing_indexes"] + to_fetch["annual_reports_at_most"] + to_fetch["company_facts_at_most"]
        print(f"names with a name-date without a report: {len(every)} | searched (5 or more): {len(searched)} | "
              f"listed and not searched: {len(not_searched)} ({sum(n['name_dates_without_a_report'] for n in not_searched)} name-dates)")
        for row in rows:
            print(f"   {row['key']:6s} {row['name_dates_without_a_report']:4d} name-dates {row['first']} to {row['last']} | tickers {row['tickers']} | "
                  f"{row['candidates_found']} candidate(s) {row['route']}: "
                  + (", ".join(f"{c} {v['title'][:28]} ({v['copies']} copies)" for c, v in row["from_dated_ticker_lists"].items())
                     or ", ".join(c["cik"] for c in row["candidates"]) or str(row.get("too_many_candidates", ""))[:60])
                  + f" | names searched {row['names'][:3]}")
        print(f"DRY RUN. SEC calls if run now: {to_fetch} = at most {total}, plus one for each older filing list a "
              f"candidate's index names (not known until the index is read). 0.11 s apart.")
        guard.assert_scratch(paths.scratch_db())
        return 0

    facts_folder.mkdir(parents=True, exist_ok=True)
    for row in rows:
        if not row["cik"]:
            continue
        held_elsewhere = cover.facts_file(row["cik"]) is not None
        path = facts_folder / f"CIK{row['cik']}.json.gz"
        row["filings_already_held"] = held_elsewhere
        if not held_elsewhere:
            calls["company_facts"] += 1
            try:
                edgar_raw.companyfacts_path(row["cik"], facts_folder)
            except Exception as exc:  # noqa: BLE001 - named in the report
                errors[f"{row['key']} company facts"] = f"{type(exc).__name__}: {str(exc)[:140]}"
        row["filings_saved"] = cover.facts_file(row["cik"]) is not None

    for name, folder, made in (("submissions", index_folder, calls["filing_indexes"]),
                               ("submissions_older", older_folder, calls["older_filing_lists"]),
                               ("annual_reports", report_folder, calls["annual_reports"])):
        if made:
            pred.record(folder, name, f"SEC EDGAR, {name}, for the lab's new names (research/workstreams/phase-1)",
                        "GET sec.gov, see the script")
    if calls["company_facts"]:
        pred.record(facts_folder, "companyfacts",
                    "SEC EDGAR XBRL company facts (data.sec.gov/api/xbrl/companyfacts), by research/workstreams/phase-1",
                    "GET data.sec.gov/api/xbrl/companyfacts/<file>", "*.json.gz")

    with open(TABLE, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["key", "traded_as", "first_day", "last_day", "cik", "sec_name", "its_last_periodic_report",
                         "how", "name_searched", "evidence"])
        for row in rows:
            if row["cik"]:
                candidate = next(c for c in row["candidates"] if c["cik"] == row["cik"])
                writer.writerow([row["key"], "/".join(row["tickers"]), FIRST_DAY, row["last_day"], row["cik"], row["sec_name"] or "",
                                 candidate.get("periodic_reports", {}).get("last_filed") or "", row["how"],
                                 " | ".join(row["names"]), row["evidence"]])
    out = {"run": engine_pin.stamp(), "names_with_a_name_date_without_a_report": len(every), "searched": len(rows),
           "settled": sum(bool(r["cik"]) for r in rows), "sec_calls": calls, "errors": errors, "rows": rows,
           "listed_and_not_searched": not_searched}
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())

    print(f"searched: {len(rows)} | settled: {out['settled']} | SEC calls: {calls} | errors: {errors}")
    for row in rows:
        print(f"\n{row['key']} ({row['name_dates_without_a_report']} name-dates, {row['first']} to {row['last']}; held {row['held']} "
              f"{row['held_name']}, first report {row['first_report_of_the_held_number']}; tickers {row['tickers']}): "
              f"{row['candidates_found']} candidate(s) {row['route']} -> {row['cik']} {row['sec_name']} [{row['how']}]"
              + (f" filings saved: {row.get('filings_saved')}" if row["cik"] else ""))
        for c in row["candidates"]:
            shows = [f"{r['filed']} " + ("+".join(sorted({h['where'] for hits in r['states_ticker'].values() for h in hits})) or "NOT STATED")
                     for r in c["annual_reports"]]
            print(f"   {c['cik']} {str(c.get('sec_name'))[:34]:34s} former {str(c.get('former_names'))[:60]} | periodic "
                  f"{c.get('periodic_reports')} | ticker stated: {shows}")
    print(f"\nlisted and not searched: {[(n['key'], n['name_dates_without_a_report']) for n in not_searched]}")
    print(f"wrote {OUT} and {TABLE}")
    return 0 if not errors else 2


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
