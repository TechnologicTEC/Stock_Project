"""Writes dividends_at_the_filed_amount.csv from the rows of
results/dividends_at_the_filed_amount_check.json (`row_for_a_table`): the
dividends Alpaca lists at an amount different from the filing. (the owner, 12 Dec
2026: "where Alpaca lists a dividend at an amount different from the filing,
and the filing is cited, the filed amount is used. MAC's 21 April 2020:
$0.50.") Run only AFTER the fix is recorded with what it touches
(research/CHANGELOG.md, 12 Dec 2026, "POINT 4, MAC").

Nothing is measured: the rows are copied, with one sentence of why. A row
whose sentence was not found in its saved document STOPS the script. The
table is never written over: to make it again, move the earlier one first.

No price is read, no return, no score. No call.

    python research/workstreams/phase-1/dividends_at_the_filed_amount_table.py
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
RESULT = HERE / "results" / "dividends_at_the_filed_amount_check.json"
TABLE = HERE / "dividends_at_the_filed_amount.csv"
WHY = ("Alpaca's list holds another amount that day than the company's own filing gives, and the series takes out what the list "
       "holds. The owner 12 Dec 2026: 'where Alpaca lists a dividend at an amount different from the filing, and the filing is cited, "
       "the filed amount is used' (results/dividends_at_the_filed_amount_check.json)")


def main() -> int:
    found = json.loads(RESULT.read_text(encoding="utf-8"))["each"]
    not_cited = [(item["key"], item["ex_day"]) for item in found if not item["sentence_in_its_document"]]
    if not found or not_cited:
        print(f"STOP: {len(found)} rows in the result; sentences not in their document: {not_cited}. Nothing written.")
        return 2
    with open(TABLE, "x", encoding="utf-8", newline="") as handle:          # "x": never written over
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["key", "symbol", "ex_day", "listed_rate", "filed_rate", "the_series_step", "accession", "says", "why"])
        for item in sorted(found, key=lambda item: (item["key"], item["ex_day"])):
            row = item["row_for_a_table"]
            writer.writerow([row["key"], row["symbol"], row["ex_day"], f"{row['listed_rate']:g}", f"{row['filed_rate']:g}",
                             f"{row['the_series_step']:.6f}", row["accession"], row["says"], WHY])
    print(f"wrote {TABLE.name}: {len(found)} row(s) {[(item['key'], item['ex_day']) for item in found]}")
    guard.assert_scratch(paths.scratch_db())
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
