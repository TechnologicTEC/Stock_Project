"""The new company's first close for each spin-off whose listed factor is under
1, and the engine's own spin-off factor from it (the owner's ruling of 7 Dec
2026, point 3: "remove the false factor and apply the engine's spin-off
factor from the new company's first close ... Dry run of the Alpaca pull
first. Where a first close can't be found, option 1 for that event,
listed."). Written and committed before it is run.

THE TERMS: spin_off_terms.csv, one row for each company handed out: the
parent's key and the listed day, the new company, its symbol and the rate,
each cited from the parent's own filing. (One symbol is not cited: SMTA.)

WHAT IS ASKED OF ALPACA: for each new symbol, ONE read-only call: its daily
bars as traded from seven days BEFORE the listed day to seven days after it,
asked as of seven days after the day so that the symbol means the company
that held it then. 17 symbols, 17 calls: SMTA was always one of the 17, and
its symbol is cited since 7 Dec from Spirit MTA REIT's own annual report.

THE CHECK ON EACH FIRST CLOSE (the owner, 7 Dec 2026: "Check each first close
falls on or just after the distribution date before using it"). Regular
trading in a new company begins on the listed day, the first day after the
distribution. So the FIRST BAR of the answer must be the listed day itself;
then that day's close is used. A first bar on any other day (earlier: the
symbol was someone else's or traded before; later: no close on the day)
gives NO factor, and the event is listed with that day.

WHAT IS WORKED OUT, nothing more: for each event the engine's own factor
(engine.spinoffs.factor's rule, for one or more companies handed out)

    parent's close / (parent's close + the sum of rate x new company's close)

on the listed day, from closes as traded: the parent's from the lab's own
raw file, the new company's from the answer. The rate is per share of the
parent AS IT STANDS ON THE DAY: where a one-for-three reverse split took
effect with the distribution (RRD, Hilton, DuPont) the filing's rate, which
is per old share, is three times as much per new share. THAT IS THE LEAD'S
READING and is for the owner with the numbers.
An event with a new company that fails the check is LISTED and gets no
factor: by his ruling the false factor is then taken out and nothing put in.
The rate per share on the day for the three mixed events is three times the
filing's (confirmed by the owner, 7 Dec); tests/research/test_lab_split_lists.py
checks that both orders give one factor.

Closes on one day are read. No price change, no return, no score. Nothing
is applied to any series here.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/spin_off_first_closes.py --dry-run
    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/spin_off_first_closes.py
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
OUT = HERE / "results" / "spin_off_first_closes.json"
TERMS = HERE / "spin_off_terms.csv"
REPO_RAW = HERE.parents[1] / "data" / "raw"
PULL = "phase1_spin_off_closes"
DAYS_BEFORE = DAYS_AFTER = 7


def main() -> int:
    with open(TERMS, encoding="utf-8", newline="") as handle:
        terms = list(csv.DictReader(handle))
    symbols = sorted({(row["new_symbol"], row["day"]) for row in terms})
    folder = paths.raw("alpaca", PULL)
    to_ask = [(symbol, day) for symbol, day in symbols if not (folder / f"{symbol}.json").is_file()]
    now = datetime.now(timezone.utc)
    print(f"events: {len({(row['key'], row['day']) for row in terms})} | new companies: {len(terms)} | symbols: {len(symbols)} | "
          f"calls to make now: {len(to_ask)} (one a symbol)")
    print(f"not cited from a filing: {[row['new_symbol'] for row in terms if not row['symbol_accession']]}")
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
                                          "research/workstreams/phase-1/spin_off_first_closes.py", entries=entries)
        if home.resolve() != folder.resolve():
            os.replace(recorded, home / manifest.MANIFEST)

    files = prices.default_files()
    events: dict[tuple, list] = {}
    for row in terms:
        events.setdefault((row["key"], row["day"]), []).append(row)
    out_rows = []
    for (key, day), given in sorted(events.items(), key=lambda item: item[0][1]):
        parent = {d.isoformat(): close for d, close, _ in prices.own_bars(key, files)}.get(day)
        parts, missing = [], []
        for row in given:
            path = folder / f"{row['new_symbol']}.json"
            bars = {r[0]: r[1] for r in json.loads(path.read_text(encoding="utf-8"))["rows"]} if path.is_file() else {}
            close = bars.get(day) if bars and min(bars) == day else None          # the check: its first bar is the listed day
            rate = split_lists._ratio(row["rate_per_share_after_the_day"])
            parts.append({"new_company": row["new_company"], "symbol": row["new_symbol"], "rate_in_the_filing": row["rate"],
                          "rate_per_share_after_the_day": rate, "close_on_the_day": close, "first_bar": min(bars) if bars else None})
            if close is None:
                missing.append(row["new_symbol"])
        factor = None
        if parent and not missing:
            factor = split_lists.spin_off_factor(parent, [(part["rate_per_share_after_the_day"], part["close_on_the_day"]) for part in parts])
        out_rows.append({"key": key, "day": day, "parents_close_on_the_day": parent, "handed_out": parts,
                         "no_first_close_for": missing, "the_engines_spin_off_factor": factor})
    results.write_new(OUT, {"run": engine_pin.stamp(), "what_this_is": "closes on one day and the factor they give; nothing is applied to a series",
                            "calls_made_this_run": made, "events": len(out_rows),
                            "with_a_factor": sum(row["the_engines_spin_off_factor"] is not None for row in out_rows),
                            "listed_with_none": [(row["key"], row["day"], row["no_first_close_for"]) for row in out_rows
                                                 if row["the_engines_spin_off_factor"] is None], "each": out_rows}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"calls made this run: {made}")
    for row in out_rows:
        handed = "; ".join(f"{p['symbol']} {p['close_on_the_day']} x {p['rate_per_share_after_the_day']:.4f}" for p in row["handed_out"])
        factor = f"{row['the_engines_spin_off_factor']:.4f}" if row["the_engines_spin_off_factor"] is not None else "NONE"
        print(f"   {row['key']:5s} {row['day']} parent {row['parents_close_on_the_day']} | {handed} | factor {factor}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main())
