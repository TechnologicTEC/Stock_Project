"""What the NEW company's own filing says happened at each change of SEC
company number (the owner, 5 Dec 2026: "carry the earlier company's filings across
only where the new company's filing at the change shows a holding-company
reorganisation: it took over as successor issuer and each old share became one
new share. Never for a merger. Cite the filing for each name it applies to.").

The changes are the rows of predecessors.csv and earlier_numbers.csv: a key
that was one SEC number up to a day and is another after it. Today the lab
uses the new number alone after the change, and a new company's first reports
hold only part of the earlier history.

THIS SCRIPT GATHERS. NOTHING IS DECIDED HERE. For each change it lists the new
number's earliest filings, reads its notices of succession (forms 8-K12B and
8-K12G3: the form a company files when it takes over another's registration)
and, where it filed none, its first three current reports (8-K), and prints
the sentences that speak of a successor issuer, of one share for one, and of
a merger, an exchange ratio or another company combined. The lead then reads
them and writes each ruling, with the filing it rests on, in carried_on.csv:
  carried on      the new company's filing shows BOTH that it is the successor
                  issuer of the earlier company AND that each old share became
                  one new share, and shows no other company combined with it
                  in that step
  not carried on  anything else (a merger, an exchange ratio other than one
                  for one, a spin-off, no notice of succession)
  for the owner        successor issuer and one for one, but the same step also
                  brought in another company: his words do not settle it

SEC calls: a filing index or older filing list not yet saved, and each
document read, saved once under research/data/raw/edgar_phase1/filings_read/.
0.11 s apart. No price, score or return is read.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/successor_filings.py [--count-only]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import joins_filings as joins  # noqa: E402  (starts on the scratch database and reads the one identity line)

import re  # noqa: E402

import share_counts_cover as cover  # noqa: E402
from research.lab import engine_pin, paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "successor_filings.json"
SUCCESSION_FORMS = ("8-K12B", "8-K12B/A", "8-K12G3", "8-K12G3/A")
FIRST_CURRENT_REPORTS = 3
SAYS = {
    "successor": re.compile(r"successor issuer|successor registrant|12g-3|deemed (?:to be )?registered", re.IGNORECASE),
    "one_for_one": re.compile(r"one[- ]for[- ]one|converted into (?:the right to receive )?one |right to receive one |"
                              r"exchanged for one |into one (?:validly issued|fully paid|share|ordinary)|same number of shares|"
                              r"share[- ]for[- ]share", re.IGNORECASE),
    "another_company_or_a_ratio": re.compile(
        r"merger of equals|exchange ratio|business combination|combination with|acquisition of|acquired|"
        r"\b\d\.\d{2,5} (?:of a )?(?:share|ordinary)|spin-?off|distribution of", re.IGNORECASE),
}


def said(text: str) -> dict:
    """{kind: [sentences]} for the three kinds of sentence, shortest first, each cut to 320 characters."""
    out = {kind: [] for kind in SAYS}
    for part in re.split(r"(?<=[.;])\s+(?=[A-Z(])", text):
        part = " ".join(part.split())
        if len(part) < 40:
            continue
        for kind, pattern in SAYS.items():
            if pattern.search(part) and part[:200] not in [s[:200] for s in out[kind]]:
                out[kind].append(part[:320])
    return {kind: sorted(found, key=len) for kind, found in out.items()}


def on_disk(cik: str) -> tuple[dict, list[dict], int]:
    """For a dry run: (the company's saved filing index, the filings its saved lists hold, how many of
    its index and older filing lists are NOT saved and a real run would fetch). Nothing is fetched.
    The first dry run of 5 Dec 2026 used the fetching functions and made six calls."""
    import json

    index = None
    for folder in (paths.raw("edgar", "submissions"), paths.raw("edgar_phase1", "submissions")):
        path = folder / f"CIK{cik}.submissions.json.gz"
        if path.is_file():
            index = joins.edgar_raw.read_json(path)
            break
    if index is None:
        return {}, [], 1
    blocks, not_saved = [index["filings"]["recent"]], 0
    for part in index["filings"].get("files", []):
        path = paths.raw("edgar_phase1", "submissions_older") / part["name"]
        if path.is_file():
            blocks.append(json.loads(path.read_text(encoding="utf-8")))
        else:
            not_saved += 1
    filings = []
    for block in blocks:
        items = block.get("items") or [""] * len(block.get("form", []))
        for form, day, accession, document, item in zip(block.get("form", []), block.get("filingDate", []),
                                                        block.get("accessionNumber", []), block.get("primaryDocument", []), items):
            filings.append({"form": form, "filed": day, "accession": accession, "document": document, "items": item})
    return index, filings, not_saved


def record_what_was_saved(calls: dict) -> None:
    """The saved files into their folders' manifests (the first run of 5 Dec 2026 left this out; it was
    then done by hand with this function, and is part of every run from now on)."""
    import predecessors as pred

    for name, counted, source in (
            ("filings_read", "filings", "SEC EDGAR, single filings read for a fact (research/workstreams/phase-1)"),
            ("submissions", "filing_indexes", "SEC EDGAR, submissions, for the lab's new names (research/workstreams/phase-1)"),
            ("submissions_older", "older_filing_lists", "SEC EDGAR, submissions_older, for the lab's new names (research/workstreams/phase-1)")):
        if calls.get(counted):
            pred.record(paths.raw("edgar_phase1", name), name, source, "GET sec.gov, see the script")


def main(argv: list[str]) -> int:
    count_only = "--count-only" in argv
    today, _ = cover.company_numbers()
    changes, seen = [], set()
    for name in ("predecessors.csv", "earlier_numbers.csv"):
        for row in cover.rows_of(HERE / name):
            new = today.get(row["key"])
            if not row["cik"] or not new or new == row["cik"] or (row["key"], row["cik"]) in seen:
                continue
            seen.add((row["key"], row["cik"]))
            changes.append({"key": row["key"], "earlier": row["cik"], "earlier_name": row["sec_name"], "new": new,
                            "last_day_of_the_earlier": row["last_day"], "from": name})

    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    to_read = lists_not_saved = 0
    for change in changes:
        if count_only:                    # only what is on disk; what is not there is counted, never fetched
            index, filings, not_saved = on_disk(change["new"])
            lists_not_saved += not_saved
        else:
            index = joins.index_of(change["new"], calls)
            filings = joins.all_filings(index, calls)
        change["new_name"] = index.get("name")
        filings = sorted(filings, key=lambda f: (f["filed"], f["accession"]))
        change["first_filings"] = [f"{f['filed']} {f['form']}" for f in filings[:8]]
        notices = [f for f in filings if f["form"] in SUCCESSION_FORMS]
        chosen = notices[:3] or [f for f in filings if f["form"] == "8-K"][:FIRST_CURRENT_REPORTS]
        change["read_because"] = "its notices of succession" if notices else "it filed no notice of succession: its first current reports"
        change["documents"] = []
        for filing in chosen:
            if count_only:
                saved = paths.raw("edgar_phase1", "filings_read") / f"CIK{change['new']}_{filing['accession']}_{filing['document'].replace('/', '_')}"
                to_read += not saved.is_file()
                continue
            text = joins.filing_text(change["new"], filing, calls)
            change["documents"].append({"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"],
                                        "items": filing["items"], "chars": len(text), "said": said(text)})

    if count_only:
        print(f"DRY RUN, no call made. changes of number: {len(changes)} | documents to fetch: {to_read} | filing indexes and "
              f"older filing lists not yet saved: {lists_not_saved} (their filings are not in the count above)")
        for change in changes:
            print(f"   {change['key']:6s} {change['earlier']} -> {change['new']} {str(change['new_name'])[:30]:30s} | {change['read_because'][:36]} | "
                  f"first filings {change['first_filings'][:4]}")
        guard.assert_scratch(paths.scratch_db())
        return 0

    record_what_was_saved(calls)
    out = {"run": engine_pin.stamp(), "what_this_is": "sentences gathered for the lead to read; nothing is decided here",
           "changes": len(changes), "sec_calls": calls, "rows": changes}
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"changes of number: {len(changes)} | SEC calls: {calls}")
    for change in changes:
        print(f"\n{change['key']} {change['earlier']} {str(change['earlier_name'])[:28]} -> {change['new']} {change['new_name']} "
              f"(earlier company's last day {change['last_day_of_the_earlier']}); read: {change['read_because']}")
        for doc in change["documents"]:
            counts = {kind: len(found) for kind, found in doc["said"].items()}
            print(f"   {doc['form']} filed {doc['filed']} {doc['accession']} items {doc['items']} | sentences {counts}")
            for kind in ("successor", "one_for_one", "another_company_or_a_ratio"):
                for sentence in doc["said"][kind][:2]:
                    print(f"      [{kind}] {sentence[:300]}")
    print(f"\nwrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
