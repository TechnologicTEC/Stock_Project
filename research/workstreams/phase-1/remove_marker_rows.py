"""Take the four marker rows of the Yahoo Finance run of 7 Dec 2026 out of the
SCRATCH database (the owner, 8 Dec 2026: "The four marker rows: remove them. Count
before and after (4) and keep a copy, as for the price rows."). Written and
committed before it is run.

WHAT THEY ARE. When the engine fetches a ticker's bars it notes that it tried,
as a row of the cache table (api_cache) under the key
"pricefetch:<TICKER>:<source>:<the last day asked for>". The run of
prod_bars_compare.py that fetched from Yahoo Finance by mistake left four,
beside the 7,203 price rows that were removed on 7 Dec
(remove_yahoo_rows.py): they are not price rows.

WHAT IS DELETED: the rows of the scratch database's cache table that are ALL
of:
  - under exactly one of the four keys pricefetch:Q:yfinance:2026-12-31,
    pricefetch:SKYD:yfinance:2026-12-31, pricefetch:CR:yfinance:2026-12-31,
    pricefetch:SW:yfinance:2026-12-31;
  - written from 09:17:00 to 09:17:15 UTC on 7 December 2026 (seen on 8 Dec,
    read-only: stamped 09:17:03 to 09:17:10).
THE GUARDS, all checked before anything is deleted, and the delete is one
transaction that is rolled back if any fails:
  - the database is the research scratch file, and nothing else;
  - the rows that match are exactly 4, one for each key;
  - the cache table holds no other row that names Yahoo Finance as a price
    source (a key like "price%:yfinance%"): if it does, that is something
    nobody has counted, and the script stops with nothing changed;
  - after the delete, the cache table holds exactly 4 rows fewer, none of
    the four keys is left, and the price table has the same number of rows
    under every source as before.
A COPY FIRST: the four rows are written to a file under the data folder
(raw/removed/yahoo_marker_rows_2026-12-07.json, never over an earlier one)
before the delete. They hold a ticker, a source and a time: nothing about any
account.

    (nothing)   a preview: what would be deleted. NOTHING IS CHANGED.
    --apply     copy the rows, delete them, check the counts.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/remove_marker_rows.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
import sqlite3  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "remove_marker_rows.json"
KEYS = tuple(f"pricefetch:{ticker}:yfinance:2026-12-31" for ticker in ("Q", "SKYD", "CR", "SW"))
TOTAL = 4
WHERE = ("cache_key in (" + ", ".join(f"'{key}'" for key in KEYS) + ") "
         "and fetched_at >= '2026-12-07 09:17:00' and fetched_at < '2026-12-07 09:17:15'")
NAMES_YAHOO = "cache_key like 'price%:yfinance%'"


def counts(con) -> dict:
    return {"cache_rows": con.execute("select count(*) from api_cache").fetchone()[0],
            "matching": sorted(row[0] for row in con.execute(f"select cache_key from api_cache where {WHERE}")),
            "cache_rows_that_name_yahoo_as_a_price_source": sorted(
                row[0] for row in con.execute(f"select cache_key from api_cache where {NAMES_YAHOO}")),
            "price_rows_by_source": dict(con.execute("select source, count(*) from price_cache group by source").fetchall())}


def main(argv: list[str]) -> int:
    path = paths.scratch_db().resolve()
    guard.assert_scratch(path)
    if path.name != "lab.db" or path.parent.name != "scratch":
        print(f"STOP: {path} is not a research scratch file. Nothing was changed.")
        return 2
    con = sqlite3.connect(path)
    try:
        before = counts(con)
        print(f"the scratch database: {path.parent.name}/{path.name}\nbefore: {before}")
        if before["matching"] != sorted(KEYS):
            print(f"STOP: the rows that match are {before['matching']}, not the four keys. Nothing was changed.")
            return 2
        if before["cache_rows_that_name_yahoo_as_a_price_source"] != sorted(KEYS):
            print("STOP: the cache table holds other rows that name Yahoo Finance as a price source: "
                  f"{sorted(set(before['cache_rows_that_name_yahoo_as_a_price_source']) - set(KEYS))}. Nobody has counted "
                  "them. Nothing was changed.")
            return 2
        if "--apply" not in argv:
            print(f"PREVIEW: --apply would copy and delete {TOTAL} rows ({list(KEYS)}). Nothing was changed.")
            return 0
        columns = [row[1] for row in con.execute("pragma table_info(api_cache)")]
        rows = con.execute(f"select {', '.join(columns)} from api_cache where {WHERE} order by cache_key").fetchall()
        copy = paths.raw("removed", "yahoo_marker_rows_2026-12-07.json")
        copy.parent.mkdir(parents=True, exist_ok=True)
        with open(copy, "x", encoding="utf-8", newline="\n") as handle:                # never over an earlier copy
            json.dump({"why": "the engine's notes of the four fetches from Yahoo Finance that prod_bars_compare.py made on 7 Dec 2026 "
                              "with no price source named; removed on the owner's word of 8 Dec 2026",
                       "where": WHERE, "columns": columns, "rows": rows}, handle, default=str)
        con.execute("begin")
        deleted = con.execute(f"delete from api_cache where {WHERE}").rowcount
        after = counts(con)
        fine = (deleted == TOTAL and before["cache_rows"] - after["cache_rows"] == TOTAL and not after["matching"]
                and not after["cache_rows_that_name_yahoo_as_a_price_source"]
                and before["price_rows_by_source"] == after["price_rows_by_source"])
        if not fine:
            con.execute("rollback")
            print(f"STOP: deleted {deleted}, before {before['cache_rows']}, after {after['cache_rows']}. ROLLED BACK. Nothing was changed.")
            return 2
        con.execute("commit")
    finally:
        con.close()
    results.write_new(OUT, {"what_this_is": "the four marker rows of the Yahoo Finance run of 7 Dec 2026 taken out of the scratch "
                                            "database's cache table, on the owner's word of 8 Dec 2026",
                            "rule": "this script's docstring, committed before the run", "where": WHERE,
                            "before": before, "after": after, "deleted": deleted,
                            "the_difference": before["cache_rows"] - after["cache_rows"], "expected": TOTAL,
                            "a_copy_was_kept_as": "raw/removed/yahoo_marker_rows_2026-12-07.json"})
    print(f"after: {after}\ndeleted {deleted}; the cache table holds {before['cache_rows'] - after['cache_rows']} rows fewer "
          f"(expected {TOTAL}). wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                                # this script has no business on the network
        raise SystemExit(main(sys.argv[1:]))
