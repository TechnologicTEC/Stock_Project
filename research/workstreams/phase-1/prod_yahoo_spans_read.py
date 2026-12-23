"""The bars production stores under the source "yfinance" (the owner, 8 Dec 2026:
"The 1,004 Yahoo bars in production: look, with one read-only statement
through prod_read, counted first: the four tickers, each one's first day,
last day and count, never the rows. Say whether they came from the engine's
fallback. If so, it goes on the Phase 4 list with the fallback itself.")
Written and committed before it is run.

WHAT IS SENT: ONE READ-ONLY STATEMENT, on its own connection, opened, read
and closed (research.lab0.prod_read.fetch: a READ ONLY transaction, rolled
back and disposed). An aggregate over the rows of the price table whose
source is "yfinance": for each ticker, the first stored day, the last stored
day, how many bars, and the earliest and the latest time its rows were
written. THE TWO WRITE TIMES ARE THE LEAD'S ADDITION to what he listed, said
plainly: they are aggregates, no row is read, and without them the read
cannot say where the rows came from. No price and no bar is read. Nothing is
written to production. NO ALPACA CALL.

HOW "FROM THE ENGINE'S FALLBACK" IS JUDGED, written before the read. Read in
the code on 8 Dec: nothing in the platform names Yahoo as its source and
every scheduled job pins "alpaca". A row is written under "yfinance" only
when engine.price_history.canonical_source() falls back to it: no source set
and no Alpaca market-data key in reach. Until commit 2449d78 (2 November
2026) a visitor to the website with no key of their own was in that case
(engine.data_sources.alpaca_client._market_data_keys: "They used to fall
back to Yahoo, writing a second, different series for the demo's stocks").
So:
  - rows last written BEFORE 2 November 2026 fit the fallback as the engine's
    own note describes it;
  - rows written ON OR AFTER that day do not fit that note and are said to
    be unexplained by it.
That is as far as this read can go: it shows when the rows were written, not
which process wrote them.

WHAT IS KEPT: the rows as read, under the data folder
(raw/prod_bars/<the day of the read>/yahoo_spans.json; never written over).
NOT IN GIT: a ticker here that is on neither index list may be one somebody
holds or watches. The result file in the working copy names a ticker only if
it is on today's S&P 500 or S&P 400 list (the two lists are read from the
working copy's engine/data, as text); the others are given as "a ticker on
neither list", with their days and counts.

RUN FROM THE MAIN FOLDER (research/RULES.md).

    --count-only   a dry run: the statement a run would send. NO CALL.

    cd <the main folder>
    python .claude/worktrees/research-phase-1/research/workstreams/phase-1/prod_yahoo_spans_read.py --count-only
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
from datetime import datetime, timezone  # noqa: E402

from research.lab0 import prod_read  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "prod_yahoo_spans_read.json"
SQL = ("select ticker, min(date) as first_day, max(date) as last_day, count(*) as bars, "
       "min(fetched_at) as first_written, max(fetched_at) as last_written "
       "from price_cache where source = :source group by ticker order by ticker")
SOURCE = "yfinance"
STATEMENTS = 1
FIXED_ON = "2026-11-02"                              # commit 2449d78: a visitor with no key reads the app's Alpaca pair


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


def on_a_list() -> set[str]:
    """The tickers of today's two public index lists, read as text from the working copy."""
    out = set()
    for name in ("sp500.txt", "sp400.txt"):
        text = (HERE.parents[2] / "engine" / "data" / name).read_text(encoding="utf-8")
        out.update(line.strip().upper() for line in text.splitlines() if line.strip() and not line.startswith("#"))
    return out


def main(argv: list[str]) -> int:
    if not (Path.cwd() / "research" / "lab0" / "prod_read.py").is_file() or (Path.cwd() / "research" / "lab").is_dir():
        print("STOP: run this from the MAIN folder (it has research/lab0 and no research/lab). Nothing was sent.")
        return 2
    prod_read.assert_read_statement(SQL)
    if "--count-only" in argv:
        print(f"DRY RUN, no call made. A run would send {STATEMENTS} read-only statement to production:\n   {SQL}   [source = {SOURCE}]")
        guard.assert_scratch()
        return 0

    read_at = datetime.now(timezone.utc)
    folder = data_root() / "raw" / "prod_bars" / read_at.date().isoformat()
    folder.mkdir(parents=True, exist_ok=True)
    rows = prod_read.fetch(SQL, {"source": SOURCE}, application_name="lab-phase1-yahoo-spans")
    plain = [{key: (value.isoformat() if hasattr(value, "isoformat") else value) for key, value in row.items()} for row in rows]
    text = json.dumps({"read_at_utc": read_at.isoformat(), "statement": SQL, "source": SOURCE, "rows": plain}, indent=1) + "\n"
    with open(folder / "yahoo_spans.json", "x", encoding="utf-8", newline="\n") as handle:      # never over an earlier read
        handle.write(text)
    public = on_a_list()
    each = []
    for n, row in enumerate(plain, start=1):
        named = row["ticker"] if str(row["ticker"]).upper() in public else f"a ticker on neither list ({n})"
        each.append({"ticker": named, "first_day": row["first_day"], "last_day": row["last_day"], "bars": int(row["bars"]),
                     "first_written_utc": str(row["first_written"])[:19], "last_written_utc": str(row["last_written"])[:19],
                     "last_written_before_the_fix_of_2_november_2026": str(row["last_written"])[:10] < FIXED_ON})
        print(f"{named}: {row['bars']} bars, {row['first_day']} to {row['last_day']} | written {str(row['first_written'])[:19]} to "
              f"{str(row['last_written'])[:19]} UTC | before the fix: {each[-1]['last_written_before_the_fix_of_2_november_2026']}")
    results.write_new(OUT, {
        "what_this_is": "the span and the write times of production's bars under the source yfinance, read-only; no row read",
        "rule": "this script's docstring, committed before the read", "read_at_utc": read_at.isoformat(),
        "statements_sent": STATEMENTS, "statements_counted_beforehand": STATEMENTS, "statement": SQL, "alpaca_calls": 0,
        "tickers": len(plain), "bars": sum(int(row["bars"]) for row in plain), "each": each,
        "every_row_was_last_written_before_the_fix_of_2_november_2026": all(item["last_written_before_the_fix_of_2_november_2026"] for item in each),
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "saved_as": f"raw/prod_bars/{read_at.date().isoformat()}/yahoo_spans.json"})
    guard.assert_scratch()
    print(f"statements sent: {STATEMENTS} (counted beforehand: {STATEMENTS}) | tickers {len(plain)} | bars "
          f"{sum(int(row['bars']) for row in plain)} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
