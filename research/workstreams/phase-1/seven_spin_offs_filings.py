"""The 7 spin-offs of 2021-26 with no cited terms, READ FURTHER: the reports
of the company that was handed out (or whose shares the holders ended with),
filed around each day. (the owner, 11 Dec 2026: "The 7 spin-offs: read further, at
most 30 SEC calls, counted first. For FLEX and BDX, two cited rates may be
multiplied where the filing describes them as two steps of one distribution;
record the arithmetic.") It GATHERS passages for the lead to read. It rules
nothing and fixes nothing. Written and committed before it is run.

WHY THESE DOCUMENTS. The parents' own current reports were read on 11 Dec
(results/big_steps_terms.json): BFH and EXC lack a sentence with the symbol;
DHR lacks the rate and the symbol; POST, T, FLEX and BDX lack the symbol and
hand out a company that already trades or takes a listed company's place.
The other company's own report of the event is where its exchange and symbol
are stated (on the report's cover, in the table of securities registered,
and in its text).

THE COMPANIES, each from a source and none from memory. For six, the lab's
own company number for the key the lab holds the company under, whose SEC
name must agree with the name the parent's filing gives (printed, for the
lead to hold against it): CEG (EXC), BRBR (POST), WBD (T), VLTO (DHR), NXT
(FLEX), WAT (BDX). For Loyalty Ventures (BFH), which the lab holds under no
key: 0001870997, the number SEC's dated ticker lists carry under the name
"Loyalty Ventures Inc." on 20 copies, October 2021 to June 2023 (read from
the saved lists with no call).

WHAT IS READ, chosen by a rule written before any document is read: each
company's current reports (8-K, 8-K/A, 8-K12B, 8-K12G3) filed from 10 days
before the day to 10 days after it whose items include 2.01, 3.01, 3.03 or
5.01 (the completion of a transaction, a listing, the rights of holders, a
change of control): the reports of the event itself. Counted from the saved
filing lists by the function that fetches; a company whose list is not
saved has it fetched first (--lists), with every older list its list names,
and the count is then made again.

THE LIMIT: 30 SEC CALLS IN ALL (his word), lists and documents together. If
the count is over 30, NOTHING IS READ and the script says so.

WHAT IS GATHERED from each document:
  - how often each plain word occurs, and the sentences the pattern of
    split_list_filings.py finds (its own function);
  - the cover's table of securities (the text from "Title of each class" to
    "Indicate by check mark", at most 700 characters): the company's own
    statement of its class, trading symbol and exchange;
  - every sentence that holds the word "symbol", at most 12;
  - every sentence that holds "for each" or "for every" and the word
    "share", at most 20: where a rate would be.

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.
    --lists        fetch only the filing lists that are not saved, then stop
    (nothing)      the read

SEC: 0.11 s apart (the engine's own throttle), one script at a time. Filings
only. No price, no return, no score.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/seven_spin_offs_filings.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import split_list_filings as lists  # noqa: E402  (starts on the scratch database and reads the one identity line)
import share_counts_cover as cover  # noqa: E402  (today's company numbers)

import re  # noqa: E402
from datetime import date, timedelta  # noqa: E402

from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

succession, joins = lists.succession, lists.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "seven_spin_offs_filings.json"
LIMIT = 30
DAYS = 10
ITEMS = ("2.01", "3.01", "3.03", "5.01")
EVENTS = [{"parent": "BFH", "day": "2021-11-08", "lab_key": None, "company": "0001870997", "named_by_the_parent": "Loyalty Ventures Inc."},
          {"parent": "EXC", "day": "2022-02-02", "lab_key": "CEG", "named_by_the_parent": "Constellation Energy Corporation"},
          {"parent": "POST", "day": "2022-03-11", "lab_key": "BRBR", "named_by_the_parent": "BellRing Brands, Inc. (New BellRing)"},
          {"parent": "T", "day": "2022-04-11", "lab_key": "WBD", "named_by_the_parent": "Warner Bros. Discovery, Inc. (Discovery, Inc. renamed)"},
          {"parent": "DHR", "day": "2023-10-02", "lab_key": "VLTO", "named_by_the_parent": "Veralto Corporation"},
          {"parent": "FLEX", "day": "2024-01-03", "lab_key": "NXT", "named_by_the_parent": "Nextracker Inc."},
          {"parent": "BDX", "day": "2026-02-10", "lab_key": "WAT", "named_by_the_parent": "Waters Corporation"}]
_SENTENCE = re.compile(r"(?<=[.!?])\s+")
_COVER = re.compile(r"Title of each class.{0,700}?(?=Indicate by check mark|$)", re.IGNORECASE | re.DOTALL)


def sentences_with(text: str, wanted, most: int) -> list[str]:
    out, seen = [], set()
    for sentence in _SENTENCE.split(re.sub(r"\s+", " ", text)):
        low = sentence.lower()
        if wanted(low) and sentence not in seen:
            seen.add(sentence)
            out.append(sentence.strip()[:700])
    return out[:most]


def chosen(filings: list[dict], day: date) -> list[dict]:
    lo, hi = (day - timedelta(days=DAYS)).isoformat(), (day + timedelta(days=DAYS)).isoformat()
    return sorted((f for f in filings if f["form"] in lists.CURRENT and lo <= f["filed"] <= hi and f["document"]
                   and any(item in (f.get("items") or "").split(",") for item in ITEMS)), key=lambda f: (f["filed"], f["accession"]))


def main(argv: list[str]) -> int:
    count_only, lists_only = "--count-only" in argv, "--lists" in argv
    today, _ = cover.company_numbers()
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    plan = []
    for event in EVENTS:
        cik = event.get("company") or today.get(event["lab_key"])
        if cik is None:
            print(f"STOP: no company number for {event['lab_key']}. Nothing is read.")
            return 2
        day = date.fromisoformat(event["day"])
        if count_only:
            index, filings, lists_not_saved = succession.on_disk(cik)
        else:
            index = joins.index_of(cik, calls)
            filings = joins.all_filings(index, calls)
            lists_not_saved = 0
        current = chosen(filings, day)
        plan.append({**event, "company": cik, "secs_name": index.get("name") if index else None, "lists_to_fetch": lists_not_saved,
                     "list_is_saved": index is not None, "current": current,
                     "not_saved": sum(not lists.saved_path(cik, filing).is_file() for filing in current)})
    for item in plan:
        print(f"   {item['parent']:4s} {item['day']} {item['company']} {item['secs_name']!r} (the parent names {item['named_by_the_parent']!r}): "
              f"filing lists not saved {item['lists_to_fetch'] if item['list_is_saved'] else 'the list itself, and any older list it names'}; "
              f"reports chosen {len(item['current'])}, not saved {item['not_saved']}")
    lists_known = sum(item["lists_to_fetch"] for item in plan if item["list_is_saved"]) + sum(not item["list_is_saved"] for item in plan)
    documents = sum(item["not_saved"] for item in plan)
    if count_only or lists_only:
        if count_only:
            print(f"DRY RUN, no call made. SEC calls a run would make: filing lists {lists_known} (more if a list not yet saved names older lists), "
                  f"then documents {documents} from the lists that are saved (count again after --lists). The limit is {LIMIT} in all.")
        else:
            print(f"FILING LISTS FETCHED: {calls}. Count again before the read.")
            succession.record_what_was_saved(calls)
        guard.assert_scratch(paths.scratch_db())
        return 0
    if lists_known + documents + sum(calls.values()) > LIMIT:
        print(f"STOP: {lists_known + documents + sum(calls.values())} calls would be over the limit of {LIMIT}. Nothing is read.")
        return 2

    rows = []
    for item in plan:
        gathered = []
        for filing in item["current"]:
            text = joins.filing_text(item["company"], filing, calls)
            flat = re.sub(r"\s+", " ", text)
            cover_table = _COVER.search(flat)
            gathered.append({"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"], "document": filing["document"],
                             "items": filing["items"], **lists.passages(text),
                             "cover_table_of_securities": cover_table.group(0)[:700] if cover_table else None,
                             "symbol_sentences": sentences_with(text, lambda low: "symbol" in low, 12),
                             "rate_sentences": sentences_with(text, lambda low: ("for each" in low or "for every" in low) and "share" in low, 20)})
        rows.append({**{name: item[name] for name in ("parent", "day", "lab_key", "company", "secs_name", "named_by_the_parent")},
                     "documents": gathered})
    succession.record_what_was_saved(calls)
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "passages gathered for the lead to read; nothing is decided and nothing is fixed here",
                            "sec_calls": calls, "limit": LIMIT, "rows": rows})
    guard.assert_scratch(paths.scratch_db())
    for row in rows:
        print(f"   {row['parent']:4s} {row['day']}: documents {len(row['documents'])} | "
              + "; ".join(f"{doc['filed']} cover {'yes' if doc['cover_table_of_securities'] else 'no'}, symbol sentences "
                          f"{len(doc['symbol_sentences'])}, rate sentences {len(doc['rate_sentences'])}" for doc in row["documents"]))
    print(f"SEC calls: {calls} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
