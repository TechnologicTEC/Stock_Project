"""One more named document for the 7 spin-offs read further: Loyalty
Ventures' own current report of 8 November 2021. (the owner, 11 Dec 2026: "The 7
spin-offs: read further, at most 30 SEC calls, counted first.") It GATHERS
passages for the lead to read. It rules nothing. Written and committed
before it is run.

WHY. seven_spin_offs_filings.py chose a company's reports by their items
(2.01, 3.01, 3.03 or 5.01) and chose none of Loyalty Ventures' (0001870997):
its report filed on the day itself, 0001870997-21-000009, carries the items
1.01, 5.02, 5.03, 8.01 and 9.01. Its filing list, saved by that script and
read for forms and dates only, shows it as the company's one current report
within 10 days after the day (the other two, of 28 October and 4 November
2021, are before the distribution). Chosen from the list before it is read.

THE COUNT: 1 SEC CALL. With the 10 of seven_spin_offs_filings.py: 11 of the
30 he allowed.

WHAT IS GATHERED: as seven_spin_offs_filings.py gathers (its own functions):
the plain words and pattern sentences, the cover's table of securities, the
sentences with "symbol", the rate sentences.

    --count-only   a dry run. NO CALL.
    (nothing)      the read

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/seven_spin_offs_more.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import seven_spin_offs_filings as seven  # noqa: E402  (starts on the scratch database and reads the one identity line)

import re  # noqa: E402

from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

lists, succession, joins = seven.lists, seven.succession, seven.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "seven_spin_offs_more.json"
CIK, NAMED = "0001870997", "0001870997-21-000009"


def main(argv: list[str]) -> int:
    count_only = "--count-only" in argv
    index, filings, lists_not_saved = succession.on_disk(CIK)
    chosen = [filing for filing in filings if filing["accession"] == NAMED]
    if lists_not_saved or len(chosen) != 1:
        print(f"STOP: the saved list does not hold the named filing (lists not saved {lists_not_saved}). Nothing is read.")
        return 2
    filing = chosen[0]
    saved = lists.saved_path(CIK, filing).is_file()
    print(f"   {filing['filed']} {filing['form']} {filing['accession']} {filing['document']} items {filing.get('items')} saved: {saved}")
    if count_only:
        print(f"DRY RUN, no call made. SEC calls a run would make: {0 if saved else 1}.")
        guard.assert_scratch(paths.scratch_db())
        return 0
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    text = joins.filing_text(CIK, filing, calls)
    flat = re.sub(r"\s+", " ", text)
    cover = seven._COVER.search(flat)
    document = {"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"], "document": filing["document"],
                "items": filing["items"], **lists.passages(text), "cover_table_of_securities": cover.group(0)[:700] if cover else None,
                "symbol_sentences": seven.sentences_with(text, lambda low: "symbol" in low, 12),
                "rate_sentences": seven.sentences_with(text, lambda low: ("for each" in low or "for every" in low) and "share" in low, 20)}
    succession.record_what_was_saved(calls)
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "passages gathered for the lead to read; nothing is decided and nothing is fixed here",
                            "parent": "BFH", "day": "2021-11-08", "company": CIK, "secs_name": index.get("name") if index else None,
                            "sec_calls": calls, "documents": [document]})
    guard.assert_scratch(paths.scratch_db())
    print(f"   cover: {document['cover_table_of_securities']!r}")
    print(f"SEC calls: {calls} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
