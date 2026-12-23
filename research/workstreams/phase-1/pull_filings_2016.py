"""SEC filings (XBRL company facts) for the new names whose company number was
matched (plan task 2.8; approved by the owner on 4 Dec 2026).

One file per company, saved once under
research/data/raw/edgar_phase1/companyfacts/ and never asked for again, through
the engine's own client (0.11 s between calls, declared identity). Names that
were not matched to exactly one company are not asked for; they are listed in
new_members.csv. Start-up reads the one identity line from the main folder's
.env and nothing else.

Nothing is computed here. No price, score or return is read.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/pull_filings_2016.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import pull  # noqa: E402

pull.start_up_sec()

import csv  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin, paths  # noqa: E402
from research.lab0 import edgar_raw, guard, manifest  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "pull_filings_2016.json"
TABLE = HERE / "new_members.csv"
REPO_RAW = HERE.parents[1] / "data" / "raw"


def main() -> int:
    with open(TABLE, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    matched = [row for row in rows if row["status"] == "matched"]
    folder = paths.raw("edgar_phase1", "companyfacts")
    folder.mkdir(parents=True, exist_ok=True)
    to_fetch = [row for row in matched if not (folder / f"CIK{row['cik']}.json.gz").is_file()]
    print(f"new names: {len(rows)} | matched to one company: {len(matched)} | filings still to fetch: {len(to_fetch)}")

    errors, calls = {}, 0
    for i, row in enumerate(matched, start=1):
        path = folder / f"CIK{row['cik']}.json.gz"
        if path.is_file():
            continue
        calls += 1
        try:
            edgar_raw.companyfacts_path(row["cik"], folder)
        except Exception as exc:  # noqa: BLE001 - named in the report; asked again on the next run
            errors[row["key"]] = f"{type(exc).__name__}: {str(exc)[:140]}"
        if i % 50 == 0:
            print(f"  {i}/{len(matched)} | calls {calls} | errors {len(errors)}", flush=True)

    files = sorted(p.name for p in folder.glob("*.json.gz"))
    made = manifest.record(folder, pulled_at=datetime.now(timezone.utc),
                           source="SEC EDGAR XBRL company facts (data.sec.gov/api/xbrl/companyfacts), by "
                                  "research/workstreams/phase-1/pull_filings_2016.py",
                           entries=[{"file": f, "rows": 1, "query": "GET data.sec.gov/api/xbrl/companyfacts/<file>"}
                                    for f in files])
    home = REPO_RAW / "edgar_phase1" / "companyfacts"
    if home.resolve() != folder.resolve():
        home.mkdir(parents=True, exist_ok=True)
        os.replace(made, home / manifest.MANIFEST)
    size = sum((folder / f).stat().st_size for f in files)
    have = [row["key"] for row in matched if (folder / f"CIK{row['cik']}.json.gz").is_file()]
    out = {"run": engine_pin.stamp(), "new_names": len(rows), "matched": len(matched),
           "with_filings_saved": len(have), "sec_calls": calls, "bytes_saved": size, "errors": errors,
           "not_asked_for": [{"key": row["key"], "status": row["status"]} for row in rows if row["status"] != "matched"]}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())
    print(f"SEC calls: {calls} | filings saved for {len(have)} of {len(matched)} matched names | "
          f"{size / 1024**2:.1f} MB | errors: {len(errors)}")
    for key, why in errors.items():
        print(f"   {key}: {why}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
