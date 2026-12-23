"""The distribution rate of TT's and HSIC's spin-offs, looked for in THE
COMPLETION 8-K AND THE REGISTRATION FILING. (the owner, 8 Dec 2026: "TT and HSIC:
read the completion 8-K and the registration filing, calls counted first. If
there is still no rate, leave them as they are, listed.") It GATHERS passages
for the lead to read and rules nothing. Written and committed before it is
run.

WHY. No filing read so far states
  HSIC  8 February 2019   how many Covetrus shares a Henry Schein share
                          received
  TT    2 March 2020      how many shares of the Industrial business a Trane
                          share received (0.8824 Ingersoll Rand shares for
                          each share of that business is cited)
Without a cited rate there is no factor, and a rate is never typed from
memory.

WHAT IS READ, each named by its filing number and taken from the company's
own SAVED filing list (a number that is not on the list is an error):
  THE COMPLETION 8-Ks (the reports of the completed distribution, item 2.01)
    Henry Schein   0001193125-19-032454, filed 8 February 2019
    Covetrus       0001193125-19-030866, filed 7 February 2019
    Trane          0001466258-20-000089, filed 5 March 2020
    Ingersoll Rand 0001140361-20-004816, filed 4 March 2020
  THE REGISTRATION FILINGS (the prospectus of the registration statement on
  Form S-4 under which the new shares were issued, form 424B3)
    Covetrus       0001193125-19-030715, filed 7 February 2019
    Ingersoll Rand 0001140361-20-000992, filed 16 January 2020 (then Gardner
                   Denver Holdings)
For each document: how often "for each" and "for every" occur, as a check on
the pattern, and the passages that give shares of one company for each or
every share of another, a ratio, or a pro rata distribution, and that name
one of the companies.

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.
                   The count is made with the path the fetch itself uses
                   (joins_filings.filing_text saves a document under
                   split_list_filings.saved_path and fetches it only if it
                   is not there).

SEC: 0.11 s apart, one script at a time. Filings only. No price, no return.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/spin_off_rates_registration.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import split_list_filings as lists  # noqa: E402  (starts on the scratch database and reads the one identity line; saved_path)

import re  # noqa: E402

from research.lab import engine_pin, paths, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

succession, joins = lists.succession, lists.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "spin_off_rates_registration.json"
# (key, day, what it is, the filer's company number, the filing's number)
DOCUMENTS = (
    ("HSIC", "2019-02-08", "the completion 8-K of the parent", "0001000228", "0001193125-19-032454"),
    ("HSIC", "2019-02-08", "the completion 8-K of the company handed out", "0001752836", "0001193125-19-030866"),
    ("HSIC", "2019-02-08", "the registration filing (the prospectus of the Form S-4)", "0001752836", "0001193125-19-030715"),
    ("TT", "2020-03-02", "the completion 8-K of the parent", "0001466258", "0001466258-20-000089"),
    ("TT", "2020-03-02", "the completion 8-K of the acquirer", "0001699150", "0001140361-20-004816"),
    ("TT", "2020-03-02", "the registration filing (the prospectus of the Form S-4)", "0001699150", "0001140361-20-000992"),
)
SAYS = re.compile(r"[^.]{0,320}(?:\bfor (?:each|every)\b|distribution ratio|exchange ratio|pro rata|per share of|in respect of each)[^.]{0,320}",
                  re.IGNORECASE)
WORDS = ("Henry Schein", "Covetrus", "Spinco", "Ingersoll", "Gardner Denver", "Trane")
NUMBER = re.compile(r"\d\.\d{2,}|\b(?:one|two|three|four|five|six|seven|eight|nine|ten)\b", re.IGNORECASE)
MOST = 30


def passages(text: str) -> dict:
    flat = " ".join(text.split())
    low = flat.lower()
    found = []
    for match in SAYS.finditer(flat):
        passage = match.group(0).strip()
        if any(word in passage for word in WORDS) and NUMBER.search(passage) and "share" in passage.lower() \
                and passage[:80] not in [p[:80] for p in found]:
            found.append(passage[:700])
    return {"chars": len(flat), "the_words_for_each_or_for_every_occur": low.count("for each") + low.count("for every"),
            "the_words_pro_rata_occur": low.count("pro rata"), "passages_found": len(found), "passages": found[:MOST]}


def main(argv: list[str]) -> int:
    count_only = "--count-only" in argv
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    plan, lists_not_saved = [], 0
    for key, day, what, cik, accession in DOCUMENTS:
        if count_only:
            index, filings, not_saved = succession.on_disk(cik)
            lists_not_saved += not_saved
        else:
            index = joins.index_of(cik, calls)
            filings = joins.all_filings(index, calls)
        mine = [filing for filing in filings if filing["accession"] == accession]
        if len(mine) != 1 or not mine[0]["document"]:
            print(f"STOP: {accession} is not one filing with a document on the saved filing list of {cik}. Nothing is read.")
            return 2
        plan.append({"key": key, "day": day, "what": what, "company": cik, "company_name": index.get("name") if index else None,
                     "filing": mine[0], "saved": lists.saved_path(cik, mine[0]).is_file()})
    for item in plan:
        filing = item["filing"]
        print(f"   {item['key']:5s} {item['what']:58s} {item['company_name']}: {filing['form']} filed {filing['filed']} {filing['accession']} "
              f"{filing['document']} | {'saved' if item['saved'] else 'TO FETCH'}")
    if count_only:
        print(f"DRY RUN, no call made. SEC calls a run would make: filing lists {lists_not_saved}; documents {sum(not item['saved'] for item in plan)} "
              f"(of {len(plan)}; the rest are saved). 0.11 s apart.")
        guard.assert_scratch(paths.scratch_db())
        return 0
    rows = []
    for item in plan:
        filing = item["filing"]
        text = joins.filing_text(item["company"], filing, calls)
        rows.append({**{k: item[k] for k in ("key", "day", "what", "company", "company_name")},
                     "document": {"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"], "name": filing["document"],
                                  **passages(text)}})
    succession.record_what_was_saved(calls)
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "passages gathered for the lead to read; nothing is decided here", "sec_calls": calls, "rows": rows})
    guard.assert_scratch(paths.scratch_db())
    print(f"SEC calls: {calls} | wrote {OUT.name}")
    for row in rows:
        document = row["document"]
        print(f"{row['key']} {row['what']}: {document['form']} {document['filed']} {document['accession']} | chars {document['chars']} | "
              f"'for each' or 'for every' {document['the_words_for_each_or_for_every_occur']} times, 'pro rata' {document['the_words_pro_rata_occur']} | "
              f"passages {document['passages_found']}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
