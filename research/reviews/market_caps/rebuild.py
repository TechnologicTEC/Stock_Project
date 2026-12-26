"""
IS THE UNIVERSE TABLE ON DISK WHAT TODAY'S CODE AND TODAY'S FILES GIVE? The lab's own function that makes the table's
rows (research/workstreams/phase-1/build_universe.py, `frames`) is called once, in memory, and its rows are held to the
table on disk, column by column. NOTHING IS WRITTEN TO THE DATA FOLDER, NO RETURN IS READ, NO ENTRY IS RUN, NO CALL IS MADE.

Why. The table was built on 11 December 2026 (its fifth build) and every market cap a feature is handed comes from it.
The lab's code, its lists of company numbers and its rulings have changed since. If the table could not be made again
as it stands, a figure in it would rest on a state of the lab that no commit holds.

`frames` gathers the inputs and calls research.lab.universe.row for every member month; its `main`, which writes the
table, is not called. The script's own folder is put on the path the way the script does it, because it imports a
neighbour by name.

COUNTED, by index: rows on each side; for each column, the rows that differ (a number within 1e-12 of the other, as a
share of it, is the same; two blanks are the same); and, for the market cap, the rows that differ in every month and in
the test window (as-of days to 30 April 2024), with the first rows to read.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.market_caps.rebuild
"""
from __future__ import annotations

import importlib.util
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "rebuild.json"
BUILD = HERE.parents[1] / "workstreams" / "phase-1" / "build_universe.py"
WINDOW_END = date(2024, 4, 30)
WITHIN = 1e-12
ROWS_TO_READ = 12


def same(made, kept) -> bool:
    """One cell made again against the cell on disk."""
    made_blank, kept_blank = made is None or made != made, kept is None or kept != kept
    if made_blank or kept_blank:
        return made_blank and kept_blank
    if isinstance(made, (int, float)) and isinstance(kept, (int, float)) and not isinstance(made, bool) and not isinstance(kept, bool):
        return abs(made - kept) <= WITHIN * max(abs(kept), 1e-300)
    return str(made) == str(kept)


def differing(made, kept, columns: list) -> dict:
    """{column: [row positions that differ]} for two tables in the same row order."""
    return {column: [at for at, (one, other) in enumerate(zip(made[column].tolist(), kept[column].tolist())) if not same(one, other)] for column in columns}


def main() -> None:
    import pandas as pd

    from research.lab import paths, results
    from research.lab0 import guard
    from research.reviews.market_caps import own_table as T

    guard.use_scratch(paths.scratch_db())
    sys.path.insert(0, str(BUILD.parent))
    spec = importlib.util.spec_from_file_location("build_universe_for_the_review", BUILD)
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    tables, _ = build.frames()
    out: dict = {"what_it_is": __doc__, "no_return_read": True, **T._commit(), "indexes": {}}
    for index, made in tables.items():
        kept = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")))
        columns = [column for column in kept.columns if column in made.columns]
        order = ["date", "ticker"]
        made, kept = made.sort_values(order, kind="mergesort").reset_index(drop=True), kept.sort_values(order, kind="mergesort").reset_index(drop=True)
        same_rows = len(made) == len(kept) and made[order].astype(str).equals(kept[order].astype(str))
        got = {"rows_made_again": len(made), "rows_on_disk": len(kept), "the_same_member_months": same_rows,
               "columns_on_disk_not_made": sorted(set(kept.columns) - set(made.columns)), "columns_made_not_on_disk": sorted(set(made.columns) - set(kept.columns))}
        if same_rows:
            found = differing(made, kept, columns)
            got["rows_that_differ_by_column"] = {column: len(rows) for column, rows in found.items()}
            caps = found["market_cap"]
            got["market_cap"] = {"rows_that_differ": len(caps), "in_the_test_window": sum(1 for at in caps if kept["date"].iloc[at] <= WINDOW_END),
                                 "names": sorted({str(kept["ticker"].iloc[at]) for at in caps}),
                                 "rows_to_read": [{"date": str(kept["date"].iloc[at]), "key": str(kept["ticker"].iloc[at]), "cik_on_disk": kept["cik"].iloc[at],
                                                   "cik_made_again": made["cik"].iloc[at], "on_disk": kept["market_cap"].iloc[at], "made_again": made["market_cap"].iloc[at],
                                                   "why_on_disk": kept["no_market_cap_why"].iloc[at], "why_made_again": made["no_market_cap_why"].iloc[at]}
                                                  for at in caps[:ROWS_TO_READ]]}
            others = sorted({at for column, rows in found.items() if column != "market_cap" for at in rows})
            got["rows_that_differ_in_any_column"] = len(sorted(set(others) | set(caps)))
        out["indexes"][index] = got
        print(index, {name: value for name, value in got.items() if name in ("rows_made_again", "rows_on_disk", "the_same_member_months", "rows_that_differ_in_any_column")},
              got.get("rows_that_differ_by_column"), flush=True)
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
