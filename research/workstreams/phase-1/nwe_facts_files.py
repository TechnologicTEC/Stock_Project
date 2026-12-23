"""The filings (XBRL company facts) of NWE's two companies, fetched and saved
once. (the owner, 8 Dec 2026: "NWE: 0000073088 to 1 October 2023, 0001993004 from
2 October 2023, provided the filing shows a one-for-one share exchange; cite
that sentence. Then the 2 SEC calls, and put all three into the lab's table,
recorded under WS00-H2016 first with what it touches.") Written and committed
before it is run.

THE PROVISO WAS READ FIRST, with no call, in the successor's annual report
already saved (0001993004-24-000006, filed 15 February 2024): "In this
reorganization, shareholders of NW Corp (the predecessor publicly held parent
company) became shareholders of NorthWestern Energy Group, maintaining the
same number of shares and ownership percentage as held in NW Corp immediately
prior to the reorganization." The same number of shares for every holder is
one new share for each old share.

WHAT IS FETCHED: the company facts file of 0000073088 (NorthWestern Corp) and
of 0001993004 (NorthWestern Energy Group, Inc.), each only if it is not
saved. BKH's (0001130464) was saved on 8 Dec. SEC only, through the engine's
own client (0.11 s apart, declared identity). No price, score or return is
read. Nothing is put into any table here.

    --count-only   a dry run: what is saved, what a run would fetch. NO CALL.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/nwe_facts_files.py [--count-only]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import predecessors as pred  # noqa: E402  (starts on the scratch database and reads the one identity line)

from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import edgar_raw, guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "nwe_facts_files.json"
NUMBERS = {"0000073088": "NorthWestern Corp, NWE to 1 October 2023", "0001993004": "NorthWestern Energy Group, Inc., NWE from 2 October 2023",
           "0001130464": "Black Hills Corp /SD/ (now Bright Horizon Energy Corp), BKH"}


def held(cik: str) -> bool:
    return any((paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz").is_file() for folder in ("edgar", "edgar_phase1"))


def main(argv: list[str]) -> int:
    count_only = "--count-only" in argv
    facts_folder = paths.raw("edgar_phase1", "companyfacts")
    to_fetch = [cik for cik in NUMBERS if not held(cik)]
    print(f"facts files saved: {[cik for cik in NUMBERS if held(cik)]} | to fetch: {to_fetch}")
    if count_only:
        print(f"DRY RUN, no call made. SEC calls a run would make: {len(to_fetch)}. 0.11 s apart.")
        guard.assert_scratch(paths.scratch_db())
        return 0
    calls, errors = 0, {}
    for cik in to_fetch:
        facts_folder.mkdir(parents=True, exist_ok=True)
        calls += 1
        try:
            edgar_raw.companyfacts_path(cik, facts_folder)
        except Exception as exc:  # noqa: BLE001 - named in the result
            errors[cik] = f"{type(exc).__name__}: {str(exc)[:140]}"
    if calls:
        pred.record(facts_folder, "companyfacts", "SEC EDGAR XBRL company facts (data.sec.gov/api/xbrl/companyfacts), by research/workstreams/phase-1",
                    "GET data.sec.gov/api/xbrl/companyfacts/<file>", "*.json.gz")
    each = {}
    for cik, what in NUMBERS.items():
        row = {"what": what, "saved": held(cik)}
        if row["saved"]:
            path = next(paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz" for folder in ("edgar", "edgar_phase1")
                        if (paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz").is_file())
            facts = edgar_raw.read_json(path)
            filed = sorted({item.get("filed") for taxonomy in facts.get("facts", {}).values() for tag in taxonomy.values()
                            for unit in tag.get("units", {}).values() for item in unit if item.get("filed")})
            row.update({"name_in_the_file": facts.get("entityName"), "tags": sum(len(taxonomy) for taxonomy in facts.get("facts", {}).values()),
                        "first_filed": filed[0] if filed else None, "last_filed": filed[-1] if filed else None})
        each[cik] = row
        print(f"   {cik} {what}: {row}")
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "the company facts files of NWE's two companies, saved; BKH's beside them; nothing is put into a table here",
                            "sec_calls_this_run": calls, "errors": errors, "each": each}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"SEC calls made: {calls} | errors: {errors} | wrote {OUT.name}")
    return 0 if not errors else 2


if __name__ == "__main__":
    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
