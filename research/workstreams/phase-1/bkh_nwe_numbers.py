"""The SEC company numbers of BKH and NWE, the two keys the lab holds no number
for. (the owner, 7 Dec 2026: "BKH and NWE: find each one's earlier SEC company
number (count the calls first)"; 8 Dec: "Step 3: yes, while the gate is open:
the sorting, the look-up (calls counted first) and the dry run only.")
Written and committed before it is run.

WHY THEY HAVE NONE. Neither ticker is on SEC's list of today (the copy of 2
December 2026), so the lab's key-to-number table has no row for them, and
every member month of theirs has no filings (CHANGELOG.md, 5 and 7 Dec).

THE METHOD is the one the owner set on 4 Dec 2026 (predecessors.py,
earlier_numbers.py; research/lab/company_numbers.py, annual_reports.py):
  1. CANDIDATES, never guessed: every company number the ticker pointed to on
     any saved copy of SEC's dated ticker lists (monthly from January 2021,
     research/data/raw/sec_ticker_history). No call.
  2. Each candidate is judged on ITS OWN annual reports: of the annual
     reports it filed in the key's member months (370 days before the first
     to 120 days after the last, the windows of the method), the first and
     the last are read (the first 2.5 MB of each) for whether they state the
     ticker as the company's trading symbol.
  3. Exactly one candidate stating it: that is the company (AUTOMATIC). Two
     stating it (an old company and its successor): read by the lead and
     cited (READINGS), with the day the later number filed its first annual
     or quarterly report as the day it takes over; or listed as NOT SETTLED.
     Nothing is guessed.
  4. The filings (XBRL company facts) of each settled number are fetched and
     saved once.

THE CALLS, counted before they are made, in three steps:
  --count-only   NO CALL. What would be fetched now: a filing index for each
                 candidate that has none saved; at most two annual reports a
                 candidate; at most one facts file a candidate. A filing
                 index can name older filing lists, one call each: how many
                 is not known until the index is read. So:
  --lists-only   fetches ONLY the filing indexes and the older lists they
                 name, saved once. Then --count-only is run again: with the
                 lists in hand it counts the annual reports exactly, with
                 the same function that picks them for the read.
  (no flag)      the read, and the facts files of what is settled.
Every call is SEC only, through the engine's own client (0.11 s apart,
declared identity), each saved once and never asked for again. Start-up reads
the one identity line from the main folder's .env. No price, score or return
is read.

WHAT IS WRITTEN: results/bkh_nwe_numbers.json, and bkh_nwe_numbers.csv in
predecessors.csv's columns. THE TABLE IS A PROPOSAL: NOTHING IN THE LAB READS
IT. Putting a company number under a key changes the inputs of WS00-H2016
(RULES.md: "A fix to the inputs of WS00-H2016 is an implementation fix,
recorded under it before the run, with what it touches counted first"), so it
is brought to the owner with the member months it touches, counted here.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/bkh_nwe_numbers.py [--count-only | --lists-only]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import predecessors as pred  # noqa: E402  (starts on the scratch database and reads the one identity line)

import csv  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import annual_reports as reports  # noqa: E402
from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import edgar_raw, guard, identity  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "bkh_nwe_numbers.json"
TABLE = HERE / "bkh_nwe_numbers.csv"
KEYS = ("BKH", "NWE")
INDEXES = ("sp500", "sp400")
FIRST_DAY = "2016-01-04"

# key -> [(company number, first day, last day, what was read)]. Filled in only after the evidence was
# printed and read; each cites the filing it rests on. Empty means settled automatically or listed.
READINGS: dict[str, list[tuple[str, str, str, str]]] = {}


def member_span(key: str) -> dict:
    """The key's member months in each index, and its first and last member days, from the lab's tables."""
    out, days = {}, []
    for index in INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        mine = table[table["key"] == key]
        out[index] = {"member_months": int(len(mine)), "first": mine["month"].min() if len(mine) else None,
                      "last": mine["month"].max() if len(mine) else None,
                      "entered_before_2021_09": int((mine["month"] < "2021-09").sum())}
        days += [str(value)[:10] for value in mine["entry"]]
    return {"by_index": out, "first_day": min(days), "last_day": max(days)}


def candidates_of(key: str, history: list) -> dict:
    """{company number: {"title", "copies", "first_copy", "last_copy"}} from SEC's dated ticker lists."""
    found: dict[str, dict] = {}
    for copy_day, listing in history:
        hit = listing.get(identity._norm(key))
        if hit:
            seen = found.setdefault(hit[0], {"title": hit[1], "copies": 0, "first_copy": copy_day.isoformat()})
            seen["copies"] += 1
            seen["last_copy"], seen["title"] = copy_day.isoformat(), hit[1]
    return found


def annual_to_read(filings: list[dict], first: date, last: date) -> list[dict]:
    """The annual reports a candidate filed in the key's member months (the method's windows), and of them
    the first and the last: the ones that are read. The same function counts and picks."""
    lo, hi = (first - numbers.BEFORE).isoformat(), (last + numbers.AFTER).isoformat()
    annual = sorted((f for f in filings if f["form"] in pred.ANNUAL and lo <= f["filed"] <= hi), key=lambda f: f["filed"])
    return [annual[0], annual[-1]] if len(annual) > 1 else annual


def main(argv: list[str]) -> int:
    count_only, lists_only = "--count-only" in argv, "--lists-only" in argv
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))
    index_folder = paths.raw("edgar_phase1", "submissions")
    older_folder = paths.raw("edgar_phase1", "submissions_older")
    report_folder = paths.raw("edgar_phase1", "annual_reports")
    facts_folder = paths.raw("edgar_phase1", "companyfacts")
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "annual_reports": 0, "company_facts": 0}
    to_fetch = {"filing_indexes": 0, "older_filing_lists": 0, "older_filing_lists_not_known": 0, "annual_reports": 0, "annual_reports_at_most": 0,
                "company_facts_at_most": 0}
    errors: dict[str, str] = {}
    print(f"SEC's dated ticker lists: {len(history)} copies, {history[0][0]} to {history[-1][0]}")

    rows = []
    for key in KEYS:
        span = member_span(key)
        first, last = date.fromisoformat(span["first_day"]), date.fromisoformat(span["last_day"])
        listed = candidates_of(key, history)
        row = {"key": key, **span, "from_dated_ticker_lists": listed, "candidates": []}
        print(f"{key}: member months {span['by_index']} | candidates {[(cik, v['title'], v['copies'], v['first_copy'], v['last_copy']) for cik, v in listed.items()]}")
        for cik in sorted(listed):
            entry = {"cik": cik, "annual_reports": []}
            index_path = index_folder / f"CIK{cik}.submissions.json.gz"
            facts_held = any((paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz").is_file() for folder in ("edgar", "edgar_phase1"))
            if count_only:
                to_fetch["company_facts_at_most"] += not facts_held
                if not index_path.is_file():
                    to_fetch["filing_indexes"] += 1
                    to_fetch["older_filing_lists_not_known"] += 1
                    to_fetch["annual_reports_at_most"] += 2
                else:
                    index = edgar_raw.read_json(index_path)
                    missing = [part["name"] for part in index["filings"].get("files", []) if not (older_folder / part["name"]).is_file()]
                    to_fetch["older_filing_lists"] += len(missing)
                    if missing:
                        to_fetch["annual_reports_at_most"] += 2
                    else:
                        wanted = annual_to_read(pred.all_filings(index, older_folder, calls), first, last)
                        need = [f for f in wanted if not (report_folder / f"CIK{cik}_{f['accession']}.head.htm").is_file()]
                        to_fetch["annual_reports"] += len(need)
                        entry["annual_reports_to_read"] = [f"{f['form']} {f['filed']} {f['accession']}" + ("" if f in need else " (saved)") for f in wanted]
                        print(f"   {cik} {index.get('name')}: would read {entry['annual_reports_to_read']}")
                row["candidates"].append(entry)
                continue
            try:
                calls["filing_indexes"] += not index_path.is_file()
                index = edgar_raw.read_json(edgar_raw.submissions_path(cik, index_folder))
                filings = pred.all_filings(index, older_folder, calls)
                entry.update({"sec_name": index.get("name"), "tickers_today": index.get("tickers"),
                              "former_names": [f"{f.get('name')} (to {str(f.get('to'))[:10]})" for f in index.get("formerNames", [])]})
                periodic = sorted(f["filed"] for f in filings if f["form"] in numbers.ANNUAL_OR_QUARTERLY)
                entry["periodic_reports"] = {"count": len(periodic), "first_filed": periodic[0] if periodic else None,
                                             "last_filed": periodic[-1] if periodic else None,
                                             "filed_in_the_member_days": sum(first.isoformat() <= d <= last.isoformat() for d in periodic)}
                if lists_only:
                    row["candidates"].append(entry)
                    continue
                for filing in annual_to_read(filings, first, last):
                    text = pred.report_head(cik, filing, report_folder, calls)
                    hits = reports.states_ticker(text, key)
                    entry["annual_reports"].append({**filing, "chars_read": len(text),
                                                    "states_ticker": {key: [{"where": h["where"], "snippet": h["snippet"]} for h in hits[:3]]} if hits else {},
                                                    "registered_shares": reports.registered_shares_section(text)[:500]})
            except Exception as exc:  # noqa: BLE001 - named in the report
                errors[f"{key} {cik}"] = f"{type(exc).__name__}: {str(exc)[:140]}"
            row["candidates"].append(entry)
        rows.append(row)

    if count_only:
        known = to_fetch["filing_indexes"] + to_fetch["older_filing_lists"] + to_fetch["annual_reports"]
        print(f"DRY RUN, no call made. SEC calls if run now: {to_fetch}. Known exactly: {known}; at most "
              f"{to_fetch['annual_reports_at_most']} more annual reports and {to_fetch['company_facts_at_most']} facts files"
              + (f"; plus the older filing lists of {to_fetch['older_filing_lists_not_known']} indexes not yet read (run --lists-only, then count again)"
                 if to_fetch["older_filing_lists_not_known"] else "") + ". 0.11 s apart.")
        guard.assert_scratch(paths.scratch_db())
        return 0

    for name, folder, made in (("submissions", index_folder, calls["filing_indexes"]), ("submissions_older", older_folder, calls["older_filing_lists"]),
                               ("annual_reports", report_folder, calls["annual_reports"])):
        if made:
            pred.record(folder, name, f"SEC EDGAR, {name}, for the lab's new names (research/workstreams/phase-1)", "GET sec.gov, see the script")
    if lists_only:
        print(f"LISTS ONLY. SEC calls made: {calls} | errors: {errors}")
        for row in rows:
            for c in row["candidates"]:
                print(f"   {row['key']} {c['cik']} {c.get('sec_name')}: former names {c.get('former_names')}; periodic reports {c.get('periodic_reports')}")
        guard.assert_scratch(paths.scratch_db())
        return 0 if not errors else 2

    # ---- settle ----
    table_rows = []
    for row in rows:
        key, by_cik = row["key"], {c["cik"]: c for c in row["candidates"]}
        stating = reports.companies_stating(row["candidates"])
        if key in READINGS:
            row.update({"how": "read by the lead", "settled": [{"cik": cik, "first_day": a, "last_day": b, "evidence": what} for cik, a, b, what in READINGS[key]]})
        elif len(stating) == 1:
            cik = stating[0]["cik"]
            shown = "; ".join(f"filed {r['filed']} ({r['accession']}, {r['where']})" for r in stating[0]["reports"])
            copies = row["from_dated_ticker_lists"][cik]
            row.update({"how": "automatic", "settled": [{"cik": cik, "first_day": FIRST_DAY, "last_day": row["last_day"], "evidence": (
                f"SEC's dated ticker lists carry {key} as this number on {copies['copies']} copies, {copies['first_copy']} to {copies['last_copy']}. "
                f"The only candidate whose own annual report states {key}: {shown}. Its annual and quarterly reports: "
                f"{by_cik[cik]['periodic_reports']['count']}, filed {by_cik[cik]['periodic_reports']['first_filed']} to "
                f"{by_cik[cik]['periodic_reports']['last_filed']}.")}]})
        else:
            row.update({"how": "NOT SETTLED", "settled": [],
                        "why": f"{len(stating)} candidate(s) state {key} in their own annual reports; {len(row['candidates'])} candidate(s)"})
        row["stating"] = stating
        for item in row["settled"]:
            held = any((paths.raw(folder, "companyfacts") / f"CIK{item['cik']}.json.gz").is_file() for folder in ("edgar", "edgar_phase1"))
            if not held:
                facts_folder.mkdir(parents=True, exist_ok=True)
                calls["company_facts"] += 1
                try:
                    edgar_raw.companyfacts_path(item["cik"], facts_folder)
                except Exception as exc:  # noqa: BLE001 - named in the report
                    errors[f"{key} company facts {item['cik']}"] = f"{type(exc).__name__}: {str(exc)[:140]}"
            item["filings_saved"] = (facts_folder / f"CIK{item['cik']}.json.gz").is_file() or held
            c = by_cik[item["cik"]]
            table_rows.append([key, key, item["first_day"], item["last_day"], item["cik"], c.get("sec_name") or "",
                               c.get("periodic_reports", {}).get("last_filed") or "", row["how"], "", item["evidence"]])
    if calls["company_facts"]:
        pred.record(facts_folder, "companyfacts", "SEC EDGAR XBRL company facts (data.sec.gov/api/xbrl/companyfacts), by research/workstreams/phase-1",
                    "GET data.sec.gov/api/xbrl/companyfacts/<file>", "*.json.gz")

    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "the SEC company numbers of BKH and NWE, found by the method of 4 Dec; a proposal, read by nothing in the lab",
                            "sec_calls_this_run": calls, "errors": errors, "rows": rows}, default=str)
    with open(TABLE, "x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["key", "traded_as", "first_day", "last_day", "cik", "sec_name", "its_last_periodic_report", "how", "name_searched", "evidence"])
        writer.writerows(table_rows)
    guard.assert_scratch(paths.scratch_db())
    print(f"SEC calls made: {calls} | errors: {errors}")
    for row in rows:
        print(f"\n{row['key']}: {row['how']} -> {[(s['cik'], s['first_day'], s['last_day']) for s in row['settled']]} {row.get('why', '')}")
        for c in row["candidates"]:
            print(f"   {c['cik']} {c.get('sec_name')} | former names {c.get('former_names')} | periodic {c.get('periodic_reports')}")
            for r in c["annual_reports"]:
                said = "; ".join(f"[{h['where']}] {h['snippet'][:150]}" for hits in r["states_ticker"].values() for h in hits) or "does NOT state the ticker"
                print(f"      {r['form']} filed {r['filed']} {r['accession']} ({r['chars_read']} chars): {said}")
                print(f"         registered: {r['registered_shares'][:260]}")
    print(f"wrote {OUT.name} and {TABLE.name}")
    return 0 if not errors else 2


if __name__ == "__main__":
    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
