"""What each step of 10% or more with nothing listed IS, read in the company's
own filings: 2021-26. (the owner, 8 Dec 2026: "Before WS00-H2016: read each of the
25 steps of 10% or more with nothing listed in a filing and say what each
is.") It GATHERS passages for the lead to read. It rules nothing and fixes
nothing: what each is, is said by hand with the filing's number and the
sentence. Written and committed before it is run.

THE STEPS: every day of results/event_returns_sort.json that reads "THE
SERIES STEPS, NOTHING LISTED (by 10% or more)": the fully adjusted series
steps by 10% or more on a day where the lab's lists of splits, spin-offs and
dividends hold nothing under the key. 25 rows have that kind alone and one
more has it mixed with another; together they are 22 days of 21 keys. If the
days found are not 22, STOP.

WHAT IS READ for a step on day E, from the company the key was on E (and the
company it was the day before, where that is another), by the rule and the
windows of split_list_filings.py (its own functions): every 8-K, 8-K/A,
8-K12B and 8-K12G3 filed from 30 days before E to 10 days after it. For each
document: how often each plain word occurs (split, reverse, spin, distribut,
for every, dividend, separation, merger), as a check on the pattern, and the
sentences the pattern finds.

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.
    --lists        fetch only the filing lists that are not saved, then stop
    (nothing)      the read

SEC: 0.11 s apart (the engine's own throttle), one script at a time. Filings
only. No price, no return, no score.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/big_steps_filings.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import split_list_filings as lists  # noqa: E402  (starts on the scratch database and reads the one identity line; chosen, passages, saved_path)
import share_counts_cover as cover  # noqa: E402  (today's company numbers)

import json  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, paths, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

succession, joins = lists.succession, lists.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "big_steps_filings.json"
SORTED = HERE / "results" / "event_returns_sort.json"
READS = "THE SERIES STEPS, NOTHING LISTED (by 10% or more)"
EXPECTED_DAYS = 22


def the_steps() -> list[dict]:
    """Every (key, day) of the sorted result that reads a step of 10% or more with nothing listed."""
    found: dict[tuple, dict] = {}
    for row in json.loads(SORTED.read_text(encoding="utf-8"))["each_row"]:
        for reading in row["days"]:
            if reading["reads"] == READS:
                item = found.setdefault((row["key"], reading["day"]), {"key": row["key"], "day": reading["day"],
                                                                       "the_series_step": reading["the_series_step"], "rows": 0, "indexes": set()})
                item["rows"] += 1
                item["indexes"].add(row["index"])
    return [{**item, "indexes": sorted(item["indexes"])} for _, item in sorted(found.items(), key=lambda pair: (pair[0][1], pair[0][0]))]


def main(argv: list[str]) -> int:
    count_only, lists_only = "--count-only" in argv, "--lists" in argv
    steps = the_steps()
    print(f"steps of 10% or more with nothing listed: {len(steps)} days, {len({item['key'] for item in steps})} keys, "
          f"{sum(item['rows'] for item in steps)} rows")
    if len(steps) != EXPECTED_DAYS:
        print(f"STOP: {EXPECTED_DAYS} days were counted before this was written. Nothing is read.")
        return 2
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    plan = []
    for step in steps:
        day = date.fromisoformat(step["day"])
        before = day - timedelta(days=1)
        ciks = [cik for cik in dict.fromkeys((numbers.number_for(step["key"], day, day, today, earlier),
                                              numbers.number_for(step["key"], before, before, today, earlier))) if cik]
        for cik in ciks or [None]:
            item = {**step, "company": cik}
            if cik is None:
                plan.append({**item, "why_not_read": "the key has no SEC company number on the day"})
                continue
            if count_only:
                # EVERY list not saved is counted: the fetch (joins.all_filings) takes every older list a company's index names,
                # whether or not the step needs it. (8 Dec 2026: this counted only the lists a step's window needed, 4, and the
                # fetch then made 26 calls. RULES.md, 7 Dec: count with the same function that fetches.)
                index, filings, lists_not_saved = succession.on_disk(cik)
                item["lists_to_fetch"] = lists_not_saved
            else:
                index = joins.index_of(cik, calls)
                filings = joins.all_filings(index, calls)
                item["lists_to_fetch"] = 0
            current, _ = lists.chosen(filings, day)
            plan.append({**item, "company_name": index.get("name") if index else None, "current": current})

    to_read = [item for item in plan if "why_not_read" not in item]
    summary = {"steps": len(steps), "step_companies_to_read": len(to_read),
               "not_read": [(item["key"], item["day"], item["why_not_read"]) for item in plan if "why_not_read" in item],
               "filing_lists_not_saved": sum(item["lists_to_fetch"] for item in to_read),
               "steps_with_no_current_report_in_the_window": [(item["key"], item["day"]) for item in to_read if not item["current"]],
               "current_reports": sum(len(item["current"]) for item in to_read),
               "current_reports_not_saved": sum(not lists.saved_path(item["company"], f).is_file() for item in to_read for f in item["current"])}
    if count_only or lists_only:
        print(("DRY RUN, no call made. " if count_only else f"FILING LISTS FETCHED: {calls}. ") + json.dumps(summary))
        if count_only:
            print(f"calls a run would make: filing lists {summary['filing_lists_not_saved']} first (then count again); "
                  f"current reports {summary['current_reports_not_saved']}. 0.11 s apart.")
            print(f"current reports a step: {sorted(Counter(len(item['current']) for item in to_read).items())}")
        if lists_only:
            succession.record_what_was_saved(calls)
        guard.assert_scratch(paths.scratch_db())
        return 0

    rows = []
    for item in to_read:
        documents = []
        for filing in item["current"]:
            text = joins.filing_text(item["company"], filing, calls)
            documents.append({"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"], "document": filing["document"],
                              "items": filing["items"], **lists.passages(text)})
        rows.append({**{k: item[k] for k in ("key", "day", "the_series_step", "rows", "indexes", "company", "company_name")}, "documents": documents})
    succession.record_what_was_saved(calls)
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "passages gathered for the lead to read; nothing is decided and nothing is fixed here",
                            "sec_calls": calls, "summary": summary, "rows": rows})
    guard.assert_scratch(paths.scratch_db())
    print(f"steps read: {len(rows)} | SEC calls: {calls} | wrote {OUT.name}")
    for row in rows:
        words = Counter()
        for document in row["documents"]:
            words.update(document["plain_words"])
        print(f"   {row['key']:6s} {row['day']} step {row['the_series_step']:.4f} {str(row['company_name'])[:30]:30s} documents {len(row['documents'])} | {dict(words)}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
