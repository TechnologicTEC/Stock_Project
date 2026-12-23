"""The SEC files of the two companies that get keys of their own: CoreSite
Realty Corp (0001490892, the S&P 400's COR to December 2021) and Physicians
Realty Trust (0001574540, the S&P 400's DOC to March 2024). (the owner, 11 Dec
2026: "Two new keys for CoreSite Realty and Physicians Realty Trust: their
bars asked of Alpaca 'as of' a date when the ticker was theirs ..., and
their SEC company numbers and facts. ... Dry run with the call count first,
for my go.") Written and committed before it is run.

THE NUMBERS are not looked up here. They are the numbers SEC's dated ticker
lists carry under the two tickers over the S&P 400's member months (COR on
11 of 11 copies of 2021; DOC on 36 of 36 copies to 1 March 2024), cited on
10 Dec 2026 (results/one_key_two_indexes.json). This script fetches the
files and WRITES DOWN THE NAME EACH FILE GIVES, for a person to hold against
the log's name. A name that is not the company's is a STOP for the lead,
not something this script rules.

WHAT IS FETCHED, each only if it is not saved, by the lab's own functions
(joins_filings.index_of and all_filings, edgar_raw.companyfacts_path):
  - each company's filing list (1 call a company);
  - every older filing list its list names (the count is not known until
    the first lists are in: `--lists` fetches the lists and stops, and the
    count is then made again);
  - each company's XBRL company facts file (1 call a company).
SEC only, through the engine's own client (0.11 s apart, declared
identity). No price, no return, no score. Nothing is put into a table here.

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.
    --lists        fetch only the filing lists that are not saved, then stop
    (nothing)      everything not saved

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/cor_doc_sec_files.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import successor_filings as succession  # noqa: E402  (starts on the scratch database and reads the one identity line; on_disk, joins)

from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import edgar_raw, guard  # noqa: E402

joins = succession.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "cor_doc_sec_files.json"
COMPANIES = {"0001490892": {"key": "COR@2021-12-28", "the_logs_name": "CoreSite Realty", "ticker_then": "COR"},
             "0001574540": {"key": "DOC@2024-03-01", "the_logs_name": "Physicians Realty Trust", "ticker_then": "DOC"}}


def facts_path(cik: str) -> Path | None:
    for folder in ("edgar", "edgar_phase1"):
        path = paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz"
        if path.is_file():
            return path
    return None


def to_fetch() -> dict:
    """What is not saved, counted from the folders with no call: for each company its filing list (0 or 1),
    the older lists its saved list names (None while the list itself is not saved), and its facts file."""
    out = {}
    for cik in COMPANIES:
        index, _, not_saved = succession.on_disk(cik)
        out[cik] = {"filing_list": 0 if index else 1, "older_lists": not_saved if index else None, "facts": 0 if facts_path(cik) else 1}
    return out


def main(argv: list[str]) -> int:
    count_only, lists_only = "--count-only" in argv, "--lists" in argv
    plan = to_fetch()
    known = sum(item["filing_list"] + (item["older_lists"] or 0) + item["facts"] for item in plan.values())
    waiting = [cik for cik, item in plan.items() if item["older_lists"] is None]
    for cik, item in plan.items():
        print(f"   {cik} {COMPANIES[cik]['key']}: to fetch: filing list {item['filing_list']}, older lists "
              f"{'not known until the list is in' if item['older_lists'] is None else item['older_lists']}, facts {item['facts']}")
    if count_only:
        print(f"DRY RUN, no call made. SEC calls a run would make: {known}"
              + (f", and the older filing lists of {len(waiting)} companies, counted once their lists are in (--lists, then count again)" if waiting else "")
              + ". 0.11 s apart.")
        guard.assert_scratch(paths.scratch_db())
        return 0

    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0, "facts": 0}
    errors, each = {}, {}
    for cik, said in COMPANIES.items():
        try:
            index = joins.index_of(cik, calls)
            if lists_only:
                each[cik] = {**said, "name_in_the_filing_list": index.get("name"), "older_lists_named": len(index["filings"].get("files", []))}
                continue
            filings = joins.all_filings(index, calls)
            if facts_path(cik) is None:
                folder = paths.raw("edgar_phase1", "companyfacts")
                folder.mkdir(parents=True, exist_ok=True)
                calls["facts"] += 1
                edgar_raw.companyfacts_path(cik, folder)
            facts = edgar_raw.read_json(facts_path(cik))
            filed = sorted(item["filed"] for item in filings if item["filed"])
            periodic = sorted(item["filed"] for item in filings if item["form"] in ("10-K", "10-Q"))
            each[cik] = {**said, "name_in_the_filing_list": index.get("name"), "tickers_in_the_filing_list": index.get("tickers"),
                         "former_names": [item.get("name") for item in index.get("formerNames", [])], "sic": index.get("sic"),
                         "name_in_the_facts_file": facts.get("entityName"), "filings": len(filings),
                         "first_filed": filed[0] if filed else None, "last_filed": filed[-1] if filed else None,
                         "annual_and_quarterly_reports": len(periodic), "first_of_them": periodic[0] if periodic else None,
                         "last_of_them": periodic[-1] if periodic else None,
                         "fact_tags": sum(len(taxonomy) for taxonomy in facts.get("facts", {}).values())}
        except Exception as exc:  # noqa: BLE001 - named in the result; asked again on the next run
            errors[cik] = f"{type(exc).__name__}: {str(exc)[:160]}"
    succession.record_what_was_saved(calls)
    if calls["facts"]:
        import predecessors as pred

        pred.record(paths.raw("edgar_phase1", "companyfacts"), "companyfacts",
                    "SEC EDGAR XBRL company facts (data.sec.gov/api/xbrl/companyfacts), by research/workstreams/phase-1",
                    "GET data.sec.gov/api/xbrl/companyfacts/<file>", "*.json.gz")
    if lists_only:
        print(f"FILING LISTS FETCHED: {calls} | errors: {errors}")
        for cik, item in each.items():
            print(f"   {cik} {item['key']}: {item['name_in_the_filing_list']!r}, older lists named: {item['older_lists_named']}")
        guard.assert_scratch(paths.scratch_db())
        return 0 if not errors else 2
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "the filing lists and company facts of CoreSite Realty and Physicians Realty Trust, saved; the name each "
                                            "file gives, for a person to hold against the log's name; nothing is put into a table here",
                            "sec_calls_this_run": calls, "errors": errors, "each": each}, default=str)
    guard.assert_scratch(paths.scratch_db())
    for cik, item in each.items():
        print(f"   {cik} {item['key']}: {item['name_in_the_filing_list']!r} / {item['name_in_the_facts_file']!r}, {item['filings']} filings "
              f"{item['first_filed']} to {item['last_filed']}, {item['annual_and_quarterly_reports']} annual and quarterly reports, {item['fact_tags']} tags")
    print(f"SEC calls made: {calls} | errors: {errors} | wrote {OUT.name}")
    return 0 if not errors else 2


if __name__ == "__main__":
    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
