"""What the five unchecked jumps are, read in the companies' own filings (the owner,
7 Dec 2026: "The five unchecked jumps: read their filings (count the SEC calls
with the function that fetches, first). A split scales the count from its
date. A merger or share issue scales nothing, and the count steps up on the
deal date."). It GATHERS passages for the lead to read. It rules nothing:
each ruling is written by hand, with the filing's number and the sentence.
Written and committed before it is run.

THE JUMPS: the five member-time jumps of the opposite fault that Silgan's
level check could not reach (results/missing_split_level_check.json, the rows
whose window the price files do not cover): Global Payments, Edwards
Lifesciences, Coty, Ross Stores, Envision Healthcare. Each is a share count
that about doubles between two counts, with no event in the split lists.

WHAT IS READ for each jump, from the company the counts belong to:
  (a) the annual or quarterly report (10-K, 10-Q) the LATER count was filed
      in: the first one that company filed on the later count's filing day;
  (b) the first annual report (10-K) filed on or after the day the later count
      describes, where that is another document: an annual report always has
      a note on the shares.
For each document: how often each PLAIN WORD occurs, as a check on the
pattern, and the sentences the pattern finds, those that speak of a split
first.

THE CALL COUNT. --count-only walks the same saved files the fetch looks for
(successor_filings.on_disk, the same folders and names as joins_filings
.index_of, all_filings and filing_text) and makes no call. Where a company's
filing index is not saved, how many older lists it has is not known until it
is fetched: then --lists first, and the count again. A real run counts first,
fetches, and says so loudly if the calls it made are not the calls it
counted.

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.
    --lists        fetch only the filing lists that are not saved, then stop
    (nothing)      read the documents

SEC: 0.11 s apart (the engine's own throttle), one script at a time. Filings
only. No price, no return, no score.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/unchecked_jumps_filings.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import successor_filings as succession  # noqa: E402  (starts on the scratch database and reads the one identity line)

import json  # noqa: E402
import re  # noqa: E402

from research.lab import engine_pin, paths, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

joins = succession.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "unchecked_jumps_filings.json"
JUMPS = HERE / "results" / "missing_split_level_check.json"
PERIODIC = ("10-K", "10-Q", "10-KT", "10-QT")
ANNUAL = ("10-K", "10-KT")
PLAIN_WORDS = ("split", "two-for-one", "2-for-1", "stock dividend", "merger", "issued", "exchange ratio", "converted into")
SAYS = re.compile(
    r"stock split|share split|two-for-one|2-for-1|for-one|reverse split|stock dividend|exchange ratio|converted into|"
    r"right to receive|shares of (?:the company's |our |its )?(?:class a )?common stock (?:were |was )?issued|"
    r"issued (?:approximately )?[\d.,]+ (?:million )?shares|issuance of (?:approximately )?[\d.,]+ (?:million )?shares|"
    r"completed the (?:merger|acquisition)|consummat", re.IGNORECASE)
MOST_SENTENCES = 30


def saved_path(cik: str, filing: dict) -> Path:
    return paths.raw("edgar_phase1", "filings_read") / f"CIK{cik}_{filing['accession']}_{filing['document'].replace('/', '_')}"


def the_jumps() -> list[dict]:
    rows = [row for row in json.loads(JUMPS.read_text(encoding="utf-8"))["each"] if not row["the_price_files_cover_the_window"]]
    if len(rows) != 5:
        raise SystemExit(f"expected the five jumps the level check could not reach; found {len(rows)}")
    return rows


def wanted(filings: list[dict], jump: dict) -> list[dict]:
    """(a) and (b) of the docstring, in that order, each document once."""
    later = jump["after"]
    in_ = sorted((f for f in filings if f["form"] in PERIODIC and f["filed"] == later["filed"] and f["document"]),
                 key=lambda f: f["accession"])
    annual = sorted((f for f in filings if f["form"] in ANNUAL and f["filed"] >= later["on"] and f["document"]),
                    key=lambda f: (f["filed"], f["accession"]))
    out = in_[:1]
    if annual and annual[0]["accession"] not in {f["accession"] for f in out}:
        out.append(annual[0])
    return out


def passages(text: str) -> dict:
    flat = " ".join(text.split())
    low = flat.lower()
    found = []
    for part in re.split(r"(?<=[.;])\s+(?=[A-Z(])", flat):
        if SAYS.search(part) and len(part) >= 40 and part[:200] not in [f[:200] for f in found]:
            found.append(part[:700])
    found.sort(key=lambda part: "split" not in part.lower())             # the ones that speak of a split first; the rest in order
    return {"chars": len(flat), "plain_words": {word: low.count(word) for word in PLAIN_WORDS},
            "sentences_found": len(found), "sentences": found[:MOST_SENTENCES]}


def counted(jumps: list[dict]) -> dict:
    """What a run would fetch, from the saved files alone. No call."""
    out = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0, "older_lists_not_known_for": [], "documents": []}
    for jump in jumps:
        cik = jump["company"]
        index, filings, lists_not_saved = succession.on_disk(cik)
        if not index:
            out["filing_indexes"] += 1
            out["older_lists_not_known_for"].append(cik)
            continue
        out["older_filing_lists"] += lists_not_saved
        for filing in wanted(filings, jump):
            is_saved = saved_path(cik, filing).is_file()
            out["filings"] += not is_saved
            out["documents"].append({"keys": jump["keys"], "company": cik, "form": filing["form"], "filed": filing["filed"],
                                     "accession": filing["accession"], "saved": is_saved,
                                     "chosen_from_lists_that_are_all_saved": lists_not_saved == 0})
    out["exact"] = not out["older_lists_not_known_for"] and all(d["chosen_from_lists_that_are_all_saved"] for d in out["documents"])
    return out


def main(argv: list[str]) -> int:
    count_only, lists_only = "--count-only" in argv, "--lists" in argv
    jumps = the_jumps()
    before = counted(jumps)
    summary = {k: before[k] for k in ("filing_indexes", "older_filing_lists", "filings", "exact")}
    if count_only:
        print(f"DRY RUN, no call made. A run would fetch: {json.dumps(summary)}")
        if not before["exact"]:
            print("NOT EXACT: a filing list is not saved, so the documents cannot be chosen yet. Fetch the lists (--lists) and count again.")
        for document in before["documents"]:
            print(f"   {document['keys']} {document['form']} filed {document['filed']} {document['accession']} saved: {document['saved']}")
        guard.assert_scratch(paths.scratch_db())
        return 0

    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    plan = []
    for jump in jumps:
        index = joins.index_of(jump["company"], calls)
        filings = joins.all_filings(index, calls)
        plan.append((jump, index, wanted(filings, jump)))
    if lists_only:
        succession.record_what_was_saved(calls)
        print(f"FILING LISTS FETCHED: {calls} (counted beforehand: indexes {before['filing_indexes']}, older lists {before['older_filing_lists']})")
        guard.assert_scratch(paths.scratch_db())
        return 0
    if not before["exact"]:
        raise SystemExit("the count is not exact: a filing list is not saved. Run --lists, then --count-only, then this.")

    rows = []
    for jump, index, documents in plan:
        read = []
        for filing in documents:
            text = joins.filing_text(jump["company"], filing, calls)
            read.append({"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"], **passages(text)})
        rows.append({"keys": jump["keys"], "company": jump["company"], "company_name": index.get("name"), "source": jump["source"],
                     "before": jump["before"], "after": jump["after"], "ratio": jump["ratio"], "documents": read})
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
            print(f"   {row['keys']} {document['form']} {document['filed']} {document['accession']} | {document['plain_words']} | sentences {document['sentences_found']}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
