"""The distribution rate of three spin-offs left "as is", looked for in the
PARENT'S NEXT QUARTERLY OR ANNUAL REPORT. (the owner, 8 Dec 2026: "Yes to reading
filings for the 13 with no cited symbol, calls counted first.") It GATHERS
passages for the lead to read and rules nothing. Written and committed before
it is run.

WHY. The symbol read of 8 Dec (results/spin_off_symbols.json) cited a symbol
for these three events, but no filing read so far states their rate:
  XRX   3 January 2017    Conduent: how many Conduent shares a Xerox share
  HSIC  8 February 2019   Covetrus: how many Covetrus shares a Henry Schein share
  TT    2 March 2020      how many shares of the Industrial business a Trane
                          share (the filings read give 0.8824 Ingersoll Rand
                          shares for each share of that business, not this)
Without a cited rate there is no factor to compare, and a rate is never typed
from memory.

WHAT IS READ: for each, the first 10-Q or 10-K the PARENT filed on or after
the day (split_list_filings.chosen, the same function that counted it on 7
Dec and left it unread): at most 3 documents. For each: how often "for each"
and "for every" occur, as a check on the pattern, and the passages that give
shares of one company for each or every share of another, or a ratio.

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.

SEC: 0.11 s apart, one script at a time. Filings only. No price, no return.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/spin_off_rates_next_reports.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import split_list_filings as lists  # noqa: E402  (starts on the scratch database and reads the one identity line; chosen, saved_path)

import re  # noqa: E402
from datetime import date  # noqa: E402

from research.lab import engine_pin, paths, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

succession, joins = lists.succession, lists.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "spin_off_rates_next_reports.json"
# (key, day, the parent's company number on the day, as results/split_list_filings.json holds it)
EVENTS = (("XRX", "2017-01-03", "0000108772"), ("HSIC", "2019-02-08", "0001000228"), ("TT", "2020-03-02", "0001466258"))
SAYS = re.compile(r"[^.]{0,300}(?:\bfor (?:each|every)\b|distribution ratio|exchange ratio|pro rata (?:basis|distribution|dividend))[^.]{0,260}", re.IGNORECASE)
WORDS = ("Conduent", "Covetrus", "Industrial", "Gardner Denver")
MOST = 16


def passages(text: str) -> dict:
    flat = " ".join(text.split())
    low = flat.lower()
    found = []
    for match in SAYS.finditer(flat):
        passage = match.group(0).strip()
        if any(word in passage for word in WORDS) and passage[:80] not in [p[:80] for p in found]:
            found.append(passage[:620])
    return {"chars": len(flat), "the_words_for_each_or_for_every_occur": low.count("for each") + low.count("for every"),
            "passages_found": len(found), "passages": found[:MOST]}


def main(argv: list[str]) -> int:
    count_only = "--count-only" in argv
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    plan = []
    for key, day, cik in EVENTS:
        if count_only:
            index, filings, lists_not_saved = succession.on_disk(cik)
        else:
            index, lists_not_saved = joins.index_of(cik, calls), 0
            filings = joins.all_filings(index, calls)
        _, later = lists.chosen(filings, date.fromisoformat(day))
        plan.append({"key": key, "day": day, "company": cik, "company_name": index.get("name") if index else None,
                     "lists_to_fetch": lists_not_saved, "next_report": later})
    to_fetch = sum(item["next_report"] is not None and not lists.saved_path(item["company"], item["next_report"]).is_file() for item in plan)
    for item in plan:
        report = item["next_report"]
        print(f"   {item['key']:5s} {item['day']} {item['company']} {item['company_name']}: "
              + (f"{report['form']} filed {report['filed']} {report['accession']}" if report else "NO next report in the saved lists")
              + f" | lists to fetch {item['lists_to_fetch']}")
    if count_only:
        print(f"DRY RUN, no call made. SEC calls a run would make: filing lists {sum(item['lists_to_fetch'] for item in plan)}; documents {to_fetch}. "
              "0.11 s apart.")
        guard.assert_scratch(paths.scratch_db())
        return 0
    rows = []
    for item in plan:
        report = item["next_report"]
        if report is None:
            rows.append({**{k: item[k] for k in ("key", "day", "company", "company_name")}, "document": None})
            continue
        text = joins.filing_text(item["company"], report, calls)
        rows.append({**{k: item[k] for k in ("key", "day", "company", "company_name")},
                     "document": {"form": report["form"], "filed": report["filed"], "accession": report["accession"], "name": report["document"],
                                  **passages(text)}})
    succession.record_what_was_saved(calls)
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "passages gathered for the lead to read; nothing is decided here", "sec_calls": calls, "rows": rows})
    guard.assert_scratch(paths.scratch_db())
    print(f"SEC calls: {calls} | wrote {OUT.name}")
    for row in rows:
        document = row["document"]
        if document is None:
            continue
        print(f"{row['key']} {row['day']}: {document['form']} {document['filed']} {document['accession']} | 'for each' or 'for every' occurs "
              f"{document['the_words_for_each_or_for_every_occur']} times | passages {document['passages_found']}")
        for passage in document["passages"][:8]:
            print("     ...", passage.encode("ascii", "replace").decode()[:560])
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
