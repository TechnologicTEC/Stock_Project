"""MAC on 21 April 2020: two named filings read, because the window of
two_days_filings.py held none. (the owner, 11 Dec 2026: "Yes, read both (saved
documents first, then SEC calls counted)"; his go of that night: "10 reports
for MAC; stop and bring me anything over".) It GATHERS passages for the lead
to read. It rules nothing and fixes nothing. Written and committed before it
is run.

WHY. two_days_filings.py reads the current reports filed from 30 days before
the day to 10 days after it, and Macerich (0000912242) filed none in that
window (results/two_days_filings.json). Its saved filing list, read for
forms and dates only, with no call, shows around the day:
  2020-03-16  8-K   0001193125-20-074958  items 8.01, 9.01   (36 days before)
  2020-05-11  10-Q  0000912242-20-000007  the first periodic report after
THE LEAD'S READING, for the owner to overrule: his limit is on how many of MAC's
reports are fetched (10). These two are chosen from the list before either
is read; no other is fetched here. 2 SEC CALLS.

WHAT IS GATHERED from each: how often each plain word occurs, and the
sentences the pattern of split_list_filings.py finds (its own function); and
for the word "dividend", every sentence that holds it and a dollar figure,
because the day's question is what dividend went ex (Alpaca's list holds
1.90 a share; the series steps by 39.96%, the listed rate by 43.58%).

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.
    (nothing)      the read

SEC: 0.11 s apart (the engine's own throttle), one script at a time. Filings
only. No price, no return, no score.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/mac_day_filings.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import split_list_filings as lists  # noqa: E402  (starts on the scratch database and reads the one identity line)

import re  # noqa: E402

from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

succession, joins = lists.succession, lists.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "mac_day_filings.json"
CIK = "0000912242"
NAMED = ("0001193125-20-074958", "0000912242-20-000007")
_SENTENCE = re.compile(r"(?<=[.!?])\s+")
_DOLLARS = re.compile(r"\$\s?\d")


def dividend_sentences(text: str) -> list[str]:
    """Every sentence that holds the word "dividend" and a dollar figure, in the order written, each once."""
    out, seen = [], set()
    for sentence in _SENTENCE.split(re.sub(r"\s+", " ", text)):
        if "dividend" in sentence.lower() and _DOLLARS.search(sentence) and sentence not in seen:
            seen.add(sentence)
            out.append(sentence.strip()[:700])
    return out


def main(argv: list[str]) -> int:
    count_only = "--count-only" in argv
    _, filings, lists_not_saved = succession.on_disk(CIK)
    chosen = [filing for filing in filings if filing["accession"] in NAMED]
    if lists_not_saved or sorted(filing["accession"] for filing in chosen) != sorted(NAMED):
        print(f"STOP: the saved lists do not hold the two named filings (lists not saved {lists_not_saved}). Nothing is read.")
        return 2
    not_saved = sum(not lists.saved_path(CIK, filing).is_file() for filing in chosen)
    for filing in chosen:
        print(f"   {filing['filed']} {filing['form']:5s} {filing['accession']} {filing['document']} saved: {lists.saved_path(CIK, filing).is_file()}")
    if count_only:
        print(f"DRY RUN, no call made. SEC calls a run would make: {not_saved}. 0.11 s apart.")
        guard.assert_scratch(paths.scratch_db())
        return 0
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    documents = []
    for filing in sorted(chosen, key=lambda filing: filing["filed"]):
        text = joins.filing_text(CIK, filing, calls)
        found = dividend_sentences(text)
        documents.append({"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"], "document": filing["document"],
                          "items": filing.get("items"), **lists.passages(text), "dividend_sentences_with_a_dollar_figure": len(found),
                          "dividend_sentences": found[:40]})
    succession.record_what_was_saved(calls)
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "passages gathered for the lead to read; nothing is decided and nothing is fixed here",
                            "key": "MAC", "day": "2020-04-21", "company": CIK, "sec_calls": calls, "documents": documents})
    guard.assert_scratch(paths.scratch_db())
    for doc in documents:
        print(f"   {doc['filed']} {doc['form']}: {doc['chars']} characters, sentences the pattern finds {doc['sentences_found']}, "
              f"dividend sentences with a dollar figure {doc['dividend_sentences_with_a_dollar_figure']}")
    print(f"SEC calls: {calls} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
