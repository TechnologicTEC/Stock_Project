"""Spirit MTA REIT's trading symbol, read in its OWN filings (the owner, 7 Dec
2026: "SMTA: cite the symbol first. Read Spirit MTA REIT's own 10-K or Form
10 for its trading symbol."). It gathers the sentences; the lead reads them.
Written and committed before it is run.

THE COMPANY. SEC's saved name list (research/data/raw/edgar_names/
cik-lookup-data.txt) holds "SPIRIT MTA REIT" under the number 0001722992 and
no other company of that name. It is confirmed here by its own filings: the
number must have filed a Form 10 or an annual report.

WHAT IS READ: its first registration statement on Form 10 (10-12B, or an
amendment) and its first annual report (10-K): every passage that speaks of
a symbol, with the plain word "symbol" counted beside it.

SEC calls, 0.11 s apart: its filing list (1, if not saved), then up to 2
documents.

    --count-only   a dry run: what is saved and what a run would fetch. NO CALL.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/spirit_mta_symbol.py --count-only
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

joins = succession.joins
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "spirit_mta_symbol.json"
CIK = "0001722992"
FORM_10 = {"10-12B", "10-12B/A"}
SAYS = re.compile(r"[^.]{0,220}\bsymbol\b[^.]{0,160}", re.IGNORECASE)


def wanted(filings: list[dict]) -> list[dict]:
    """Its last Form 10 (the one that went effective) and its first annual report."""
    form_10 = sorted((f for f in filings if f["form"] in FORM_10 and f["document"]), key=lambda f: f["filed"])
    annual = sorted((f for f in filings if f["form"] == "10-K" and f["document"]), key=lambda f: f["filed"])
    return form_10[-1:] + annual[:1]


def main(argv: list[str]) -> int:
    calls = {"filing_indexes": 0, "older_filing_lists": 0, "filings": 0}
    if "--count-only" in argv:
        index, filings, lists_not_saved = succession.on_disk(CIK)
        chosen = wanted(filings)
        to_fetch = sum(not (paths.raw("edgar_phase1", "filings_read") / f"CIK{CIK}_{f['accession']}_{f['document'].replace('/', '_')}").is_file()
                       for f in chosen)
        print(f"DRY RUN, no call made. filing lists not saved: {lists_not_saved} | documents chosen from what is saved: {len(chosen)}, to fetch {to_fetch}"
              + ("" if filings else " | the filing list is not saved: it is fetched first (1 call) and then up to 2 documents"))
        guard.assert_scratch(paths.scratch_db())
        return 0

    index = joins.index_of(CIK, calls)
    filings = joins.all_filings(index, calls)
    chosen = wanted(filings)
    forms = sorted({f["form"] for f in filings})
    rows = []
    for filing in chosen:
        text = " ".join(joins.filing_text(CIK, filing, calls).split())
        found = []
        for match in SAYS.finditer(text):
            passage = match.group(0).strip()
            if passage[:80] not in [p[:80] for p in found]:
                found.append(passage[:420])
        rows.append({"form": filing["form"], "filed": filing["filed"], "accession": filing["accession"], "chars": len(text),
                     "the_word_symbol_occurs": text.lower().count("symbol"), "passages": found[:12]})
    succession.record_what_was_saved(calls)
    results.write_new(OUT, {"run": engine_pin.stamp(), "what_this_is": "passages gathered for the lead to read; nothing is decided here",
                            "company": CIK, "name_in_its_filing_list": index.get("name"), "forms_it_filed": forms, "sec_calls": calls,
                            "documents": rows})
    guard.assert_scratch(paths.scratch_db())
    print(f"{CIK} {index.get('name')} | forms it filed: {forms} | SEC calls: {calls}")
    for row in rows:
        print(f"{row['form']} {row['filed']} {row['accession']} | {row['chars']} characters | 'symbol' occurs {row['the_word_symbol_occurs']} times")
        for passage in row["passages"][:6]:
            print("   ...", passage.encode("ascii", "replace").decode()[:400])
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
