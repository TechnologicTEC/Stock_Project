"""The seven succession cases not shown: the FIRST ANNUAL REPORT after each
change, read for its accounting-acquirer statement (the owner, 5 Dec 2026: "read
the first annual report after each change for its accounting-acquirer
statement and carry on where it names the earlier company. Cite each.").

The seven (carried_on.csv): BlackRock, Disney, Cigna, HF Sinclair, Viper, R1
RCM, QuidelOrtho. For three of them the first annual report after the change
was already among the three documents read on 5 Dec (BlackRock, Cigna, Viper)
and is read again here from the saved file; four are new.

THIS SCRIPT GATHERS. For each name it reads the new number's first annual
report (form 10-K) filed on or after its notice of succession and prints every
passage that speaks of an accounting acquirer, an acquirer or predecessor for
accounting, or whose historical financial statements the company's are. The
whole text is searched, not sentence by sentence. The lead reads them and
writes each ruling, with the filing, in carried_on.csv: carried on only where
the report NAMES THE EARLIER COMPANY as the accounting acquirer (or says its
financial statements are the company's own history).

SEC calls: one annual report for each name not yet saved. A dry run makes no
call. No price, score or return.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/accounting_acquirer_annual.py [--count-only]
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
OUT = HERE / "results" / "accounting_acquirer_annual.json"
SEVEN = ("BLK", "DIS", "CI", "DINO", "VNOM", "RCM", "QDEL")
SAYS = re.compile(r"accounting acquirer|acquirer for accounting|accounting predecessor|predecessor for accounting|"
                  r"for accounting purposes[^.]{0,80}acquir|acquir[^.]{0,80}for accounting purposes|"
                  r"historical (?:consolidated )?financial statements of|considered (?:to be )?the (?:accounting )?predecessor|"
                  r"is the predecessor|as the predecessor", re.IGNORECASE)


def main(argv: list[str]) -> int:
    count_only = "--count-only" in argv
    rows_in = [row for row in cover.rows_of(HERE / "carried_on.csv") if row["key"] in SEVEN]
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    to_fetch, rows = 0, []
    for row in rows_in:
        cik = row["new_cik"]
        index, filings, _ = succession.on_disk(cik)
        annual = sorted((f for f in filings if f["form"] == "10-K" and f["filed"] >= row["filed"]), key=lambda f: f["filed"])
        item = {"key": row["key"], "new": cik, "new_name": index.get("name"), "notice_filed": row["filed"],
                "annual_report": f"10-K {annual[0]['filed']} {annual[0]['accession']}" if annual else None, "passages": []}
        if annual:
            filing = annual[0]
            saved = paths.raw("edgar_phase1", "filings_read") / f"CIK{cik}_{filing['accession']}_{filing['document'].replace('/', '_')}"
            if count_only:
                to_fetch += not saved.is_file()
            else:
                text = " ".join(joins.filing_text(cik, filing, calls).split())
                item["chars"] = len(text)
                for match in SAYS.finditer(text):
                    passage = text[max(0, match.start() - 260):match.end() + 260]
                    if passage[:80] not in [p[:80] for p in item["passages"]]:
                        item["passages"].append(passage)
        rows.append(item)

    if count_only:
        print(f"DRY RUN, no call made. names: {len(rows)} | annual reports to fetch: {to_fetch}")
        for item in rows:
            print(f"   {item['key']:5s} {item['new']} {str(item['new_name'])[:28]:28s} notice {item['notice_filed']} | {item['annual_report']}")
        guard.assert_scratch(paths.scratch_db())
        return 0

    succession.record_what_was_saved(calls)
    results.write_new(OUT, {"run": engine_pin.stamp(), "what_this_is": "passages gathered for the lead to read; nothing is decided here",
                            "sec_calls": calls, "rows": rows})
    guard.assert_scratch(paths.scratch_db())
    print(f"names: {len(rows)} | SEC calls: {calls} | wrote {OUT.name}")
    for item in rows:
        print(f"\n{item['key']} {item['new_name']} | {item['annual_report']} | {item.get('chars')} characters | passages: {len(item['passages'])}")
        for passage in item["passages"][:4]:
            print("   ...", passage.encode("ascii", "replace").decode()[:560])
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
