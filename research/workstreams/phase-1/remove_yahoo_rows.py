"""Take the Yahoo Finance rows of 7 Dec 2026 out of the SCRATCH database
(the owner, 7 Dec 2026: "remove them from the scratch database. Delete only the
rows that run wrote (source "yfinance", keys Q, SKYD, CR and SW, by write
time). Count before and after; the difference must be 7,203."). Written and
committed before it is run.

WHAT IS DELETED: the rows of the scratch database's price table (price_cache)
that are ALL of:
  - under the source "yfinance";
  - of the tickers Q, SKYD, CR, SW;
  - written from 09:17:00 to 09:17:15 UTC on 7 December 2026 (the run of
    prod_bars_compare.py; its four fetches are stamped 09:17:03 to 09:17:10).
THE GUARDS, all checked before anything is deleted, and the delete is one
transaction that is rolled back if any fails:
  - the database is the research scratch file, and nothing else;
  - the rows that match are exactly 7,203, and by ticker Q 279, SKYD 2,999,
    CR 926, SW 2,999;
  - after the delete, the table holds exactly 7,203 rows fewer, and the rows
    under every other source are the same number as before.
A COPY FIRST: the rows are written to a file under the data folder
(raw/removed/yahoo_rows_2026-12-07.json, never over an earlier one) before
the delete. They are market prices of public tickers.

NOT DELETED, SAID PLAINLY: the same run also wrote four small marker rows in
the cache table (api_cache: "pricefetch:<TICKER>:yfinance:2026-12-31"). They
are not price rows and are not part of his 7,203. They are counted and left.

    (nothing)   a preview: what would be deleted. NOTHING IS CHANGED.
    --apply     copy the rows, delete them, check the counts.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/remove_yahoo_rows.py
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
OUT = HERE / "results" / "remove_yahoo_rows.json"
EXPECTED = {"Q": 279, "SKYD": 2999, "CR": 926, "SW": 2999}
TOTAL = 7203
WHERE = ("source = 'yfinance' and ticker in ('Q', 'SKYD', 'CR', 'SW') "
         "and fetched_at >= '2026-12-07 09:17:00' and fetched_at < '2026-12-07 09:17:15'")


def counts(con) -> dict:
    return {"all_rows": con.execute("select count(*) from price_cache").fetchone()[0],
            "by_source": dict(con.execute("select source, count(*) from price_cache group by source").fetchall()),
            "matching": dict(con.execute(f"select ticker, count(*) from price_cache where {WHERE} group by ticker").fetchall()),
            "marker_rows_left_alone": con.execute(
                "select count(*) from api_cache where cache_key like 'pricefetch:%:yfinance:%'").fetchone()[0]}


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
        if before["matching"] != EXPECTED or sum(before["matching"].values()) != TOTAL:
            print(f"STOP: the rows that match are {before['matching']}, not {EXPECTED}. Nothing was changed.")
            return 2
        if "--apply" not in argv:
            print(f"PREVIEW: --apply would copy and delete {TOTAL} rows ({EXPECTED}). Nothing was changed.")
            return 0
        columns = [row[1] for row in con.execute("pragma table_info(price_cache)")]
        rows = con.execute(f"select {', '.join(columns)} from price_cache where {WHERE} order by ticker, date").fetchall()
        copy = paths.raw("removed", "yahoo_rows_2026-12-07.json")
        copy.parent.mkdir(parents=True, exist_ok=True)
        with open(copy, "x", encoding="utf-8", newline="\n") as handle:                # never over an earlier copy
            json.dump({"why": "written by prod_bars_compare.py on 7 Dec 2026 with no price source named; removed on the owner's word",
                       "where": WHERE, "columns": columns, "rows": rows}, handle)
        con.execute("begin")
        deleted = con.execute(f"delete from price_cache where {WHERE}").rowcount
        after = counts(con)
        others_before = {source: n for source, n in before["by_source"].items() if source != "yfinance"}
        others_after = {source: n for source, n in after["by_source"].items() if source != "yfinance"}
        fine = (deleted == TOTAL and before["all_rows"] - after["all_rows"] == TOTAL and not after["matching"]
                and others_before == others_after)
        if not fine:
            con.execute("rollback")
            print(f"STOP: deleted {deleted}, before {before['all_rows']}, after {after['all_rows']}. ROLLED BACK. Nothing was changed.")
            return 2
        con.execute("commit")
    finally:
        con.close()
    results.write_new(OUT, {"what_this_is": "the Yahoo Finance rows of 7 Dec 2026 taken out of the scratch database, on the owner's word",
                            "rule": "this script's docstring, committed before the run", "where": WHERE,
                            "before": before, "after": after, "deleted": deleted, "the_difference": before["all_rows"] - after["all_rows"],
                            "expected": TOTAL, "a_copy_was_kept_as": "raw/removed/yahoo_rows_2026-12-07.json"})
    print(f"after: {after}\ndeleted {deleted}; the table holds {before['all_rows'] - after['all_rows']} rows fewer (expected {TOTAL}). "
          f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                                # this script has no business on the network
        raise SystemExit(main(sys.argv[1:]))
