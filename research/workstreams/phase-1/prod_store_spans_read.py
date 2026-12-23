"""The span of the bars production stores for every ticker (the owner, 8 Dec 2026:
"Yes, send the one read-only statement through prod_read: each ticker's
first day, last day and count, never the whole table. It is not P1-G1's
source. Use it to list any other ticker whose stored bars begin before its
company listed (cases like SW), for the Phase 4 list.") Written and committed
before it is run.

WHAT IS SENT: ONE READ-ONLY STATEMENT, on its own connection, opened, read
and closed (research.lab0.prod_read.fetch: a READ ONLY transaction, rolled
back and disposed). It is an aggregate over the price table: for each ticker
and source, the first stored day, the last stored day and how many bars. No
price, no bar and no other table is read. Nothing is written to production.
NO ALPACA CALL.

WHAT IS KEPT: the rows as read, in one file under the data folder
(raw/prod_bars/<the day of the read>/store_spans.json; never written over),
with the time of the read. NOT IN GIT, and for a reason: a ticker in
production's store that is on neither index list may be there because
somebody holds or watches it, and nothing per account is published. The
result file in the working copy holds counts only and names no ticker. The
list for the Phase 4 list is a second script, run from the working copy with
no call (prod_store_before_listing.py), and it names only tickers of today's
two public index lists.

RUN FROM THE MAIN FOLDER. The working copy may not read production's address
(research/RULES.md). The reader used is the main folder's own
research/lab0/prod_read.py, which takes the one address from the main
folder's .env and nothing else from it.

    --count-only   a dry run: the statement a run would send. NO CALL.

    cd <the main folder>
    python .claude/worktrees/research-phase-1/research/workstreams/phase-1/prod_store_spans_read.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402  (the main folder's own)

guard.use_scratch()                                  # the app's own engine stays on the scratch file

import hashlib  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import datetime, timezone  # noqa: E402

from research.lab0 import prod_read  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "prod_store_spans_read.json"
SQL = ("select ticker, source, min(date) as first_day, max(date) as last_day, count(*) as bars "
       "from price_cache group by ticker, source order by ticker, source")
STATEMENTS = 1


def _from_the_working_copy(name: str):
    """A module of the lab loaded by its file, because the main folder's `research` package has no lab."""
    spec = importlib.util.spec_from_file_location(f"lab_{name}", HERE.parents[1] / "lab" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


results = _from_the_working_copy("results")
_pull = _from_the_working_copy("pull")


def data_root() -> Path:
    return Path(os.environ.get("RESEARCH_DATA_ROOT") or Path.cwd() / "research" / "data").resolve()


def main(argv: list[str]) -> int:
    if not (Path.cwd() / "research" / "lab0" / "prod_read.py").is_file() or (Path.cwd() / "research" / "lab").is_dir():
        print("STOP: run this from the MAIN folder (it has research/lab0 and no research/lab). Nothing was sent.")
        return 2
    prod_read.assert_read_statement(SQL)
    if "--count-only" in argv:
        print(f"DRY RUN, no call made. A run would send {STATEMENTS} read-only statement to production:\n   {SQL}")
        guard.assert_scratch()
        return 0

    read_at = datetime.now(timezone.utc)
    folder = data_root() / "raw" / "prod_bars" / read_at.date().isoformat()
    folder.mkdir(parents=True, exist_ok=True)
    rows = prod_read.fetch(SQL, application_name="lab-phase1-store-spans")
    plain = [{key: (value.isoformat() if hasattr(value, "isoformat") else value) for key, value in row.items()} for row in rows]
    text = json.dumps({"read_at_utc": read_at.isoformat(), "statement": SQL, "rows": plain}, indent=1) + "\n"
    with open(folder / "store_spans.json", "x", encoding="utf-8", newline="\n") as handle:      # never over an earlier read
        handle.write(text)
    by_source = Counter(row["source"] for row in plain)
    bars_by_source: Counter = Counter()
    for row in plain:
        bars_by_source[row["source"]] += int(row["bars"])
    results.write_new(OUT, {
        "what_this_is": "the span of production's stored bars for every ticker, read-only; counts only, no ticker named",
        "rule": "this script's docstring, committed before the read", "read_at_utc": read_at.isoformat(),
        "statements_sent": STATEMENTS, "statements_counted_beforehand": STATEMENTS, "statement": SQL, "alpaca_calls": 0,
        "rows_read": len(plain), "tickers": len({row["ticker"] for row in plain}), "ticker_and_source_pairs_by_source": dict(by_source),
        "stored_bars_by_source": dict(bars_by_source),
        "first_stored_day_of_any": min(row["first_day"] for row in plain), "last_stored_day_of_any": max(row["last_day"] for row in plain),
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "saved_as": f"raw/prod_bars/{read_at.date().isoformat()}/store_spans.json"})
    guard.assert_scratch()
    print(f"statements sent: {STATEMENTS} (counted beforehand: {STATEMENTS}) | rows {len(plain)} | tickers "
          f"{len({row['ticker'] for row in plain})} | by source {dict(by_source)} | stored bars {dict(bars_by_source)} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
