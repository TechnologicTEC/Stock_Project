"""The fund's own record of SPY's distributions, looked for in its SEC
filings. The owner, 12 Dec 2026, session 4, on March 2016 and June 2018 (Alpaca's
list and its adjusted series hold no dividend of SPY in either quarter):
"Read the fund's own record of its distributions: its SEC filings first (a
dry run with the count, then my go), or State Street's own published
distribution history if the filings do not give each quarter's ex-date and
amount. No aggregator site." Written and committed before it is run.

THE FUND. SEC's own ticker file, saved in the data folder
(raw/edgar/company_tickers.json), gives the ticker SPY one company: its
number and name are read from that file (`company`), never typed from
memory.

IN STAGES, each counted before it is made, each on his go.
  1. THE FILING LIST. The fund's index (1 call). The index holds its latest
     filings and names the older lists; those cannot be counted until the
     index is saved (RULES.md: "fetch the lists first and count again"). A
     run of --lists fetches exactly what its dry run counted: the index
     alone when it is not saved, and stops; then the older lists it names.
  2. THE DOCUMENTS. Chosen from the saved list by a rule that is written
     into this script AFTER the list is saved (its forms and days are read,
     no document) and BEFORE any document is read.

THE LIST, as it came (results/spy_filing_index.json, 12 Dec 2026, 1 call):
277 filings, no older list. From 2016 on: 22 reports to holders (N-30D, two
a year: a half-yearly one for the six months to 31 March and a yearly one
for the year to 30 September), 11 yearly prospectuses (485BPOS), 32
supplements (497), 10 notices 24F-2NT, 8 N-CEN, 30 portfolio reports, 3
NSAR-U.

THE RULE FOR THE DOCUMENTS (`documents`), written 12 Dec 2026 before any is
read. The owner's cap that day: "up to 15 documents from SEC". FIFTEEN:
  the year     every yearly report to holders for a year ended 30 September
               2016 to 2026 (11). Between them the eleven years hold every
               quarter from December 2015 to September 2026: if a yearly
               report states each quarter's ex-date and amount, these are
               the whole record, and Alpaca's 41 can be held against it.
  the half     the two half-yearly reports whose half holds March 2016 (to
               31 March 2016) and 20 March 2026 (to 31 March 2026) (2)
  the words    the first yearly prospectus filed after 30 September 2016 and
               after 30 September 2018 (2): what the trust says in words
               about when it pays, in the two years with a quarter missing
A count over 15 is not fetched in part: the script stops.

WHAT IS GATHERED from each (`gathered`): how often each plain word occurs
(ex-dividend, distribut, dividend, per unit, quarter, record date), and the
passages around the words that would state a distribution (an ex-dividend
date, a record date, distributions a unit, "less distributions",
"distributions to unitholders", dividends payable). A yearly total is read
only to see whether a quarter is missing (the owner: "Do not work out a quarter's
amount from a yearly total: a total may show a quarter is missing, but each
amount comes from a record that states it").

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.
    --lists        fetch the filing lists the dry run counted, then stop
    --read         read the documents the dry run counted

It GATHERS. It rules nothing and fixes nothing: what the record says is read
by the lead and put to the owner.

SEC: 0.11 s apart (the engine's own throttle), one script at a time. Filings
only. No price, no return, no score.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/spy_distribution_filings.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import json  # noqa: E402
import re  # noqa: E402

from research.lab import paths, pull, results  # noqa: E402

HERE = Path(__file__).resolve().parent
TICKER = "SPY"
SINCE = "2016-01-01"                 # the bars start on 4 January 2016
OUT = HERE / "results" / "spy_filing_index.json"                  # what fetching the index found
OUT_OLDER = HERE / "results" / "spy_filing_lists_older.json"      # what fetching the older lists found
OUT_READ = HERE / "results" / "spy_distribution_filings.json"     # what the documents say
MOST_DOCUMENTS = 15                  # the owner's cap, 12 Dec 2026
YEAR, HALF, PROSPECTUS = "the year", "the half", "the words"
REPORT, YEARLY_PROSPECTUS = "N-30D", "485BPOS"
YEARS = range(2016, 2027)            # years ended 30 September 2016 to 2026
HALVES = ("2016-03-31", "2026-03-31")
AFTER = ("2016-09-30", "2018-09-30")
PLAIN_WORDS = ("ex-dividend", "distribut", "dividend", "per unit", "quarter", "record date")
STATES = re.compile(r"ex-dividend|ex-date|record date|distributions? (?:per|a) unit|less distributions|distributions to unitholders|"
                    r"dividends? payable", re.IGNORECASE)
BEFORE_A_WORD, AFTER_A_WORD = 200, 400
MOST_PASSAGES = 60


def documents(index: dict) -> list[dict]:
    """The documents the rule names (the docstring), from the index's own rows, oldest first: each with its form, the
    day it was filed, its period, its number and file, and why it is read."""
    block = index["filings"]["recent"]
    rows = [{"form": form, "filed": filed, "period": period, "accession": accession, "document": document}
            for form, filed, period, accession, document in zip(block["form"], block["filingDate"], block["reportDate"],
                                                                 block["accessionNumber"], block["primaryDocument"])]
    rows.sort(key=lambda row: (row["filed"], row["accession"]))
    chosen = []
    for row in rows:
        if row["form"] == REPORT and row["period"] in {f"{year}-09-30" for year in YEARS}:
            chosen.append({**row, "why": YEAR})
        elif row["form"] == REPORT and row["period"] in HALVES:
            chosen.append({**row, "why": HALF})
    for day in AFTER:
        later = [row for row in rows if row["form"] == YEARLY_PROSPECTUS and row["filed"] > day]
        if later:
            chosen.append({**later[0], "why": PROSPECTUS})
    return sorted(chosen, key=lambda row: (row["filed"], row["accession"]))


def over_the_cap(count: int) -> bool:
    return count > MOST_DOCUMENTS


def saved_path(cik: str, filing: dict) -> Path:
    """Where joins_filings.filing_text saves a document it fetches."""
    return paths.raw("edgar_phase1", "filings_read") / f"CIK{cik}_{filing['accession']}_{filing['document'].replace('/', '_')}"


def gathered(text: str) -> dict:
    """How often each plain word occurs, and the passages around the words that would state a distribution: from 200
    characters before each to 400 after it, passages that overlap joined, the first 60 kept."""
    flat = " ".join(text.split())
    low = flat.lower()
    spans: list[list[int]] = []
    for match in STATES.finditer(flat):
        lo, hi = max(0, match.start() - BEFORE_A_WORD), min(len(flat), match.end() + AFTER_A_WORD)
        if spans and lo <= spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], hi)
        else:
            spans.append([lo, hi])
    return {"chars": len(flat), "plain_words": {word: low.count(word) for word in PLAIN_WORDS}, "passages_found": len(spans),
            "passages": [flat[lo:hi] for lo, hi in spans[:MOST_PASSAGES]]}


def company(ticker_file) -> dict:
    """{"cik", "name"} of the one company SEC's own ticker file gives SPY. None, or more than one, is an error."""
    held = json.loads(paths.must_exist(Path(ticker_file)).read_text(encoding="utf-8"))
    rows = [row for row in held.values() if row.get("ticker") == TICKER]
    if len(rows) != 1:
        raise ValueError(f"SEC's ticker file gives {TICKER} {len(rows)} companies, not one: the fund is not guessed")
    return {"cik": f"{int(rows[0]['cik_str']):010d}", "name": rows[0]["title"]}


def state(on_disk: tuple) -> dict:
    """What is saved and what a run would fetch, from what successor_filings.on_disk found: (the saved index, the
    filings the saved lists hold, how many lists are not saved). With no index saved the count is the index alone:
    the older lists it names are not known."""
    index, filings, not_saved = on_disk
    if not index:
        return {"index_saved": False, "calls": 1, "older_lists_named": None, "older_lists_not_saved": None, "filings_held": 0}
    return {"index_saved": True, "calls": not_saved, "older_lists_named": len(index["filings"].get("files", [])),
            "older_lists_not_saved": not_saved, "filings_held": len(filings)}


def plan(fund: dict, found: dict) -> list[str]:
    """What the dry run prints, and what a run of --lists prints before it asks."""
    lines = [f"{TICKER}: SEC company {fund['cik']}, {fund['name']} (SEC's own ticker file)"]
    if not found["index_saved"]:
        lines.append("its filing index: NOT SAVED | TO FETCH NOW: 1 (the index). The older lists it names cannot be counted until "
                     "it is saved: count again then.")
    else:
        lines.append(f"its filing index: saved | older lists it names: {found['older_lists_named']}, not saved "
                     f"{found['older_lists_not_saved']} | filings in the saved lists: {found['filings_held']} | "
                     f"TO FETCH NOW: {found['calls']}")
    return lines


def forms(filings: list[dict]) -> dict:
    """{form: {"filings", "first", "last"}} of the filings filed from 2016 on: forms and days only, no document."""
    out: dict[str, dict] = {}
    for filing in sorted(filings, key=lambda filing: filing["filed"]):
        if filing["filed"] < SINCE:
            continue
        entry = out.setdefault(filing["form"], {"filings": 0, "first": filing["filed"], "last": filing["filed"]})
        entry["filings"] += 1
        entry["last"] = filing["filed"]
    return dict(sorted(out.items()))


def main(argv: list[str]) -> int:
    count_only, lists_only, read = "--count-only" in argv, "--lists" in argv, "--read" in argv
    if count_only + lists_only + read != 1:
        print("one of --count-only (a dry run), --lists or --read")
        return 2

    import successor_filings as succession  # noqa: E402  (starts on the scratch database and reads the one identity line)

    from research.lab import engine_pin  # noqa: E402
    from research.lab0 import guard  # noqa: E402

    fund = company(paths.raw("edgar", "company_tickers.json"))
    on_disk = succession.on_disk(fund["cik"])
    found = state(on_disk)
    for line in plan(fund, found):
        print(line)
    held = forms(on_disk[1])
    if held:
        print(f"forms filed from {SINCE} on, in the saved lists: " + ", ".join(f"{form} {entry['filings']}" for form, entry in held.items()))
    chosen = documents(on_disk[0]) if found["index_saved"] and not found["calls"] else None      # only from a whole list
    to_read = None if chosen is None else sum(not saved_path(fund["cik"], doc).is_file() for doc in chosen)
    if chosen is not None:
        print(f"documents the rule names: {len(chosen)} (the cap is {MOST_DOCUMENTS}) | not saved, TO FETCH: {to_read}")
        for doc in chosen:
            print(f"   {doc['filed']} {doc['form']:8s} period {doc['period'] or '-':10s} {doc['accession']} {doc['why']:9s} "
                  f"saved: {saved_path(fund['cik'], doc).is_file()}")
    if count_only:
        print(f"DRY RUN, no call made. SEC calls a run of --lists would make: {found['calls']}; a run of --read: "
              f"{'not countable until the lists are saved' if to_read is None else to_read}. 0.11 s apart.")
        guard.assert_scratch(paths.scratch_db())
        return 0

    joins = succession.joins
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    if read:
        if chosen is None:
            print("STOP: the filing lists are not all saved. Nothing is read.")
            return 2
        if over_the_cap(len(chosen)):
            print(f"STOP: the rule names {len(chosen)} documents and the cap is {MOST_DOCUMENTS}. Nothing is fetched.")
            return 2
        read_documents = []
        for doc in chosen:
            text = joins.filing_text(fund["cik"], doc, calls)
            read_documents.append({**doc, **gathered(text)})
        succession.record_what_was_saved(calls)
        out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
               "what_this_is": "passages gathered for the lead to read; nothing is decided and nothing is fixed here",
               "fund": fund, "cap": MOST_DOCUMENTS, "documents_the_rule_names": len(chosen), "calls_counted_beforehand": to_read,
               "sec_calls": calls, "documents": read_documents}
        results.write_new(OUT_READ, out)
        guard.assert_scratch(paths.scratch_db())
        for doc in read_documents:
            print(f"   {doc['filed']} {doc['form']:8s} {doc['why']:9s} {doc['chars']:>9,} characters | passages {doc['passages_found']} | "
                  f"{doc['plain_words']}")
        print(f"SEC calls made: {calls['filings']} (counted beforehand: {to_read}) | wrote {OUT_READ.name}")
        return 0 if calls["filings"] == to_read else 2
    if not found["calls"]:
        print("nothing to fetch: every list is saved")
        return 0

    stage = "older" if found["index_saved"] else "index"
    if stage == "index":
        index = joins.index_of(fund["cik"], calls)              # the index alone: what the dry run counted
    else:
        index = on_disk[0]
        joins.all_filings(index, calls)                          # every older list the index names and is not saved
    succession.record_what_was_saved(calls)
    after = succession.on_disk(fund["cik"])
    made = calls["filing_indexes"] + calls["older_filing_lists"]
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "the fund's filing lists, saved; forms and days only; no document is read and nothing is decided here",
           "fund": fund, "sec_name": index.get("name"), "stage": stage, "calls_counted_beforehand": found["calls"], "sec_calls": calls,
           "calls_made": made, "after": state(after), "forms_filed_since_2016": forms(after[1])}
    if stage == "index":
        results.write_new(OUT, out)
    else:
        results.write_new(OUT_OLDER, out)
    guard.assert_scratch(paths.scratch_db())
    print(f"SEC calls made: {made} (counted beforehand: {found['calls']}) | SEC's name for the company: {index.get('name')}")
    for line in plan(fund, state(after)):
        print(line)
    print(f"wrote {(OUT if stage == 'index' else OUT_OLDER).name}")
    return 0 if made == found["calls"] else 2


if __name__ == "__main__":
    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
