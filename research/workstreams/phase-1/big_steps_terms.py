"""(b) The 22 spin-offs of 2021-26: each event's RATE and SYMBOL, cited from
the saved documents, checked against those documents character for
character, and written as a terms table for the events that have both.
(the owner, 10 Dec 2026: "(b) the 22 spin-offs of 2021-26 against the engine's
factor (dry run with the call count first, for my go)".) Written and
committed before it is run. No call, no price, no return, no score.

WHERE THE SENTENCES COME FROM. A reading pass over the 133 saved current
reports of results/big_steps_filings.json, made on 11 Dec 2026 by a helper
session and saved as it came (big_steps_terms_proposed.json). THAT FILE IS A
PROPOSAL, NOT A FINDING. This script trusts none of it:
  - each quoted sentence must be IN the saved document it names
    (raw/edgar_phase1/filings_read, read as research.lab.annual_reports.
    as_text reads it), compared with all white space taken out of both and
    nothing else changed. A sentence that is not there is NOT CITED.
  - the rate is written as a fraction only where it is within 0.00001 of
    the proposal's figure, and the lead read every rate sentence against it
    before this was committed.
  - the new company's SEC number is not taken from the proposal: it is the
    number SEC's dated ticker lists carry under the cited symbol on the
    first copy dated on or after the day, with the name on that list. A
    name on the list that shares no distinctive word with the name the
    filing gives (research.lab0.identity.names_agree) is said, and the
    event is NOT put into the table.

THE TABLE (spin_off_terms_big_steps.csv, the columns of
spin_off_terms_no_list.csv) gets a row for an event ONLY IF: its rate for
each parent share and its symbol are each in a saved sentence; the proposal
reads it as a new listing; and SEC's lists carry the symbol as above. Every
other event is listed in the result with what it lacks. Nothing is guessed
and nothing is filled in.

NOTHING IS APPLIED TO ANY SERIES. The first closes are another script's
(big_steps_first_closes.py), after the owner's go.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/big_steps_terms.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
from datetime import date  # noqa: E402
from fractions import Fraction  # noqa: E402

from research.lab import annual_reports as reports  # noqa: E402
from research.lab import engine_pin, results  # noqa: E402
from research.lab0 import identity  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "big_steps_terms.json"
PROPOSED = HERE / "big_steps_terms_proposed.json"
READ = HERE / "big_steps_read.csv"
TABLE = HERE / "spin_off_terms_big_steps.csv"
COLUMNS = ("key", "day", "new_company", "new_symbol", "rate", "rate_per_share_after_the_day", "rate_accession", "says_rate",
           "symbol_accession", "says_symbol", "cik", "name_on_secs_list")
EVENTS = 22
NEW_LISTING = "new listing"


def bare(text: str) -> str:
    return re.sub(r"\s+", "", text or "")


def in_the_document(cik: str, accession: str | None, document: str | None, sentence: str | None) -> bool | None:
    """Whether the sentence is in the saved document, all white space taken out of both. None where there
    is no sentence, or the document is not saved."""
    if not sentence or not accession or not document:
        return None
    path = paths.raw("edgar_phase1", "filings_read") / f"CIK{cik}_{accession}_{document.replace('/', '_')}"
    if not path.is_file():
        return None
    return bare(sentence) in bare(reports.as_text(path.read_text(encoding="utf-8", errors="replace")))


def as_a_fraction(figure) -> str | None:
    if figure is None:
        return None
    found = Fraction(float(figure)).limit_denominator(10)
    return (str(found.numerator) if found.denominator == 1 else f"{found.numerator}/{found.denominator}") if abs(float(found) - float(figure)) < 1e-5 else None


def main() -> int:
    proposed = json.loads(PROPOSED.read_text(encoding="utf-8"))["events"]
    with open(READ, encoding="utf-8", newline="") as handle:
        read = [(row["key"], row["day"]) for row in csv.DictReader(handle)]
    if len(proposed) != EVENTS or sorted((item["key"], item["day"]) for item in proposed) != sorted(read):
        print(f"STOP: the proposal's events are not the {EVENTS} of {READ.name}. Nothing is written.")
        return 2
    if TABLE.exists():
        print(f"STOP: {TABLE.name} is already there. A table is never written over.")
        return 2
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))

    rows, table = [], []
    for item in sorted(proposed, key=lambda item: (item["day"], item["key"])):
        day, cik = date.fromisoformat(item["day"]), str(item["parent_cik"]).zfill(10)
        rate_there = in_the_document(cik, item.get("rate_accession"), item.get("rate_document"), item.get("says_rate"))
        symbol_there = in_the_document(cik, item.get("symbol_accession"), item.get("symbol_document"), item.get("says_symbol"))
        rate = as_a_fraction(item.get("rate_per_parent_share")) if rate_there else None
        symbol = item.get("new_symbol") if symbol_there else None
        if symbol and symbol not in (item.get("says_symbol") or ""):
            symbol = None                                              # the symbol must be a word of its own sentence
        on_the_list = next(((when, copy[symbol]) for when, copy in history if when >= day and symbol in copy), None) if symbol else None
        names = identity.names_agree(item["handed_out_company"], [on_the_list[1][1]]) if on_the_list else None
        lacks = []
        if not rate:
            lacks.append("no rate for each parent share in a saved sentence" if not rate_there else "the rate is not a fraction this script can write")
        if not symbol:
            lacks.append("no symbol in a saved sentence")
        if item.get("kind") != NEW_LISTING:
            lacks.append(f"not read as a new listing ({item.get('kind')}): the rule for a company that already trades needs that company's close and its own terms")
        if symbol and not on_the_list:
            lacks.append("SEC's dated lists never carry the symbol from the day on")
        if on_the_list and not names:
            lacks.append(f"the name on SEC's list ({on_the_list[1][1]!r}) shares no distinctive word with the filing's name")
        row = {"key": item["key"], "day": item["day"], "handed_out_company": item["handed_out_company"], "kind_as_proposed": item.get("kind"),
               "rate_sentence_in_its_document": rate_there, "symbol_sentence_in_its_document": symbol_there, "rate": rate, "symbol": symbol,
               "rate_accession": item.get("rate_accession"), "rate_filed": item.get("rate_filed"), "says_rate": item.get("says_rate"),
               "symbol_accession": item.get("symbol_accession"), "says_symbol": item.get("says_symbol"),
               "secs_list": {"first_copy_from_the_day": on_the_list[0].isoformat(), "cik": on_the_list[1][0], "name": on_the_list[1][1]} if on_the_list else None,
               "names_agree": names, "other_rates_as_proposed": item.get("other_rates"), "notes_as_proposed": item.get("notes"),
               "in_the_table": not lacks, "lacks": lacks}
        rows.append(row)
        if not lacks:
            table.append({"key": item["key"], "day": item["day"], "new_company": re.sub(r"\s*\(.*$", "", item["handed_out_company"]).strip(),
                          "new_symbol": symbol, "rate": rate, "rate_per_share_after_the_day": rate, "rate_accession": item["rate_accession"],
                          "says_rate": " ".join(item["says_rate"].split()), "symbol_accession": item["symbol_accession"],
                          "says_symbol": " ".join(item["says_symbol"].split()), "cik": on_the_list[1][0], "name_on_secs_list": on_the_list[1][1]})

    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "the cited terms of the 22 events, each sentence checked against its saved document; nothing is applied to a series",
           "events": len(rows), "in_the_table": len(table), "not_in_the_table": [(row["key"], row["day"], row["lacks"]) for row in rows if row["lacks"]],
           "sentences_proposed_and_not_found_in_their_document": [(row["key"], row["day"], which) for row in rows
                                                                  for which, there in (("rate", row["rate_sentence_in_its_document"]),
                                                                                       ("symbol", row["symbol_sentence_in_its_document"])) if there is False],
           "table": TABLE.name, "each": rows}
    results.write_new(OUT, out, default=str)
    with open(TABLE, "x", encoding="utf-8", newline="\n") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
    guard.assert_scratch(paths.scratch_db())
    for row in rows:
        listed = f"{row['secs_list']['cik']} {row['secs_list']['name']!r} from {row['secs_list']['first_copy_from_the_day']}" if row["secs_list"] else "-"
        print(f"   {row['key']:5s} {row['day']} rate {str(row['rate']):5s} symbol {str(row['symbol']):5s} | sentences in their documents: rate "
              f"{row['rate_sentence_in_its_document']}, symbol {row['symbol_sentence_in_its_document']} | SEC's list: {listed} | "
              f"{'IN THE TABLE' if row['in_the_table'] else 'NOT: ' + '; '.join(row['lacks'])}"[:330])
    print(f"events {len(rows)} | in the table {len(table)} | proposed sentences not found in their document: "
          f"{out['sentences_proposed_and_not_found_in_their_document']}")
    print(f"wrote {OUT.name} and {TABLE.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
