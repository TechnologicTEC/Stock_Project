"""The first closes of Varex and DT Midstream, the engine's factor from each,
and its comparison with the step the fully adjusted series carries. (the owner, 8
Dec 2026, that night: "Varex and DT Midstream: cite the symbols and pull first
closes (calls counted and shown first). Technip Energies: a known limit.")
Written and committed before it is run. THE CALLS ARE COUNTED BY --dry-run
AND SHOWN TO HIM; NONE IS MADE BEFORE HIS GO (research/RULES.md: a pull needs
its count shown and his go, unless his ruling names the count).

THE TWO EVENTS are spin-offs of WS00-H2016's window that are in NO list of
the lab's (results/steps_2016_2021_filings.json, read on 8 Dec): the
split-adjusted file carries no factor on the day, and the fully adjusted
file carries a step, Alpaca's own adjustment.
  VAR  30 January 2017  Varex Imaging (VREX), 0.4 of a share a Varian share
  DTE  1 July 2021      DT Midstream (DTM), one share for every two
THE TERMS: spin_off_terms_no_list.csv, the rate and the symbol each cited
from a filing with its sentence. Both symbols were read in filings saved on 8
Dec, with no call.

WHAT IS ASKED OF ALPACA, read only, bars as traded, one call an answer, as
spin_off_closes_by_rule.py asked on 8 Dec:
  THE FIRST ANSWER   30 days before the day to 7 days after, asked as of 7
                     days after
  THE SECOND ANSWER  30 days before the day to 14 days after, asked as of 14
                     days after. Not asked for a day from 2021 (DTM): there
                     SEC's dated ticker lists stand in its place.
  So: both answers for VREX (2) and one for DTM (1). 3 CALLS. An answer that
  is saved is not asked again. Each bar is saved with its open.

THE CHECK (research.lab.spin_off_rules.a_new_listing, tested; the rule as
the owner changed it that night): no bar with volume more than 20 trading days
before the listed day; a bar with no volume never counts; the listed day's
bar traded; before 2021 the two answers one series; from 2021 SEC's dated
lists carry the company's number, and only it, under the symbol. An event
that fails has NO factor and is listed with why.

THE FACTOR is the engine's own (research.lab.split_lists.spin_off_factor):
parent's close / (parent's close + rate x the new company's close), closes
as traded on the day, the parent's from the lab's own file.

SHOWN BESIDE IT: THE SERIES' OWN STEP, measured in the fully adjusted file
(the adjusted close over the close as traded, the day before against the
day), and the engine's factor times it, which is 1 where the two agree. THE
GAP DECIDES NOTHING (the owner, that night: "Wherever terms and a close are cited
and checked, the engine's factor is used, whatever the gap"). A cash dividend
of the parent that goes ex on the day would sit inside the step: the saved
list of cash dividends is read for one and it is said.

NOTHING IS APPLIED TO ANY SERIES and no table is changed here. Closes on
single days. No return, no score.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/spin_off_no_list_first_closes.py --dry-run
    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/spin_off_no_list_first_closes.py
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

from research.lab import calendar, engine_pin, prices, results, split_lists  # noqa: E402
from research.lab import spin_off_rules as rules  # noqa: E402
from research.lab0 import identity, manifest, past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "spin_off_no_list_first_closes.json"
TERMS = HERE / "spin_off_terms_no_list.csv"
REPO_RAW = HERE.parents[1] / "data" / "raw"
PULL = "phase1_spin_off_closes_no_list"
DIVIDENDS = "cash_dividends_2016-01-01_to_2026-11-30.json"
BEFORE, FIRST_AFTER, SECOND_AFTER = 30, 7, 14
SEC_LISTS_FROM = date(2021, 1, 1)
EXPECTED = (("VAR", "2017-01-30", "VREX"), ("DTE", "2021-07-01", "DTM"))
# What the pull's manifest says the bars are for. A name of its own since 11 Dec 2026, when big_steps_first_closes.py began to
# run this script's main() on its own terms table and pull folder; the words for this script's own two events are as they were.
WHAT_FOR = ("the first closes of Varex and DT Midstream (the owner, 8 Dec 2026), by "
            "research/workstreams/phase-1/spin_off_no_list_first_closes.py")


def the_terms() -> list[dict]:
    with open(TERMS, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def asks(terms: list[dict]) -> list[dict]:
    """Every answer the rule needs, one a call: {"symbol", "which", "first", "last", "asof", "path"}."""
    folder, out = paths.raw("alpaca", PULL), []
    for row in terms:
        at, symbol = date.fromisoformat(row["day"]), row["new_symbol"]
        out.append({"symbol": symbol, "which": "first", "first": at - timedelta(days=BEFORE), "last": at + timedelta(days=FIRST_AFTER),
                    "asof": at + timedelta(days=FIRST_AFTER), "path": folder / f"{symbol}.first.json"})
        if at < SEC_LISTS_FROM:
            out.append({"symbol": symbol, "which": "second", "first": at - timedelta(days=BEFORE), "last": at + timedelta(days=SECOND_AFTER),
                        "asof": at + timedelta(days=SECOND_AFTER), "path": folder / f"{symbol}.second.json"})
    return out


def market_days() -> list[date]:
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))          # the market's trading DAYS only; no price is read
    days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    return calendar.covered(days, last_price_day=prices.last_price_day(prices.default_files()))


def the_series_step(key: str, at: date, files) -> dict | None:
    """The step the FULLY ADJUSTED file carries on the day and the split-adjusted file's beside it: the close as
    traded over the adjusted close, the day before against the day."""
    holder = next(((piece, raw_rows, own) for piece, raw_rows, own in prices._own_pieces(key, files) if at in own), None)
    if holder is None:
        return None
    piece, raw_rows, own = holder
    raw = {date.fromisoformat(row[0]): float(row[1]) for row in raw_rows}
    before = max(d for d in own if d < at)
    out = {"the_day_before": before.isoformat(), "parents_close_the_day_before": raw[before], "parents_close_on_the_day": raw[at]}
    for kind, name in (("all", "fully_adjusted_step"), ("split", "split_adjusted_step")):
        got = {date.fromisoformat(row[0]): float(row[1])
               for row in prices._load({"first": files.first, "earlier": files.earlier}[piece], kind, key)["rows"] if row[1]}
        out[name] = (raw[before] / got[before]) / (raw[at] / got[at])
    return out


def main() -> int:
    terms = the_terms()
    if tuple((row["key"], row["day"], row["new_symbol"]) for row in terms) != EXPECTED:
        print(f"STOP: the terms are not the two events this script was written for. Nothing is asked.")
        return 2
    uncited = [row["new_symbol"] for row in terms if not row["rate_accession"] or not row["symbol_accession"]]
    if uncited:
        print(f"STOP: the rate or the symbol is not cited for {uncited}. Nothing is asked.")
        return 2
    wanted = asks(terms)
    to_ask = [ask for ask in wanted if not ask["path"].is_file()]
    now = datetime.now(timezone.utc)
    print(f"events: {len(terms)} | symbols: {len({row['new_symbol'] for row in terms})} | answers the rule needs: {len(wanted)} | "
          f"calls to make now: {len(to_ask)} (one an answer)")
    print(f"now {now.astimezone(pull.NZ):%a %d %b %H:%M} NZ | inside the noon-to-midnight window: {pull.in_window(now)}")
    if DRY_RUN:
        for ask in to_ask:
            print(f"   would ask {ask['symbol']:5s} the {ask['which']:6s} answer: as traded, {ask['first']} to {ask['last']}, as of {ask['asof']}")
        print("dry run: no key was read and no call was made")
        return 0

    made = 0
    folder = paths.raw("alpaca", PULL)
    if to_ask:
        if not pull.in_window(now):
            print("outside the window: nothing asked")
            return 3
        from engine.data_sources import alpaca_client

        client = alpaca_client._data_client()
        pacer = pull.Pacer()
        folder.mkdir(parents=True, exist_ok=True)
        for ask in to_ask:
            if not pull.in_window(datetime.now(timezone.utc)):
                print("the window closed part-way")
                break
            pacer.wait()
            frame = past_prices.plain_bars(pull.alpaca_symbol(ask["symbol"]), ask["first"], ask["last"], client, adjustment="raw", asof=ask["asof"])
            rows = [[d.isoformat(), float(row.close), float(row.volume), float(row.open)] for d, row in frame.iterrows()]
            partial = ask["path"].with_name(ask["path"].name + ".part")
            partial.write_text(json.dumps({"symbol": ask["symbol"], "which": ask["which"], "asked_from": ask["first"].isoformat(),
                                           "asked_to": ask["last"].isoformat(), "asof": ask["asof"].isoformat(), "adjustment": "raw",
                                           "columns": ["day", "close", "volume", "open"], "rows": rows}), encoding="utf-8")
            os.replace(partial, ask["path"])
            print(f"   {ask['symbol']:5s} {ask['which']:6s} {len(rows)} bars, first {rows[0][0] if rows else None}, last {rows[-1][0] if rows else None}", flush=True)
        made = pacer.calls
        home = REPO_RAW / "alpaca" / PULL
        home.mkdir(parents=True, exist_ok=True)
        entries = [{"file": path.name, "rows": len(json.loads(path.read_text(encoding="utf-8"))["rows"]),
                    "query": "StockBarsRequest(adjustment=raw, 30 days before the day to 7 or 14 days after, asof the later day)"}
                   for path in sorted(folder.glob("*.json")) if path.name != manifest.MANIFEST]
        recorded = manifest.record(folder, pulled_at=datetime.now(timezone.utc),
                                   source=f"Alpaca daily bars as traded, read only, for {WHAT_FOR}",
                                   entries=entries)
        if home.resolve() != folder.resolve():
            os.replace(recorded, home / manifest.MANIFEST)
    not_saved = [f"{ask['symbol']} {ask['which']}" for ask in wanted if not ask["path"].is_file()]
    if not_saved:
        print(f"STOP: not every answer is saved ({not_saved}). Nothing is worked out.")
        return 4

    answers = {(ask["symbol"], ask["which"]): json.loads(ask["path"].read_text(encoding="utf-8"))["rows"] for ask in wanted}
    days, files = market_days(), prices.default_files()
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))
    listed = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", DIVIDENDS)).read_text(encoding="utf-8"))["rows"]
    out_rows = []
    for row in terms:
        key, day, symbol = row["key"], row["day"], row["new_symbol"]
        at, rate = date.fromisoformat(day), split_lists._ratio(row["rate_per_share_after_the_day"])
        first, second = answers[(symbol, "first")], answers.get((symbol, "second"))
        sec_lists = identity.cik_at(symbol, at, at, history) if at >= SEC_LISTS_FROM else None
        judged = rules.a_new_listing(first, second, at, days, sec_lists=sec_lists, number=row["cik"] or None)
        step = the_series_step(key, at, files)
        parent = step["parents_close_on_the_day"] if step else None
        factor = split_lists.spin_off_factor(parent, [(rate, judged["close_on_the_day"])]) if judged["passes"] and parent else None
        series_step = step["fully_adjusted_step"] if step else None
        product = factor * series_step if factor is not None and series_step else None
        out_rows.append({"key": key, "day": day, "symbol": symbol, "new_company": row["new_company"], "rate": rate, "rate_in_the_filing": row["rate"],
                         "rate_accession": row["rate_accession"], "symbol_accession": row["symbol_accession"],
                         "the_companys_bar_on_the_day": judged["bar"], "the_check": {k: v for k, v in judged.items() if k != "bar"},
                         "sec_lists": sec_lists, "the_series": step, "the_engines_spin_off_factor": factor,
                         "the_series_own_factor_one_over_its_step": 1.0 / series_step if series_step else None,
                         "the_engines_factor_times_the_series_step": product, "gap": abs(product - 1.0) if product is not None else None,
                         "a_cash_dividend_of_the_parent_on_the_day": [r["rate"] for r in listed if r["symbol"] == key and str(r["ex_date"])[:10] == day]})
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "closes on one day, the factor they give and its comparison with the series' own step; nothing is "
                                            "applied to a series and no table is changed",
                            "calls_made_this_run": made, "answers": len(wanted), "events": len(out_rows),
                            "with_a_factor": sum(row["the_engines_spin_off_factor"] is not None for row in out_rows),
                            "no_factor": [(row["key"], row["day"], row["the_check"]["why_not"]) for row in out_rows if row["the_engines_spin_off_factor"] is None],
                            "each": out_rows}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"calls made this run: {made}")
    for row in out_rows:
        bar, check = row["the_companys_bar_on_the_day"], row["the_check"]
        shown = f"{row['symbol']} close {bar['close']} volume {bar['volume']:.0f} open {bar['open']}" if bar else f"{row['symbol']} no bar"
        early = check["early"]
        note = (f"bars with volume before the day {early['bars_before_the_listed_day']} (furthest {early['trading_days_before_the_listed_day']} "
                f"trading days), with no volume {early['bars_with_no_volume_before_the_listed_day']} | {check['identity']}")
        if row["the_engines_spin_off_factor"] is None:
            print(f"   {row['key']:5s} {row['day']} | {shown} | {note} | NO FACTOR: {check['why_not']}")
            continue
        print(f"   {row['key']:5s} {row['day']} parent {row['the_series']['parents_close_on_the_day']} | {shown} x {row['rate']:.4f} | {note} | the engine's "
              f"factor {row['the_engines_spin_off_factor']:.4f} | the series' own {row['the_series_own_factor_one_over_its_step']:.4f} | product "
              f"{row['the_engines_factor_times_the_series_step']:.4f} | gap {100 * row['gap']:.2f}% | a dividend of the parent that day: "
              f"{row['a_cash_dividend_of_the_parent_on_the_day'] or 'none'}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main())
