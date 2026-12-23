"""Two days of 2016-2021 read in the companies' own filings: MAC on 21 April
2020 and GE on 25 February 2019. (the owner, 11 Dec 2026: "Yes, read both (saved
documents first, then SEC calls counted). GE's day may be the Wabtec
transaction: if so, it falls under the rule for a company that already
trades being handed out.") It GATHERS passages for the lead to read. It
rules nothing and fixes nothing: what each day is, is said by hand with the
filing's number and the sentence. Written and committed before it is run.

THE TWO DAYS, as the sort of 10 Dec found them
(results/data_check_2016_2021_sort.json):
  MAC  2020-04-21  the fully adjusted series steps by 39.96%; Alpaca's list
                   holds a dividend of 1.90 a share that day, which by the
                   lab's rule is a step of 43.58%. One S&P 400 member hold.
  GE   2019-02-25  the series steps by 4.04% with nothing in any list of the
                   lab's. One S&P 500 member hold.

WHAT IS READ for each, from the company the key was on the day, by the rule
and the windows of split_list_filings.py and big_steps_filings.py (their own
functions): every 8-K, 8-K/A, 8-K12B and 8-K12G3 filed from 30 days before
the day to 10 days after it. For each document: how often each plain word
occurs, as a check on the pattern, and the sentences the pattern finds.

SAVED DOCUMENTS FIRST: a document already in the lab's folder is read from
it and costs no call. The count is made by the functions that fetch.

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.
    --lists        fetch only the filing lists that are not saved, then stop
    (nothing)      the read

SEC: 0.11 s apart (the engine's own throttle), one script at a time. Filings
only. No price, no return, no score.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/two_days_filings.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import split_list_filings as lists  # noqa: E402  (starts on the scratch database and reads the one identity line; chosen, passages, saved_path)
import share_counts_cover as cover  # noqa: E402  (today's company numbers)

import json  # noqa: E402
from datetime import date  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

succession, joins = lists.succession, lists.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "two_days_filings.json"
STEPS = [{"key": "MAC", "day": "2020-04-21", "the_series_step": 1.39957, "the_listed_step": 1.43578, "listed": "a dividend of 1.90 a share"},
         {"key": "GE", "day": "2019-02-25", "the_series_step": 1.040367, "the_listed_step": 1.0, "listed": "nothing"}]


def main(argv: list[str]) -> int:
    count_only, lists_only = "--count-only" in argv, "--lists" in argv
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    plan = []
    for step in STEPS:
        day = date.fromisoformat(step["day"])
        cik = numbers.number_for(step["key"], day, day, today, earlier)
        if cik is None:
            print(f"STOP: {step['key']} has no SEC company number on {day}. Nothing is read.")
            return 2
        if count_only:
            index, filings, lists_not_saved = succession.on_disk(cik)       # every list not saved is counted, as the fetch takes every one
        else:
            index = joins.index_of(cik, calls)
            filings = joins.all_filings(index, calls)
            lists_not_saved = 0
        current, _ = lists.chosen(filings, day)
        plan.append({**step, "company": cik, "company_name": index.get("name") if index else None, "lists_to_fetch": lists_not_saved,
                     "current": current, "not_saved": sum(not lists.saved_path(cik, filing).is_file() for filing in current)})
    for item in plan:
        print(f"   {item['key']:4s} {item['day']} {item['company']} {item['company_name']}: filing lists not saved {item['lists_to_fetch']}; "
              f"current reports in the window {len(item['current'])}, not saved {item['not_saved']}")
    if count_only or lists_only:
        if count_only:
            print(f"DRY RUN, no call made. Calls a run would make: filing lists {sum(item['lists_to_fetch'] for item in plan)} first (then count "
                  f"again); current reports {sum(item['not_saved'] for item in plan)}. 0.11 s apart.")
        else:
            print(f"FILING LISTS FETCHED: {calls}. Count again before the read.")
            succession.record_what_was_saved(calls)
        guard.assert_scratch(paths.scratch_db())
        return 0

    rows = []
    for item in plan:
        documents = []
        for filing in item["current"]:
            text = joins.filing_text(item["company"], filing, calls)
            documents.append({"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"], "document": filing["document"],
                              "items": filing["items"], **lists.passages(text)})
        rows.append({**{name: item[name] for name in ("key", "day", "the_series_step", "the_listed_step", "listed", "company", "company_name")},
                     "documents": documents})
    succession.record_what_was_saved(calls)
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "passages gathered for the lead to read; nothing is decided and nothing is fixed here",
                            "sec_calls": calls, "rows": rows})
    guard.assert_scratch(paths.scratch_db())
    for row in rows:
        print(f"   {row['key']:4s} {row['day']}: documents {len(row['documents'])} | "
              f"{json.dumps({doc['accession']: doc['plain_words'] for doc in row['documents']})[:400]}")
    print(f"SEC calls: {calls} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
