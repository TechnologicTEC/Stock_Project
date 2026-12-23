"""THE DRY RUN for the first closes of the 23 spin-offs left "as is" (the owner, 7
Dec 2026: "compare the 23 left as is with the engine's factor. That needs
their first closes: a dry run with the call count, then my go"; 8 Dec: "the
dry run only. STOP for my go on the Alpaca pull."). Written and committed
before it is run. IT MAKES NO CALL AND READS NO KEY: the whole of it runs
inside research.lab.pull.no_network(). There is no pull in this script.

THE 23 are the rows of the table of fixes (split_list_fixes.csv) whose price
series is left "as is" and which are spin-offs: 23 rows, 22 events (the Dow
distribution of 2 April 2019 is under two keys, DD and DWDP).

WHAT A PULL NEEDS: the new company's symbol, cited from the parent's own
filing, and for the comparison its rate. One read-only Alpaca call a symbol:
its daily bars as traded from seven days before the listed day to seven days
after it, asked as of the later day (the rule of spin_off_first_closes.py).

THE TERMS: spin_off_terms_as_is.csv, in spin_off_terms.csv's columns, each
rate and each symbol cited from the parent's own filing. It was made with NO
CALL, from the filings already saved by the read of 7 Dec
(research/data/raw/edgar_phase1/filings_read): a row is there only where a
saved filing states both the rate and the symbol the new company trades
under. An event with no such sentence in the saved filings has NO ROW: a
symbol is never typed from memory. Those events are listed here, and their
symbols are still to be cited before their calls can be counted exactly.

WHAT IS COUNTED: the events; the events with cited terms and their symbols;
the calls a pull would make now (one a cited symbol with no saved answer);
the events with no cited symbol, each named.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/spin_off_as_is_dry_run.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())      # no key is read

import csv  # noqa: E402
from datetime import date, datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin, results  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "spin_off_as_is_dry_run.json"
TERMS = HERE / "spin_off_terms_as_is.csv"
FIXES = HERE / "split_list_fixes.csv"
PULL = "phase1_spin_off_closes"
DAYS_BEFORE = DAYS_AFTER = 7


def main() -> int:
    with open(FIXES, encoding="utf-8", newline="") as handle:
        as_is = [row for row in csv.DictReader(handle) if row["price_series"] == "as is" and "spin-off" in row["why"]]
    with open(TERMS, encoding="utf-8", newline="") as handle:
        terms = list(csv.DictReader(handle))
    rows = {(row["key"], row["day"]) for row in as_is}
    stray = sorted({(row["key"], row["day"]) for row in terms} - rows)
    if stray:
        print(f"STOP: the terms hold a row that is not one of the 23: {stray}")
        return 2
    events = {}                                     # one event may be under two keys: the same day and the same company handed out
    for row in as_is:
        events.setdefault((row["day"], row["why"].split(";")[0]), []).append(row["key"])
    cited = {(row["key"], row["day"]) for row in terms if row["new_symbol"] and row["symbol_accession"] and row["rate_accession"]}
    not_cited = [{"key": row["key"], "day": row["day"], "listed_factor": row["list_factor"], "what": row["why"]} for row in as_is
                 if (row["key"], row["day"]) not in cited]
    symbols = sorted({(row["new_symbol"], row["day"]) for row in terms})
    folder = paths.raw("alpaca", PULL)
    to_ask = [(symbol, day) for symbol, day in symbols if not (folder / f"{symbol}.json").is_file()]
    now = datetime.now(timezone.utc)
    events_not_cited = {(item["day"], item["what"].split(";")[0]) for item in not_cited}

    print(f"rows left as is that are spin-offs: {len(as_is)} | events: {len(events)}")
    print(f"with the rate and the symbol cited from a saved filing: {len(cited)} rows, {len(events) - len(events_not_cited)} events, {len(symbols)} symbols")
    for symbol, day in symbols:
        first, last = date.fromisoformat(day) - timedelta(days=DAYS_BEFORE), date.fromisoformat(day) + timedelta(days=DAYS_AFTER)
        print(f"   would ask {symbol:5s} as traded, {first} to {last}, as of the later day; its first bar must be {day}"
              + ("" if (symbol, day) in to_ask else "  (already saved: no call)"))
    print(f"CALLS A PULL WOULD MAKE NOW: {len(to_ask)} (one a cited symbol with no saved answer), read only")
    print(f"NO CITED SYMBOL in the saved filings: {len(not_cited)} rows, {len(events_not_cited)} events; at least one more call each once cited:")
    for item in not_cited:
        print(f"   {item['key']:5s} {item['day']} factor {item['listed_factor']} {item['what']}")
    print(f"now {now.astimezone(pull.NZ):%a %d %b %H:%M} NZ | inside the noon-to-midnight window: {pull.in_window(now)}")
    print("dry run: no key was read and no call was made")
    results.write_new(OUT, {
        "run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
        "what_this_is": "a dry run: no call made, no key read; the call count for the first closes of the spin-offs left as is",
        "rows_left_as_is_that_are_spin_offs": len(as_is), "events": len(events),
        "with_cited_terms": {"rows": len(cited), "events": len(events) - len(events_not_cited), "symbols": [f"{symbol} {day}" for symbol, day in symbols]},
        "calls_a_pull_would_make_now": len(to_ask), "would_ask": [f"{symbol} {day}" for symbol, day in to_ask],
        "no_cited_symbol_in_the_saved_filings": {"rows": len(not_cited), "events": len(events_not_cited), "each": not_cited},
        "calls_in_all_if_each_of_those_events_hands_out_one_company": len(to_ask) + len(events_not_cited)}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
