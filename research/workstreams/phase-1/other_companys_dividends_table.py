"""Writes dividends_of_another_company.csv from the rows of
results/other_companys_dividends.json (`rows_for_a_table`): the days on which
a fully adjusted series takes out another company's dividend. (the owner, 11 Dec
2026: "If confirmed, take the other company's dividends out of the adjusted
series as the doubled dividends were, recorded first, then the level
check.") Run only AFTER the fix is recorded with what it touches
(research/CHANGELOG.md, 11 Dec 2026, "THE FIX OF BNY's 122 DAYS").

A key the result stopped on the order rule has no rows there and gets none
here (COR on 11 Dec). Nothing is measured: the rows are copied, with one
sentence of why. The table is never written over: to make it again, move the
earlier one first.

No price is read, no return, no score. No call.

    python research/workstreams/phase-1/other_companys_dividends_table.py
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
RESULT = HERE / "results" / "other_companys_dividends.json"
TABLE = HERE / "dividends_of_another_company.csv"
WHY = ("listed under the symbol while another company used the ticker; the own company lists no dividend that day under its earlier "
       "ticker, and the step is not one dividend at the key's own close (results/whose_dividends_match.json: confirmed; "
       "results/other_companys_dividends.json)")


def main() -> int:
    found = json.loads(RESULT.read_text(encoding="utf-8"))
    rows = [row for item in found["each"] for row in item["rows_for_a_table"]]
    if not rows:
        print("STOP: the result holds no rows for a table. Nothing written.")
        return 2
    with open(TABLE, "x", encoding="utf-8", newline="") as handle:          # "x": never written over
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["key", "symbol", "ex_day", "rate", "the_series_step", "why"])
        for row in sorted(rows, key=lambda row: (row["key"], row["ex_day"])):
            writer.writerow([row["key"], row["symbol"], row["ex_day"], f"{row['rate']:g}", f"{row['the_series_step']:.6f}", WHY])
    by_key: dict[str, int] = {}
    for row in rows:
        by_key[row["key"]] = by_key.get(row["key"], 0) + 1
    print(f"wrote {TABLE.name}: {len(rows)} rows {by_key}")
    guard.assert_scratch(paths.scratch_db())
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
