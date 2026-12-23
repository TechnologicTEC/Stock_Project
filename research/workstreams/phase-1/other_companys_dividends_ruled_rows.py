"""Adds COR's 24 days and DOC's 33 days to dividends_of_another_company.csv,
from the rows of results/other_companys_dividends_by_ruling.json
(`rows_for_a_table`): the days on which a fully adjusted series takes out
another company's dividend. (the owner, 12 Dec 2026: "COR: yes, hold the step to
CoreSite's own close. Record it first."; "DOC: confirmed; fix it (one
dividend counted once).") Run only AFTER the fix is recorded with what it
touches (research/CHANGELOG.md, 12 Dec 2026, "THE FIX OF COR's 24 DAYS AND
DOC's 33 DAYS").

Nothing is measured here: the rows are copied, each with one sentence of why.
The result must hold rows for COR (24) and DOC (33) and none for CADE, which
the order rule stopped: anything else STOPS the script. A day already in the
table STOPS it too: the rows are added once.

No price is read, no return, no score. No call.

    python research/workstreams/phase-1/other_companys_dividends_ruled_rows.py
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
RESULT = HERE / "results" / "other_companys_dividends_by_ruling.json"
TABLE = HERE / "dividends_of_another_company.csv"
EXPECTED = {"COR": 24, "DOC": 33, "CADE": 0}
WHY = {
    "COR": ("listed under the symbol while another company (CoreSite Realty) used the ticker; the own company lists no dividend that day "
            "under its earlier ticker, and the step is one dividend at CoreSite's own close the day before. The owner 12 Dec 2026: 'hold the "
            "step to CoreSite's own close' (results/whose_dividends_match.json: confirmed; results/other_companys_dividends_by_ruling.json)"),
    "DOC": ("listed under the symbol while another company (Physicians Realty Trust) used the ticker; the own company lists no dividend "
            "that day under its earlier tickers, and the step is not one dividend at the key's own close. Confirmed BY the owner's ruling of 12 "
            "Dec 2026, not by the rule of the match, which read DOC 'between' (results/other_companys_dividends_by_ruling.json)"),
}


def main() -> int:
    found = {item["key"]: item["rows_for_a_table"] for item in json.loads(RESULT.read_text(encoding="utf-8"))["each"]}
    with open(TABLE, encoding="utf-8", newline="") as handle:
        there = {(row["key"], row["ex_day"]) for row in csv.DictReader(handle)}
    counts = {key: len(rows) for key, rows in found.items()}
    already = [(row["key"], row["ex_day"]) for rows in found.values() for row in rows if (row["key"], row["ex_day"]) in there]
    if counts != EXPECTED or already:
        print(f"STOP: the result holds {counts}, not {EXPECTED}; already in the table: {already}. Nothing written.")
        return 2
    with open(TABLE, "a", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        for key in ("COR", "DOC"):
            for row in sorted(found[key], key=lambda row: row["ex_day"]):
                writer.writerow([row["key"], row["symbol"], row["ex_day"], f"{row['rate']:g}", f"{row['the_series_step']:.6f}", WHY[key]])
    print(f"added {sum(counts.values())} rows to {TABLE.name}: {counts}")
    guard.assert_scratch(paths.scratch_db())
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
