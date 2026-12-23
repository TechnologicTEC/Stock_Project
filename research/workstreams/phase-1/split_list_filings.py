"""What each split-list event is, read in the company's own filings (registry
phase-1.yaml, P1-C2, what_follows_it (B); the owner, 7 Dec 2026). It GATHERS
passages for the lead to read. It rules nothing: every ruling is written by
hand into split_list_rulings.csv with the filing's number and the sentence.
Written and committed before it is run.

THE EVENTS: the ones the count sent on (results/split_list_count.json,
"goes_to_the_filings"): every event the share count does not plainly follow,
and every event with a factor under 1.

WHAT IS READ for an event on day E, from the company the key was on E (and
the company it was the day before, where that is another):
  current reports   every 8-K, 8-K/A, 8-K12B and 8-K12G3 filed from 30 days
                    before E to 10 days after it
  the next report   the first 10-Q or 10-K filed on or after E. Read only
                    with --reports, for the keys named after it, where the
                    current reports do not settle the event (these files are
                    large)
For each document: how often each PLAIN WORD occurs (split, reverse, spin,
distribut, for every, dividend, separation, merger), as a check on the
pattern, and the sentences the pattern finds.

    --count-only          a dry run: what is saved, what a run would fetch. NO CALL.
    --lists               fetch only the filing lists that are not saved, then stop
    (nothing)             read the current reports
    --reports KEY,KEY     read the next 10-Q or 10-K as well, for those keys

SEC: 0.11 s apart (the engine's own throttle), one script at a time. Filings
only. No price, no return, no score.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/split_list_filings.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import successor_filings as succession  # noqa: E402  (starts on the scratch database and reads the one identity line)

import json  # noqa: E402
import re  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402

from research.lab import engine_pin, paths, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

joins = succession.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "split_list_filings.json"
COUNTED = HERE / "results" / "split_list_count.json"
HINTS = HERE / "results" / "corporate_actions_typed.json"
DAYS_BEFORE, DAYS_AFTER = 30, 10
CURRENT = {"8-K", "8-K/A", "8-K12B", "8-K12G3"}
PERIODIC = {"10-Q", "10-K", "10-KT", "10-QT"}
PLAIN_WORDS = ("split", "reverse", "spin", "distribut", "for every", "dividend", "separation", "merger")
SAYS = re.compile(
    r"stock split|reverse split|share split|split of (?:its|the|our)|for[- ](?:one|two|three|four|five|six|seven|eight|nine|ten|\d+) "
    r"|spin-?off|spun off|distribut|separation|for every|pro rata|stock dividend|special dividend|exchange ratio|"
    r"converted into|right to receive|shares? outstanding", re.IGNORECASE)
MOST_SENTENCES = 14
# ADDED 7 DEC 2026, about 5pm NZ, on the owner's word, before any filing was read ("Add Silgan (the 2017 doubling
# of its share count) to the filing read"). Not an event of the lists: a jump of the opposite fault, its
# share count 55.1 million on 28 April 2017 and 110.3 million on 31 July 2017 with no listed event. Its
# window runs from 30 days before the earlier count's day to 10 days after the later one's.
EXTRA = [{"key": "SLGN", "day": "2017-04-28", "upto": "2017-07-31", "factor": 2.0006,
          "verdict": "the opposite fault: the count doubles with no listed event",
          "company_on_the_day": "0000849869", "company_the_day_before": "0000849869", "goes_to_the_filings": True}]


def saved_path(cik: str, filing: dict) -> Path:
    return paths.raw("edgar_phase1", "filings_read") / f"CIK{cik}_{filing['accession']}_{filing['document'].replace('/', '_')}"


def chosen(filings: list[dict], day: date, upto: date | None = None) -> tuple[list[dict], dict | None]:
    """(the current reports in the window, nearest the day first; the first 10-Q or 10-K filed on or after the day).
    upto   for a jump between two counts rather than an event on one day: the window runs from 30 days
           before `day` (the earlier count's day) to 10 days after `upto` (the later count's)."""
    lo, hi = (day - timedelta(days=DAYS_BEFORE)).isoformat(), ((upto or day) + timedelta(days=DAYS_AFTER)).isoformat()
    current = sorted((f for f in filings if f["form"] in CURRENT and lo <= f["filed"] <= hi and f["document"]),
                     key=lambda f: (abs((date.fromisoformat(f["filed"]) - day).days), f["filed"], f["accession"]))
    later = sorted((f for f in filings if f["form"] in PERIODIC and f["filed"] >= day.isoformat() and f["document"]),
                   key=lambda f: (f["filed"], f["accession"]))
    return current, (later[0] if later else None)


def passages(text: str) -> dict:
    flat = " ".join(text.split())
    low = flat.lower()
    found = []
    for part in re.split(r"(?<=[.;])\s+(?=[A-Z(])", flat):
        if SAYS.search(part) and len(part) >= 40 and part[:200] not in [f[:200] for f in found]:
            found.append(part[:600])
    return {"chars": len(flat), "plain_words": {word: low.count(word) for word in PLAIN_WORDS},
            "sentences_found": len(found), "sentences": found[:MOST_SENTENCES]}


def main(argv: list[str]) -> int:
    count_only, lists_only = "--count-only" in argv, "--lists" in argv
    with_reports = set(argv[argv.index("--reports") + 1].split(",")) if "--reports" in argv else set()
    events = [row for row in json.loads(COUNTED.read_text(encoding="utf-8"))["events_each"] if row["goes_to_the_filings"]]
    events += EXTRA
    hints = {(row["key"], row["day"]): row["alpaca_within_5_days"]
             for row in json.loads(HINTS.read_text(encoding="utf-8"))["events_each"]} if HINTS.is_file() else {}
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    plan = []
    for row in events:
        day = date.fromisoformat(row["day"])
        ciks = [cik for cik in dict.fromkeys((row["company_on_the_day"], row["company_the_day_before"])) if cik]
        for cik in ciks or [None]:
            item = {"key": row["key"], "day": row["day"], "factor": row["factor"], "verdict": row["verdict"], "company": cik,
                    "alpaca_hint": hints.get((row["key"], row["day"]), [])}
            if cik is None:
                plan.append({**item, "why_not_read": "the key has no SEC company number on the day"})
                continue
            if count_only:
                # EVERY list not saved is counted (corrected 8 Dec 2026, before this script is run again). Until then
                # a list was counted only where the saved filings did not reach back to the event's window; the
                # fetch (joins.all_filings) takes every older list a company's index names. That count said 13
                # where the fetch made 55 (7 Dec), and its copy in big_steps_filings.py said 4 where the fetch
                # made 26 (8 Dec). RULES.md: count with the same function that fetches.
                index, filings, lists_not_saved = succession.on_disk(cik)
                item["lists_to_fetch"] = lists_not_saved
            else:
                index = joins.index_of(cik, calls)
                filings = joins.all_filings(index, calls)
                item["lists_to_fetch"] = 0
            current, later = chosen(filings, day, date.fromisoformat(row["upto"]) if row.get("upto") else None)
            plan.append({**item, "company_name": index.get("name") if index else None, "current": current, "next_report": later})

    to_read = [item for item in plan if "why_not_read" not in item]
    summary = {"events": len(events), "event_companies_to_read": len(to_read),
               "not_read": [(item["key"], item["day"], item["why_not_read"]) for item in plan if "why_not_read" in item],
               "filing_lists_not_saved": sum(item["lists_to_fetch"] for item in to_read),
               "events_with_no_current_report_in_the_window": sum(not item["current"] for item in to_read),
               "current_reports": sum(len(item["current"]) for item in to_read),
               "current_reports_not_saved": sum(not saved_path(item["company"], f).is_file() for item in to_read for f in item["current"]),
               "next_reports": sum(item["next_report"] is not None for item in to_read),
               "next_reports_not_saved": sum(item["next_report"] is not None and not saved_path(item["company"], item["next_report"]).is_file()
                                             for item in to_read)}
    if count_only or lists_only:
        print(("DRY RUN, no call made. " if count_only else f"FILING LISTS FETCHED: {calls}. ") + json.dumps(summary))
        if count_only:
            print(f"calls a run would make: filing lists {summary['filing_lists_not_saved']} first (then count again); "
                  f"current reports {summary['current_reports_not_saved']}; and, only where asked with --reports, up to "
                  f"{summary['next_reports_not_saved']} next reports")
            by_count = Counter(len(item["current"]) for item in to_read)
            print(f"current reports an event: {sorted(by_count.items())}")
        if lists_only:
            succession.record_what_was_saved(calls)
        guard.assert_scratch(paths.scratch_db())
        return 0

    out_rows = []
    for item in to_read:
        documents = []
        wanted = list(item["current"]) + ([item["next_report"]] if item["next_report"] and item["key"] in with_reports else [])
        for filing in wanted:
            text = joins.filing_text(item["company"], filing, calls)
            documents.append({"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"], "items": filing["items"],
                              **passages(text)})
        out_rows.append({**{k: item[k] for k in ("key", "day", "factor", "verdict", "company", "company_name", "alpaca_hint")},
                         "next_report_not_read": (f"{item['next_report']['form']} {item['next_report']['filed']} {item['next_report']['accession']}"
                                                  if item["next_report"] and item["key"] not in with_reports else None),
                         "documents": documents})
    succession.record_what_was_saved(calls)
    results.write_new(OUT, {"run": engine_pin.stamp(), "what_this_is": "passages gathered for the lead to read; nothing is decided here",
                            "sec_calls": calls, "summary": summary, "next_reports_read_for": sorted(with_reports),
                            "not_read": summary["not_read"], "rows": out_rows})
    guard.assert_scratch(paths.scratch_db())
    print(f"events read: {len(out_rows)} | SEC calls: {calls} | wrote {OUT.name}")
    for row in out_rows:
        words = Counter()
        for document in row["documents"]:
            words.update(document["plain_words"])
        print(f"   {row['key']:8s} {row['day']} f={row['factor']:.4f} {row['verdict'][:16]:16s} documents {len(row['documents'])} | {dict(words)}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
