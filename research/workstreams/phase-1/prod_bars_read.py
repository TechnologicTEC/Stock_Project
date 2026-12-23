"""Decision B: what does the monthly validation job actually get for Q and
SKYD? (the owner, 7 Dec 2026: "find out, don't assume. What does the monthly job
actually get for Q and SKYD? Read production's stored bars through prod_read;
if the job asks Alpaca each time, one read-only call per key, counted first.
P1-G1 uses exactly that. Record which.") Written and committed before it is
run.

WHAT THE CODE SAYS (read on 7 Dec, no call): the monthly job loads a name's
bars with engine.price_history.ensure_cached and get_history_df. It reads the
bars production stores under the ticker (the table price_cache) and asks
Alpaca only for business days the store lacks. So what the job gets for a
ticker is what production stores under it. NO ALPACA CALL IS MADE HERE.

WHAT IS READ: the stored daily bars of four tickers, ONE READ-ONLY STATEMENT
EACH, each on its own connection, opened, read and closed
(research.lab0.prod_read.fetch: a READ ONLY transaction, rolled back and
disposed every time):
  Q, SKYD   decision B: the two keys whose bars the lab cuts and the job may
            not.
  CR, SW    the identity rule found another company's bars under each, inside
            2021-26 (Crane's fall of 4 April 2023; WestRock's bars to 5 July
            2024). research/RULES.md: "A failure inside 2021-26 is a
            production item too: bring it to the owner with what production's
            prices show."
Four statements. Nothing is written to production and nothing else is read.

WHAT IS KEPT: every row as read, one file a ticker, under the data folder
(raw/prod_bars/<the day of the read>/<TICKER>.json; never written over), with
the time of the read. They are market prices of public tickers: nothing about
any account. The result file in the working copy holds counts, dates and
hashes only. The comparison with the lab's files is a second script
(prod_bars_compare.py), run from the working copy.

RUN FROM THE MAIN FOLDER. The working copy may not read production's address
(research/RULES.md). The reader used is the main folder's own
research/lab0/prod_read.py, which takes the one address from the main
folder's .env and nothing else from it.

    --count-only   a dry run: the statements a run would send. NO CALL.

    cd <the main folder>
    python .claude/worktrees/research-phase-1/research/workstreams/phase-1/prod_bars_read.py --count-only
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
OUT = HERE / "results" / "prod_bars_read.json"
TICKERS = ("Q", "SKYD", "CR", "SW")
SQL = "select date, open, high, low, close, volume, source, fetched_at from price_cache where ticker = :ticker order by date, source"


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
        print(f"DRY RUN, no call made. A run would send {len(TICKERS)} read-only statements to production, one a ticker:")
        for ticker in TICKERS:
            print(f"   {SQL}   [ticker = {ticker}]")
        guard.assert_scratch()
        return 0

    read_at = datetime.now(timezone.utc)
    folder = data_root() / "raw" / "prod_bars" / read_at.date().isoformat()
    folder.mkdir(parents=True, exist_ok=True)
    each, sent = {}, 0
    for ticker in TICKERS:
        rows = prod_read.fetch(SQL, {"ticker": ticker}, application_name="lab-phase1-decision-b")
        sent += 1
        plain = [{key: (value.isoformat() if hasattr(value, "isoformat") else value) for key, value in row.items()} for row in rows]
        text = json.dumps({"ticker": ticker, "read_at_utc": read_at.isoformat(), "statement": SQL, "rows": plain}, indent=1) + "\n"
        with open(folder / f"{ticker}.json", "x", encoding="utf-8", newline="\n") as handle:      # never over an earlier read
            handle.write(text)
        by_source: dict[str, dict] = {}
        for row in plain:
            got = by_source.setdefault(row["source"], {"rows": 0, "first_day": row["date"], "last_day": row["date"],
                                                         "first_fetched": row["fetched_at"], "last_fetched": row["fetched_at"]})
            got["rows"] += 1
            got["first_day"], got["last_day"] = min(got["first_day"], row["date"]), max(got["last_day"], row["date"])
            got["first_fetched"], got["last_fetched"] = min(got["first_fetched"], row["fetched_at"]), max(got["last_fetched"], row["fetched_at"])
        each[ticker] = {"rows": len(plain), "by_source": by_source, "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                        "saved_as": f"raw/prod_bars/{read_at.date().isoformat()}/{ticker}.json"}
        print(f"{ticker}: {len(plain)} stored bars | {by_source}")
    results.write_new(OUT, {"what_this_is": "production's stored daily bars for four tickers, read-only; counts, dates and hashes only",
                            "rule": "this script's docstring, committed before the read", "read_at_utc": read_at.isoformat(),
                            "statements_sent": sent, "statements_counted_beforehand": len(TICKERS), "statement": SQL,
                            "what_the_monthly_job_gets": "the bars production stores under the ticker (engine.price_history.ensure_cached, "
                                                         "get_history_df); Alpaca is asked only for business days the store lacks",
                            "alpaca_calls": 0, "each": each})
    guard.assert_scratch()
    print(f"statements sent: {sent} (counted beforehand: {len(TICKERS)}) | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
