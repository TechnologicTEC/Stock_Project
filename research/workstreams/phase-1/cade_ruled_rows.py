"""Adds CADE's 17 days to dividends_of_another_company.csv, from the rows of
results/cade_by_ruling.json (`rows_for_a_table`). (the owner, 12 Dec 2026: "CADE:
rule all 17 days the other company's, by SEC's dated lists: before October
2021 the ticker CADE was Cadence Bancorporation's, so any dividend listed
under CADE before then is not the member's. Cite the lists; record first; no
pull.") Run only AFTER the fix is recorded with what it touches
(research/CHANGELOG.md, 12 Dec 2026, "THE FIX OF CADE's 17 DAYS").

Nothing is measured here: the rows are copied, each with one sentence of why.
The result must hold 17 rows, all CADE's: anything else STOPS the script. A
day already in the table STOPS it too: the rows are added once.

No price is read, no return, no score. No call.

    python research/workstreams/phase-1/cade_ruled_rows.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "cade_by_ruling.json"
TABLE = HERE / "dividends_of_another_company.csv"
EXPECTED = 17
WHY = ("listed under the symbol while another company (Cadence Bancorporation, 0001614184) used the ticker: SEC's dated lists carry "
       "CADE under that number on 11 copies, 3 January to 1 November 2021, and under the member's (0001299939) from 1 December 2021; "
       "the own company lists no dividend that day under its earlier ticker BXS. The owner 12 Dec 2026: 'rule all 17 days the other "
       "company's, by SEC's dated lists' (results/cade_by_ruling.json; {by})")


def main() -> int:
    rows = json.loads(RESULT.read_text(encoding="utf-8"))["rows_for_a_table"]
    with open(TABLE, encoding="utf-8", newline="") as handle:
        there = {(row["key"], row["ex_day"]) for row in csv.DictReader(handle)}
    already = [(row["key"], row["ex_day"]) for row in rows if (row["key"], row["ex_day"]) in there]
    if len(rows) != EXPECTED or {row["key"] for row in rows} != {"CADE"} or already:
        print(f"STOP: the result holds {len(rows)} rows of {sorted({row['key'] for row in rows})}; already in the table: {already}. Nothing written.")
        return 2
    with open(TABLE, "a", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        for row in sorted(rows, key=lambda row: row["ex_day"]):
            by = "the other company's by the rule of 11 Dec too" if row["by"] == "the rule of 11 Dec" else "by his ruling only: the rule of 11 Dec read it the key's own"
            writer.writerow([row["key"], row["symbol"], row["ex_day"], f"{row['rate']:g}", f"{row['the_series_step']:.6f}", WHY.format(by=by)])
    print(f"added {len(rows)} rows to {TABLE.name}, all CADE's")
    guard.assert_scratch(paths.scratch_db())
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
