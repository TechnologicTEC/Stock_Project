"""Who was the accounting acquirer at each of the ten changes of number that
were left for the owner? (the owner, 5 Dec 2026: "carry the earlier company's filings
across only if the new company's filing shows the earlier company as the
accounting acquirer. Cite the filing for each, Linde included.")

The ten (carried_on.csv, ruling "for the owner"): the new company is the successor
issuer, and the same step also brought in another company. Whose history the
new company's accounts continue is what "accounting acquirer" says: the
acquirer's books carry on and the other company is added from the day of the
deal. So where the EARLIER company is the accounting acquirer, its filings are
the new company's own history.

THIS SCRIPT GATHERS. NOTHING IS DECIDED HERE. For each of the ten it reads the
new number's first two annual or quarterly reports filed on or after its
notice of succession, and the notice itself (already saved), and prints the
sentences that speak of an accounting acquirer, an accounting predecessor, or
who is treated as the acquirer. The lead then reads them and writes each
ruling, with the filing it rests on, in carried_on.csv:
  carried on      a filing of the new company says the earlier company is the
                  accounting acquirer (or its accounting predecessor)
  not carried on  it says another company is, or says it was accounted for as
                  something else
  not shown       no filing read says who the accounting acquirer is: not
                  carried on, and listed for the owner as not shown

SEC calls: at most two reports for each name, each saved once under
research/data/raw/edgar_phase1/filings_read/, 0.11 s apart. A dry run makes
no call (it cannot: research.lab.pull.no_network). No price, score or return.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/accounting_acquirer.py [--count-only]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import successor_filings as succession  # noqa: E402  (starts on the scratch database and reads the one identity line)

import re  # noqa: E402

from research.lab import engine_pin, paths, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

joins, cover = succession.joins, succession.cover
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "accounting_acquirer.json"
REPORTS = ("10-K", "10-Q", "10-K/A", "10-Q/A")
MOST_REPORTS = 2
FIRST = re.compile(r"accounting acquirer|acquirer for accounting|accounting acquiree|accounting predecessor|"
                   r"predecessor for accounting|predecessor (?:registrant|issuer|entity)|acquirer for financial reporting", re.IGNORECASE)
SECOND = re.compile(r"(?:deemed|treated|identified|determined)[^.]{0,60}(?:the )?acquir(?:er|ing)|acquisition method|"
                    r"reverse (?:merger|acquisition)|common control|successor (?:issuer|registrant) to", re.IGNORECASE)


def said(text: str) -> dict:
    out = {"accounting_acquirer": [], "how_it_was_accounted_for": []}
    for part in re.split(r"(?<=[.;])\s+(?=[A-Z(])", text):
        part = " ".join(part.split())
        if not 40 <= len(part) <= 900:
            continue
        kind = "accounting_acquirer" if FIRST.search(part) else "how_it_was_accounted_for" if SECOND.search(part) else None
        if kind and part[:160] not in [s[:160] for s in out[kind]]:
            out[kind].append(part[:420])
    return {kind: sorted(found, key=len)[:8] for kind, found in out.items()}


def main(argv: list[str]) -> int:
    count_only = "--count-only" in argv
    ten = [row for row in cover.rows_of(HERE / "carried_on.csv") if row["ruling"] == "for the owner"]
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    to_read = not_saved = 0
    rows = []
    for row in ten:
        cik = row["new_cik"]
        if count_only:
            index, filings, missing = succession.on_disk(cik)
            not_saved += missing
        else:
            index = joins.index_of(cik, calls)
            filings = joins.all_filings(index, calls)
        filings = sorted(filings, key=lambda f: (f["filed"], f["accession"]))
        notice = [f for f in filings if f["accession"] == row["accession"]]
        reports = [f for f in filings if f["form"] in REPORTS and f["filed"] >= row["filed"]][:MOST_REPORTS]
        item = {"key": row["key"], "earlier": row["earlier_cik"], "new": cik, "new_name": index.get("name"),
                "notice": f"{row['form']} {row['filed']} {row['accession']}",
                "reports": [f"{f['form']} {f['filed']} {f['accession']}" for f in reports], "documents": []}
        for filing in notice + reports:
            saved = paths.raw("edgar_phase1", "filings_read") / f"CIK{cik}_{filing['accession']}_{filing['document'].replace('/', '_')}"
            if count_only:
                to_read += not saved.is_file()
                continue
            text = joins.filing_text(cik, filing, calls)
            item["documents"].append({"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"],
                                      "chars": len(text), "said": said(text)})
        rows.append(item)

    if count_only:
        print(f"DRY RUN, no call made. names: {len(rows)} | documents to fetch: {to_read} | filing indexes and older filing "
              f"lists not yet saved: {not_saved}")
        for item in rows:
            print(f"   {item['key']:6s} {item['new']} {str(item['new_name'])[:30]:30s} | notice {item['notice'][:20]} | reports {item['reports']}")
        guard.assert_scratch(paths.scratch_db())
        return 0

    succession.record_what_was_saved(calls)
    out = {"run": engine_pin.stamp(), "what_this_is": "sentences gathered for the lead to read; nothing is decided here",
           "names": len(rows), "sec_calls": calls, "rows": rows}
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())
    print(f"names: {len(rows)} | SEC calls: {calls} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
