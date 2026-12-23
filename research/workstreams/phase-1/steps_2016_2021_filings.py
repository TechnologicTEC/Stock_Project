"""What each step of 10% or more with nothing listed IS, read in the company's
own filings: January 2016 to August 2021. (the owner, 8 Dec 2026: "Yes: read the
seven steps and AIV in filings before the test, calls counted with the
function that fetches.") It GATHERS passages for the lead to read. It rules
nothing and fixes nothing: what each is, is said by hand with the filing's
number and the sentence. Written and committed before it is run.

THE STEPS: the seven days of results/step_scan_2016_2021.json on which the
fully adjusted series steps by 10% or more with nothing in the lab's lists,
and the one day on which the series and the lists both step, by sizes 10% or
more apart (AIV, 3 November 2020). If the days found are not 7 and 1, STOP.

WHAT IS READ for a step on day E, from the company the key was on E (and the
company it was the day before, where that is another), by the windows and the
choosing function of split_list_filings.py:
  - every 8-K, 8-K/A, 8-K12B and 8-K12G3 filed from 30 days before E to 10
    days after it;
  - the first 10-Q or 10-K the company filed on or after E (a dividend or a
    distribution is often declared more than 30 days before its day, and the
    next report says what was paid).
For each document: how often each plain word occurs (dividend, special,
spin, distribut, separation, liquidat, per share), as a check on the
pattern, and the sentences the pattern finds.

THE COUNT IS MADE WITH THE FUNCTIONS THAT FETCH (RULES.md, 7 Dec; the fault
of 8 Dec, 4 counted where 26 were fetched). A filing list: every list a
company's saved index names that is not saved is counted, whether or not the
step's window needs it, because the fetch (joins_filings.all_filings) takes
every one; a company with no saved index is counted as 1 "and the older lists
it names". A document: counted when the path the fetch saves it under
(split_list_filings.saved_path) does not exist.

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.
    --lists        fetch only the filing lists that are not saved, then stop
    (nothing)      the read

SEC: 0.11 s apart (the engine's own throttle), one script at a time. Filings
only. No price, no return, no score.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/steps_2016_2021_filings.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import split_list_filings as lists  # noqa: E402  (starts on the scratch database and reads the one identity line; chosen, saved_path)
import share_counts_cover as cover  # noqa: E402  (today's company numbers)

import json  # noqa: E402
import re  # noqa: E402
from datetime import date, timedelta  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, paths, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

succession, joins = lists.succession, lists.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "steps_2016_2021_filings.json"
SCAN = HERE / "results" / "step_scan_2016_2021.json"
EXPECTED = (7, 1)
PLAIN_WORDS = ("dividend", "special", "spin", "distribut", "separation", "liquidat", "per share")
SAYS = re.compile(r"special (?:cash )?dividend|special distribution|spin-?off|spun off|pro rata|for every|for each|separation|distribut\w+ (?:of|to)|"
                  r"liquidat|per share|reverse (?:stock )?split|stock split", re.IGNORECASE)
MOST = 40


def passages(text: str) -> dict:
    flat = " ".join(text.split())
    low = flat.lower()
    found = []
    for part in re.split(r"(?<=[.;])\s+(?=[A-Z(])", flat):
        if SAYS.search(part) and 40 <= len(part) and part[:160] not in [f[:160] for f in found]:
            found.append(part[:700])
    return {"chars": len(flat), "plain_words": {word: low.count(word) for word in PLAIN_WORDS}, "sentences_found": len(found),
            "sentences": found[:MOST]}


def the_steps() -> list[dict]:
    scan = json.loads(SCAN.read_text(encoding="utf-8"))
    nothing = [{"key": row["key"], "day": row["day"], "the_series_step": row["the_series_step"], "kind": "the series steps, nothing listed"}
               for row in scan["steps_of_10pct_or_more_with_nothing_listed"]["each"]]
    both = [{"key": row["key"], "day": row["day"], "the_series_step": row["the_series_step"], "the_listed_step": row["the_listed_step"],
             "kind": "both step, by sizes 10% or more apart"} for row in scan["both_step_and_the_sizes_differ_by_10pct_or_more"]["each"]]
    return (nothing, both)


def main(argv: list[str]) -> int:
    count_only, lists_only = "--count-only" in argv, "--lists" in argv
    nothing, both = the_steps()
    print(f"steps of 10% or more with nothing listed: {len(nothing)} | both step, sizes 10% or more apart: {len(both)}")
    if (len(nothing), len(both)) != EXPECTED:
        print(f"STOP: {EXPECTED[0]} and {EXPECTED[1]} were counted before this was written. Nothing is read.")
        return 2
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    plan, lists_of = [], {}
    for step in nothing + both:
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
                index, filings, lists_not_saved = succession.on_disk(cik)      # every list not saved: the fetch takes every one
                lists_of[cik] = {"lists_not_saved": lists_not_saved, "index_saved": bool(index)}
            else:
                index = joins.index_of(cik, calls)
                filings = joins.all_filings(index, calls)
            current, later = lists.chosen(filings, day)
            plan.append({**item, "company_name": index.get("name") if index else None, "current": current, "next_report": later})

    to_read = [item for item in plan if "why_not_read" not in item]

    def wanted(item: dict) -> list[dict]:
        return list(item["current"]) + ([item["next_report"]] if item["next_report"] else [])

    documents = {(item["company"], filing["accession"]): (item["company"], filing) for item in to_read for filing in wanted(item)}
    summary = {"steps": len(nothing) + len(both), "step_companies_to_read": len(to_read),
               "not_read": [(item["key"], item["day"], item["why_not_read"]) for item in plan if "why_not_read" in item],
               "companies": len({item["company"] for item in to_read}),
               "filing_lists_not_saved": sum(found["lists_not_saved"] for found in lists_of.values()) if count_only else 0,
               "companies_with_no_saved_index": sorted(cik for cik, found in lists_of.items() if not found["index_saved"]) if count_only else [],
               "current_reports": sum(len(item["current"]) for item in to_read),
               "next_reports": sum(item["next_report"] is not None for item in to_read),
               "documents": len(documents),
               "documents_not_saved": sum(not lists.saved_path(cik, filing).is_file() for cik, filing in documents.values())}
    for item in to_read:
        report = item["next_report"]
        print(f"   {item['key']:5s} {item['day']} {item['company']} {str(item['company_name'])[:34]:34s} current reports {len(item['current'])} | next report "
              + (f"{report['form']} {report['filed']}" if report else "none in the lists") + (f" | lists not saved {lists_of[item['company']]['lists_not_saved']}" if count_only else ""))
    if count_only or lists_only:
        print(("DRY RUN, no call made. " if count_only else f"FILING LISTS FETCHED: {calls}. ") + json.dumps(summary))
        if count_only:
            named = (f" and the older lists named by the indexes of {summary['companies_with_no_saved_index']}" if summary["companies_with_no_saved_index"] else "")
            print(f"calls a run would make: filing lists {summary['filing_lists_not_saved']}{named} (fetched first with --lists, then the count is made "
                  f"again); documents {summary['documents_not_saved']} of {summary['documents']} as the saved lists stand. 0.11 s apart.")
        if lists_only:
            succession.record_what_was_saved(calls)
        guard.assert_scratch(paths.scratch_db())
        return 0

    rows = []
    for item in to_read:
        read = []
        for filing in wanted(item):
            text = joins.filing_text(item["company"], filing, calls)
            read.append({"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"], "document": filing["document"],
                         "items": filing["items"], **passages(text)})
        rows.append({**{k: item.get(k) for k in ("key", "day", "kind", "the_series_step", "the_listed_step", "company", "company_name")}, "documents": read})
    succession.record_what_was_saved(calls)
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "passages gathered for the lead to read; nothing is decided and nothing is fixed here",
                            "sec_calls": calls, "summary": summary, "rows": rows})
    guard.assert_scratch(paths.scratch_db())
    print(f"steps read: {len(rows)} | SEC calls: {calls} | wrote {OUT.name}")
    for row in rows:
        words = {word: sum(document["plain_words"][word] for document in row["documents"]) for word in PLAIN_WORDS}
        print(f"   {row['key']:5s} {row['day']} step {row['the_series_step']:.4f} {str(row['company_name'])[:30]:30s} documents {len(row['documents'])} | {words}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
