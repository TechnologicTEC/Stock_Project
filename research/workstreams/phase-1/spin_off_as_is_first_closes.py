"""The new company's first close for each spin-off left "as is" that has cited
terms, the engine's own spin-off factor from it, and THE COMPARISON with the
factor the adjusted series carries. (the owner, 7 Dec 2026: "compare the 23 left
as is with the engine's factor. That needs their first closes: a dry run with
the call count, then my go"; 8 Dec: "Yes to the 9 Alpaca calls, noon to
midnight NZ, then the comparison; bring any that differ by more than 1%.")
Written and committed before it is run. The dry run was made on 8 Dec
(results/spin_off_as_is_dry_run.json): 9 calls.

THE TERMS: spin_off_terms_as_is.csv, one row for each company handed out: the
parent's key and the listed day, the new company, its symbol and the rate,
each cited from a filing with its sentence. An event with no cited symbol has
no row and is not asked for.

WHAT IS ASKED OF ALPACA, by the rule of spin_off_first_closes.py: for each
new symbol, ONE read-only call: its daily bars as traded from seven days
BEFORE the listed day to seven days after it, asked as of seven days after
the day so that the symbol means the company that held it then. A symbol
whose answer is saved is not asked again.

THE CHECK ON EACH FIRST CLOSE (the owner, 7 Dec 2026): the FIRST BAR of the answer
must be the listed day itself; then that day's close is used. A first bar on
any other day gives NO factor, and the event is listed with that day.

THE COMPARISON, registered before any close was read (registry phase-1.yaml,
how_a_spin_offs_factor_is_compared). For each event:
  THE ENGINE'S FACTOR   parent's close / (parent's close + the sum of rate x
                        new company's close) on the listed day, closes as
                        traded (research.lab.split_lists.spin_off_factor)
  THE SERIES' FACTOR    one over the table's list_factor
                        (split_list_fixes.csv): what the adjusted series
                        multiplies the closes before the day by
They DIFFER BY MORE THAN 1% when the engine's factor times the list factor is
under 0.99 or over 1.01. Every event is shown; those that differ are brought
to the owner. NOTHING IS APPLIED TO ANY SERIES and no ruling is made here.

Closes on one day are read. No price change, no return, no score.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/spin_off_as_is_first_closes.py --dry-run
    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/spin_off_as_is_first_closes.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

DRY_RUN = "--dry-run" in sys.argv

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

if DRY_RUN:
    guard.use_scratch(paths.scratch_db())      # no keys are read for a dry run
else:
    pull.start_up()

import csv  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
from datetime import date, datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin, prices, results, split_lists  # noqa: E402
from research.lab0 import manifest, past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "spin_off_as_is_first_closes.json"
TERMS = HERE / "spin_off_terms_as_is.csv"
FIXES = HERE / "split_list_fixes.csv"
REPO_RAW = HERE.parents[1] / "data" / "raw"
PULL = "phase1_spin_off_closes"
DAYS_BEFORE = DAYS_AFTER = 7
DIFFERS_BEYOND = 0.01


def main() -> int:
    with open(TERMS, encoding="utf-8", newline="") as handle:
        terms = list(csv.DictReader(handle))
    with open(FIXES, encoding="utf-8", newline="") as handle:
        as_is = {(row["key"], row["day"]): row for row in csv.DictReader(handle) if row["price_series"] == "as is" and "spin-off" in row["why"]}
    stray = sorted({(row["key"], row["day"]) for row in terms} - set(as_is))
    if stray:
        print(f"STOP: the terms hold a row that is not a spin-off left as is: {stray}")
        return 2
    symbols = sorted({(row["new_symbol"], row["day"]) for row in terms})
    folder = paths.raw("alpaca", PULL)
    to_ask = [(symbol, day) for symbol, day in symbols if not (folder / f"{symbol}.json").is_file()]
    now = datetime.now(timezone.utc)
    print(f"spin-offs left as is: {len(as_is)} rows | with cited terms: {len({(row['key'], row['day']) for row in terms})} rows, "
          f"{len(terms)} companies handed out, {len(symbols)} symbols | calls to make now: {len(to_ask)} (one a symbol)")
    print(f"not cited from a filing: {[row['new_symbol'] for row in terms if not row['symbol_accession'] or not row['rate_accession']]}")
    print(f"now {now.astimezone(pull.NZ):%a %d %b %H:%M} NZ | inside the noon-to-midnight window: {pull.in_window(now)}")
    if DRY_RUN:
        for symbol, day in to_ask:
            print(f"   would ask {symbol:5s} as traded, {date.fromisoformat(day) - timedelta(days=DAYS_BEFORE)} to "
                  f"{date.fromisoformat(day) + timedelta(days=DAYS_AFTER)}, as of the later day; its first bar must be {day}")
        print("dry run: no key was read and no call was made")
        return 0

    made = 0
    if to_ask:
        if not pull.in_window(now):
            print("outside the window: nothing asked")
            return 3
        from engine.data_sources import alpaca_client

        client = alpaca_client._data_client()
        pacer = pull.Pacer()
        folder.mkdir(parents=True, exist_ok=True)
        for symbol, day in to_ask:
            if not pull.in_window(datetime.now(timezone.utc)):
                print("the window closed part-way")
                break
            first, last = date.fromisoformat(day) - timedelta(days=DAYS_BEFORE), date.fromisoformat(day) + timedelta(days=DAYS_AFTER)
            pacer.wait()
            frame = past_prices.plain_bars(pull.alpaca_symbol(symbol), first, last, client, adjustment="raw", asof=last)
            rows = [[d.isoformat(), float(row.close), float(row.volume)] for d, row in frame.iterrows()]
            partial = folder / f"{symbol}.json.part"
            partial.write_text(json.dumps({"symbol": symbol, "asked_from": day, "asked_to": last.isoformat(), "asof": last.isoformat(),
                                           "adjustment": "raw", "rows": rows}), encoding="utf-8")
            os.replace(partial, folder / f"{symbol}.json")
            print(f"   {symbol:5s} {len(rows)} bars, first {rows[0][0] if rows else None}", flush=True)
        made = pacer.calls
        home = REPO_RAW / "alpaca" / PULL
        home.mkdir(parents=True, exist_ok=True)
        entries = [{"file": path.name, "rows": len(json.loads(path.read_text(encoding="utf-8"))["rows"]),
                    "query": "StockBarsRequest(adjustment=raw, 7 days before the listed day to 7 days after, asof the later day)"}
                   for path in sorted(folder.glob("*.json")) if path.name != manifest.MANIFEST]
        recorded = manifest.record(folder, pulled_at=datetime.now(timezone.utc),
                                   source="Alpaca daily bars as traded for the companies handed out in spin-offs, read only, by "
                                          "research/workstreams/phase-1/spin_off_first_closes.py and spin_off_as_is_first_closes.py",
                                   entries=entries)
        if home.resolve() != folder.resolve():
            os.replace(recorded, home / manifest.MANIFEST)

    files = prices.default_files()
    events: dict[tuple, list] = {}
    for row in terms:
        events.setdefault((row["key"], row["day"]), []).append(row)
    out_rows = []
    for (key, day), given in sorted(events.items(), key=lambda item: (item[0][1], item[0][0])):
        parent = {d.isoformat(): close for d, close, _ in prices.own_bars(key, files)}.get(day)
        parts, missing = [], []
        for row in given:
            path = folder / f"{row['new_symbol']}.json"
            bars = {r[0]: r[1] for r in json.loads(path.read_text(encoding="utf-8"))["rows"]} if path.is_file() else {}
            close = bars.get(day) if bars and min(bars) == day else None          # the check: its first bar is the listed day
            rate = split_lists._ratio(row["rate_per_share_after_the_day"])
            parts.append({"new_company": row["new_company"], "symbol": row["new_symbol"], "rate_in_the_filing": row["rate"],
                          "rate_per_share_after_the_day": rate, "close_on_the_day": close, "first_bar": min(bars) if bars else None,
                          "bars_in_the_answer": len(bars)})
            if close is None:
                missing.append(row["new_symbol"])
        factor = None
        if parent and not missing:
            factor = split_lists.spin_off_factor(parent, [(part["rate_per_share_after_the_day"], part["close_on_the_day"]) for part in parts])
        list_factor = float(as_is[(key, day)]["list_factor"])
        product = None if factor is None else factor * list_factor
        out_rows.append({"key": key, "day": day, "what": as_is[(key, day)]["why"], "parents_close_on_the_day": parent, "handed_out": parts,
                         "no_first_close_for": missing, "the_engines_spin_off_factor": factor,
                         "list_factor": list_factor, "the_series_factor_one_over_it": 1.0 / list_factor,
                         "the_engines_factor_times_the_list_factor": product,
                         "differs_by_more_than_1pct": None if product is None else bool(abs(product - 1.0) > DIFFERS_BEYOND)})
    differ = [row for row in out_rows if row["differs_by_more_than_1pct"]]
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring and registry phase-1.yaml (how_a_spin_offs_factor_is_compared), "
                                                               "both committed before the run",
                            "what_this_is": "closes on one day, the factor they give and its comparison with the series' own; nothing is applied to a series",
                            "calls_made_this_run": made, "events": len(out_rows),
                            "with_a_factor": sum(row["the_engines_spin_off_factor"] is not None for row in out_rows),
                            "listed_with_none": [(row["key"], row["day"], row["no_first_close_for"]) for row in out_rows
                                                 if row["the_engines_spin_off_factor"] is None],
                            "differ_by_more_than_1pct": [(row["key"], row["day"]) for row in differ],
                            "spin_offs_left_as_is_with_no_cited_terms": sorted(f"{key} {day}" for key, day in set(as_is) - set(events)),
                            "each": out_rows}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"calls made this run: {made}")
    for row in out_rows:
        handed = "; ".join(f"{p['symbol']} {p['close_on_the_day']} x {p['rate_per_share_after_the_day']:.4f} (first bar {p['first_bar']})" for p in row["handed_out"])
        if row["the_engines_spin_off_factor"] is None:
            print(f"   {row['key']:5s} {row['day']} parent {row['parents_close_on_the_day']} | {handed} | NO FACTOR")
            continue
        print(f"   {row['key']:5s} {row['day']} parent {row['parents_close_on_the_day']} | {handed} | the engine's factor "
              f"{row['the_engines_spin_off_factor']:.4f} | the series' {row['the_series_factor_one_over_it']:.4f} | product "
              f"{row['the_engines_factor_times_the_list_factor']:.4f} | {'DIFFERS by more than 1%' if row['differs_by_more_than_1pct'] else 'within 1%'}")
    print(f"differ by more than 1%: {[(row['key'], row['day']) for row in differ]}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main())
