"""Which rows of Phase 1's ruled tables does the audit re-read? (the owner, 13 Dec
2026, the audit's part 2: "Re-read a random sample of about 10% (at least 20
rows; the seed written and committed first) against the saved filing
sentence or record.") Written and committed before it is run, and before any
row of any table is read for the audit. It draws the sample and judges
nothing. No return, no score, no price. No call.

THE TABLES. Every .csv file in research/workstreams/phase-1 itself (not its
sub-folders), as committed: the tables Phase 1 ruled. Phase 0's four tables
in research/workstreams/ws-00 are not Phase 1's and are not sampled.

THE SEED. 20261213, the audit's date. One generator, random.Random(SEED),
used for every table in turn, the tables in name order.

THE SAMPLE. From each table: one row in ten, rounded up, and never fewer
than one, so every table has a row re-read. The rows of a table are numbered
from 1 in file order, the heading not counted, as Python's csv reader gives
them. Drawn without replacement (rng.sample). If the whole sample were under
20 rows the run stops; nothing is topped up by hand.

WHAT IS WRITTEN. For each table: its rows, how many are drawn, a hash of its
lines (line endings left out, because git here changes them on checkout),
and each drawn row whole, with its number. The re-reading is the audit's
part 2; this file only says which rows.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit/part2_sample.py
"""
from __future__ import annotations

import csv
import hashlib
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

SEED = 20261213
SHARE = 0.10
AT_LEAST = 20

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent
OUT = HERE / "results" / "part2_sample.json"


def rows_of(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def line_hash(path: Path) -> str:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def main() -> int:
    guard.use_scratch(paths.scratch_db())
    rng = random.Random(SEED)
    tables = []
    for path in sorted(TABLES.glob("*.csv"), key=lambda p: p.name):
        rows = rows_of(path)
        take = max(1, math.ceil(SHARE * len(rows))) if rows else 0
        drawn = sorted(rng.sample(range(1, len(rows) + 1), take))
        tables.append({"table": path.name, "rows": len(rows), "drawn": take, "hash_of_its_lines": line_hash(path),
                       "columns": list(rows[0].keys()) if rows else [],
                       "sample": [{"row": number, "values": rows[number - 1]} for number in drawn]})
    all_rows = sum(t["rows"] for t in tables)
    drawn = sum(t["drawn"] for t in tables)
    if drawn < AT_LEAST:
        print(f"STOPPED: {drawn} rows drawn, under {AT_LEAST}. Nothing written.")
        return 2
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "the audit's sample of rows to re-read; it judges nothing",
           "seed": SEED, "share": SHARE, "at_least": AT_LEAST,
           "tables": len(tables), "rows_in_all": all_rows, "rows_drawn": drawn, "by_table": tables}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"   {len(tables)} tables, {all_rows} rows, {drawn} drawn (seed {SEED}) | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
