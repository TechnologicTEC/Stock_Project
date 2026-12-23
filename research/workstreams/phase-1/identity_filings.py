"""What the companies' own filings say about the names the identity rule
flags (the owner, 7 Dec 2026: "CR and SW: cut, as the rule says ... TKO: rule A.
If the filing shows one TKO share per WWE share, not a cut; cite it ... For
International Speedway and Talen, check that the bars in their member months
are the member's own, against a filing of the time (levels only) ... The
names after they left the index: cut as the rule says."). It GATHERS passages
for the lead to read. It rules nothing: each ruling is written by hand, with
the filing's number and the sentence. Written and committed before it is run.

WHAT IS READ, and for what:
  THE DAY OF A PASS (the sharper cut the registered rule speaks of: "SEC's
  copies are weeks apart"). The current reports (8-K, 8-K12B, 8-K12G3) a
  company filed from 7 days before to 7 days after the day the closes show
  the ticker passed, nearest the day first, at most 4:
    CR    Crane Company (0001944013), the day 4 April 2023
    SW    Smurfit Westrock (0002005951), the day 8 July 2024
    WRK   WestRock (0001732845), the same day: its last own bar is 5 July 2024
  ONE SHARE FOR ONE? (decision A: a join that is not one share for one is a
  cut.) Read from filings ALREADY SAVED, where they are:
    TKO   TKO Group Holdings (0001973266): its first three current reports
    DINO, RCM, AZPN   the notice of succession carried_on.csv names for each
  A PRICE STATED IN A FILING OF THE TIME (a level to hold a close against):
    ISCA  International Speedway (0000051548): its annual reports (10-K)
          filed in 2017, 2018 and 2019, and the first merger proxy
          (DEFM14A) it filed in 2019
    TLN   Talen Energy (0001622536): its annual reports filed in 2016 and
          2017, and the first merger proxy it filed in 2016

For each document: how often each PLAIN WORD occurs, as a check on the
patterns; the sentences each pattern finds; and, for a price, the text around
each "High ... Low" table and each "closing price", because a table is not a
sentence.

THE CALL COUNT. --count-only walks the same saved files the fetch looks for
(successor_filings.on_disk; joins_filings.index_of, all_filings and
filing_text keep the same folders and names) and makes no call. A real run
counts first, fetches, and says so loudly if the calls it made are not the
calls it counted.

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.
    --lists        fetch only the filing lists that are not saved, then stop
    (nothing)      read the documents

SEC: 0.11 s apart (the engine's own throttle), one script at a time. Filings
only. No price file is opened, no return, no score.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/identity_filings.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import successor_filings as succession  # noqa: E402  (starts on the scratch database and reads the one identity line)

import csv  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
from datetime import date, timedelta  # noqa: E402

from research.lab import engine_pin, paths, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

joins = succession.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "identity_filings.json"
CURRENT = ("8-K", "8-K12B", "8-K12G3")
AROUND_DAYS, MOST_AROUND, FIRST_REPORTS = 7, 4, 3
PASSES = [("CR", "0001944013", "2023-04-04"), ("SW", "0002005951", "2024-07-08"), ("WRK", "0001732845", "2024-07-08")]
FIRST_CURRENT = [("TKO", "0001973266")]
NOTICES = ("DINO", "RCM", "AZPN")                       # the notice of succession carried_on.csv names
PRICES = [("ISCA", "0000051548", ("2017", "2018", "2019"), "2019"), ("TLN", "0001622536", ("2016", "2017"), "2016")]
PLAIN_WORDS = ("regular-way", "began trading", "ticker", "symbol", "one share", "converted into", "exchange ratio", "closing price",
               "high", "low", "delist")
SAYS = {
    "trading": re.compile(r"regular[- ]way|beg[ai]n(?:s)? trading|commenced? trading|trading under|under the (?:ticker )?symbol|"
                          r"ticker symbol|ceased? (?:to )?trad|suspend\w* trading|delist|last day of trading|removed from listing",
                          re.IGNORECASE),
    "shares": re.compile(r"one[- ]for[- ]one|converted into|right to receive|exchanged for|for each share|exchange ratio|"
                         r"same number of shares|share[- ]for[- ]share|\b\d\.\d{2,5} (?:of a )?(?:share|ordinary)", re.IGNORECASE),
    "price": re.compile(r"closing (?:sales? )?price|last reported sales? price|aggregate market value|per share in cash", re.IGNORECASE),
}
TABLE = re.compile(r"\bHigh\b.{0,40}\bLow\b|closing (?:sales? )?price", re.IGNORECASE)
MOST_SENTENCES, MOST_WINDOWS, WINDOW = 14, 8, 1400


def saved_path(cik: str, filing: dict) -> Path:
    return paths.raw("edgar_phase1", "filings_read") / f"CIK{cik}_{filing['accession']}_{filing['document'].replace('/', '_')}"


def the_notices() -> list[tuple[str, str, str]]:
    with open(HERE / "carried_on.csv", encoding="utf-8", newline="") as handle:
        rows = {row["key"]: row for row in csv.DictReader(handle)}
    return [(key, rows[key]["new_cik"], rows[key]["accession"]) for key in NOTICES]


def the_reads() -> list[dict]:
    """Every read, as {"key", "company", "for", "pick"}; pick(filings) gives the documents."""
    out = []
    for key, cik, day in PASSES:
        the_day = date.fromisoformat(day)
        lo, hi = (the_day - timedelta(days=AROUND_DAYS)).isoformat(), (the_day + timedelta(days=AROUND_DAYS)).isoformat()

        def around(filings, lo=lo, hi=hi, the_day=the_day):
            found = [f for f in filings if f["form"] in CURRENT and lo <= f["filed"] <= hi and f["document"]]
            return sorted(found, key=lambda f: (abs((date.fromisoformat(f["filed"]) - the_day).days), f["accession"]))[:MOST_AROUND]
        out.append({"key": key, "company": cik, "for": f"the day of the pass ({day})", "pick": around})
    for key, cik in FIRST_CURRENT:
        out.append({"key": key, "company": cik, "for": "one share for one?",
                    "pick": lambda filings: sorted((f for f in filings if f["form"] in CURRENT and f["document"]),
                                                   key=lambda f: (f["filed"], f["accession"]))[:FIRST_REPORTS]})
    for key, cik, accession in the_notices():
        out.append({"key": key, "company": cik, "for": "one share for one?",
                    "pick": lambda filings, accession=accession: [f for f in filings if f["accession"] == accession and f["document"]]})
    for key, cik, years, proxy_year in PRICES:
        def priced(filings, years=years, proxy_year=proxy_year):
            annual = sorted((f for f in filings if f["form"] == "10-K" and f["filed"][:4] in years and f["document"]),
                            key=lambda f: (f["filed"], f["accession"]))
            proxy = sorted((f for f in filings if f["form"] == "DEFM14A" and f["filed"][:4] == proxy_year and f["document"]),
                           key=lambda f: (f["filed"], f["accession"]))[:1]
            return annual + proxy
        out.append({"key": key, "company": cik, "for": "a price stated in a filing of the time", "pick": priced})
    return out


def passages(text: str) -> dict:
    flat = " ".join(text.split())
    low = flat.lower()
    found = {kind: [] for kind in SAYS}
    for part in re.split(r"(?<=[.;])\s+(?=[A-Z(])", flat):
        if len(part) < 40:
            continue
        for kind, pattern in SAYS.items():
            if pattern.search(part) and part[:200] not in [f[:200] for f in found[kind]]:
                found[kind].append(part[:600])
    windows, last = [], -WINDOW
    for match in TABLE.finditer(flat):
        if match.start() - last >= WINDOW and len(windows) < MOST_WINDOWS:
            windows.append(flat[max(0, match.start() - 200):match.start() + WINDOW])
            last = match.start()
    return {"chars": len(flat), "plain_words": {word: low.count(word) for word in PLAIN_WORDS},
            "sentences_found": {kind: len(parts) for kind, parts in found.items()},
            "sentences": {kind: parts[:MOST_SENTENCES] for kind, parts in found.items()}, "price_windows": windows}


def counted(reads: list[dict]) -> dict:
    """What a run would fetch, from the saved files alone. No call."""
    out = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0, "older_lists_not_known_for": [], "documents": []}
    lists_counted: set[str] = set()
    for read in reads:
        cik = read["company"]
        index, filings, lists_not_saved = succession.on_disk(cik)
        if not index:
            if cik not in lists_counted:
                out["filing_indexes"] += 1
                out["older_lists_not_known_for"].append(cik)
            lists_counted.add(cik)
            continue
        if cik not in lists_counted:
            out["older_filing_lists"] += lists_not_saved
        lists_counted.add(cik)
        for filing in read["pick"](filings):
            is_saved = saved_path(cik, filing).is_file()
            out["filings"] += not is_saved
            out["documents"].append({"key": read["key"], "company": cik, "for": read["for"], "form": filing["form"], "filed": filing["filed"],
                                     "accession": filing["accession"], "saved": is_saved,
                                     "chosen_from_lists_that_are_all_saved": lists_not_saved == 0})
    out["exact"] = not out["older_lists_not_known_for"] and all(d["chosen_from_lists_that_are_all_saved"] for d in out["documents"])
    return out


def main(argv: list[str]) -> int:
    count_only, lists_only = "--count-only" in argv, "--lists" in argv
    reads = the_reads()
    before = counted(reads)
    summary = {k: before[k] for k in ("filing_indexes", "older_filing_lists", "filings", "exact")}
    if count_only:
        print(f"DRY RUN, no call made. A run would fetch: {json.dumps(summary)}")
        if not before["exact"]:
            print("NOT EXACT: a filing list is not saved, so the documents cannot be chosen yet. Fetch the lists (--lists) and count again.")
        for document in before["documents"]:
            print(f"   {document['key']:5s} {document['form']:8s} filed {document['filed']} {document['accession']} saved: {document['saved']} | {document['for']}")
        guard.assert_scratch(paths.scratch_db())
        return 0

    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    plan = []
    for read in reads:
        index = joins.index_of(read["company"], calls)
        filings = joins.all_filings(index, calls)
        plan.append((read, index, read["pick"](filings)))
    if lists_only:
        succession.record_what_was_saved(calls)
        print(f"FILING LISTS FETCHED: {calls} (counted beforehand: indexes {before['filing_indexes']}, older lists {before['older_filing_lists']})")
        guard.assert_scratch(paths.scratch_db())
        return 0
    if not before["exact"]:
        raise SystemExit("the count is not exact: a filing list is not saved. Run --lists, then --count-only, then this.")

    rows = []
    for read, index, documents in plan:
        got = []
        for filing in documents:
            text = joins.filing_text(read["company"], filing, calls)
            got.append({"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"], "items": filing.get("items"),
                        **passages(text)})
        rows.append({"key": read["key"], "company": read["company"], "company_name": index.get("name"), "for": read["for"], "documents": got})
    succession.record_what_was_saved(calls)
    as_counted = all(calls[k] == before[k] for k in calls)
    results.write_new(OUT, {"run": engine_pin.stamp(), "what_this_is": "passages gathered for the lead to read; nothing is decided here",
                            "sec_calls_counted_beforehand": summary, "sec_calls_made": calls, "calls_made_are_the_calls_counted": as_counted,
                            "rows": rows})
    guard.assert_scratch(paths.scratch_db())
    print(f"SEC calls made: {calls} | counted beforehand: {summary} | THE SAME: {as_counted}")
    if not as_counted:
        print("WENT WRONG: THE CALLS MADE ARE NOT THE CALLS COUNTED. Say so to the owner.")
    for row in rows:
        for document in row["documents"]:
            print(f"   {row['key']:5s} {document['form']:8s} {document['filed']} {document['accession']} | chars {document['chars']} | "
                  f"sentences {document['sentences_found']} | windows {len(document['price_windows'])}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
