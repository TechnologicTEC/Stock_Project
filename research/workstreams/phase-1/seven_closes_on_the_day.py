"""The close on the day of the five COMPANIES THAT ALREADY TRADE and were
handed out in a spin-off no list holds (Wabtec on GE's day of 25 February
2019; BellRing, Warner Bros. Discovery, Nextracker and Waters among the 7
read further on 11 Dec 2026), the engine's factor from each, and its
comparison with the step the fully adjusted series carries. (the owner, 12 Dec
2026: "The nine Alpaca calls: go. Dry runs with their counts first.")
Written and committed before it is run. THE CALLS ARE COUNTED BY --dry-run
AND WRITTEN DOWN BEFORE ANY IS MADE.

THE EVENTS are the rows of spin_off_terms_seven_trading.csv, each rate cited
from a saved filing with its sentence (seven_spin_offs_terms.py,
results/seven_spin_offs_terms.json). If the table's rows are not the five
named below, STOP.
  GE    25 February 2019  Wabtec (WAB), "approximately 0.005403" of a share
  POST  11 March 2022     BellRing Brands (BRBR), 1.267788
  T     11 April 2022     Warner Bros. Discovery (WBD), 0.241917
  FLEX  3 January 2024    Nextracker (NXT), 1 x 0.174185
  BDX   10 February 2026  Waters (WAT), 1 x 0.135343148384084

THE RULE (the owner, 8 Dec 2026, of a company that already trades and is handed
out): "its close on the distribution day times the cited shares per parent
share."

WHAT IS ASKED OF ALPACA, read only, bars as traded, one call an answer, as
spin_off_closes_by_rule.py asked on 8 Dec:
  THE FIRST ANSWER   30 days before the day to 7 days after, asked as of 7
                     days after
  THE SECOND ANSWER  30 days before the day to 14 days after, asked as of 14
                     days after. Asked only for a day before 2021 (WAB):
                     from 2021 SEC's dated ticker lists stand in its place.
  So: both answers for WAB (2) and one each for BRBR, WBD, NXT and WAT (4).
  6 CALLS. An answer that is saved is not asked again. Each bar is saved
  with its open.

THE CHECK (research.lab.spin_off_rules.already_trades, tested): the
company's bar on the day traded (volume above zero); before 2021 the two
answers are one series; from 2021 SEC's dated lists carry the company's
number, and only it, under the symbol. An event that fails has NO factor and
is listed with why. THE DRY RUN SHOWS, from the lists on disk, what SEC's
dated lists carry under each symbol around its day, so that a call is not
made for an event that cannot pass.

THE FACTOR is the engine's own (research.lab.split_lists.spin_off_factor):
parent's close / (parent's close + rate x the company's close), closes as
traded on the day, the parent's from the lab's own file.

SHOWN BESIDE IT, as spin_off_no_list_first_closes.py shows it: THE SERIES'
OWN STEP, measured in the fully adjusted file, and the engine's factor times
it, which is 1 where the two agree. THE GAP DECIDES NOTHING (the owner, 8 Dec:
"Wherever terms and a close are cited and checked, the engine's factor is
used, whatever the gap"). A cash dividend of the parent that goes ex on the
day would sit inside the step: the saved list is read for one and it is
said. ALSO SHOWN, with no pass mark: where the company is itself a key of
the lab with an own bar that day, that bar's close beside the answer's (two
levels of one day).

NOTHING IS APPLIED TO ANY SERIES and no table is changed here. Closes on
single days. No return, no score.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/seven_closes_on_the_day.py --dry-run
    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/seven_closes_on_the_day.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import spin_off_no_list_first_closes as base  # noqa: E402  (a dry run starts on the scratch database and reads no key; a run starts as a pull)

import csv  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
from datetime import date, datetime, timedelta, timezone  # noqa: E402

from research.lab import engine_pin, paths, prices, pull, results, split_lists  # noqa: E402
from research.lab import spin_off_rules as rules  # noqa: E402
from research.lab0 import guard, identity, manifest, past_prices  # noqa: E402

DRY_RUN = base.DRY_RUN
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "seven_closes_on_the_day.json"
TERMS = HERE / "spin_off_terms_seven_trading.csv"
REPO_RAW = HERE.parents[1] / "data" / "raw"
PULL = "phase1_spin_off_closes_seven_trading"
BEFORE, FIRST_AFTER, SECOND_AFTER = base.BEFORE, base.FIRST_AFTER, base.SECOND_AFTER
SEC_LISTS_FROM = base.SEC_LISTS_FROM
EXPECTED = (("GE", "2019-02-25", "WAB"), ("POST", "2022-03-11", "BRBR"), ("T", "2022-04-11", "WBD"), ("FLEX", "2024-01-03", "NXT"),
            ("BDX", "2026-02-10", "WAT"))
WHAT_FOR = ("the close on the day of five companies that already traded and were handed out in a spin-off no list holds (the owner, 8 and 12 Dec "
            "2026), by research/workstreams/phase-1/seven_closes_on_the_day.py")


def the_terms() -> list[dict]:
    with open(TERMS, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def asks(terms: list[dict]) -> list[dict]:
    """Every answer the rule needs, one a call: {"symbol", "which", "first", "last", "asof", "path"}."""
    folder, out = paths.raw("alpaca", PULL), []
    for row in terms:
        at, symbol = date.fromisoformat(row["day"]), row["symbol"]
        out.append({"symbol": symbol, "which": "first", "first": at - timedelta(days=BEFORE), "last": at + timedelta(days=FIRST_AFTER),
                    "asof": at + timedelta(days=FIRST_AFTER), "path": folder / f"{symbol}.first.json"})
        if at < SEC_LISTS_FROM:
            out.append({"symbol": symbol, "which": "second", "first": at - timedelta(days=BEFORE), "last": at + timedelta(days=SECOND_AFTER),
                        "asof": at + timedelta(days=SECOND_AFTER), "path": folder / f"{symbol}.second.json"})
    return out


def the_labs_own_close(symbol: str, at: date, files) -> float | None:
    """The close as traded of the lab's own key `symbol` on the day, where it has an own bar then; else None."""
    try:
        own = {day: close for day, close, _ in prices.own_bars(symbol, files)}
    except (FileNotFoundError, ValueError, KeyError, TypeError):
        return None
    return own.get(at)


def main() -> int:
    terms = the_terms()
    if tuple((row["key"], row["day"], row["symbol"]) for row in terms) != EXPECTED:
        print("STOP: the terms are not the five events this script was written for. Nothing is asked.")
        return 2
    uncited = [row["symbol"] for row in terms if not row["rate_accession"] or not (row["symbol_accession"] or row["symbol_source"]) or not row["cik"]]
    if uncited:
        print(f"STOP: the rate, the symbol's source or the company's number is missing for {uncited}. Nothing is asked.")
        return 2
    wanted = asks(terms)
    to_ask = [ask for ask in wanted if not ask["path"].is_file()]
    now = datetime.now(timezone.utc)
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))
    lists_say = {}
    for row in terms:
        at = date.fromisoformat(row["day"])
        lists_say[(row["key"], row["day"])] = identity.cik_at(row["symbol"], at, at, history) if at >= SEC_LISTS_FROM else None
    print(f"events: {len(terms)} | symbols: {len({row['symbol'] for row in terms})} | answers the rule needs: {len(wanted)} | "
          f"calls to make now: {len(to_ask)} (one an answer)")
    print(f"now {now.astimezone(pull.NZ):%a %d %b %H:%M} NZ | inside the noon-to-midnight window: {pull.in_window(now)}")
    for row in terms:
        found = lists_say[(row["key"], row["day"])]
        if found is None:
            print(f"   {row['key']:5s} {row['day']} {row['symbol']:5s} before 2021: two answers, asked as of two days")
        else:
            only = set(found["ciks"]) == {row["cik"]}
            print(f"   {row['key']:5s} {row['day']} {row['symbol']:5s} SEC's dated lists around the day: {found['ciks']} of {found['copies_in_span']} "
                  f"copies | its number {row['cik']}, and only it: {only}")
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
    files = prices.default_files()
    listed = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", base.DIVIDENDS)).read_text(encoding="utf-8"))["rows"]
    out_rows = []
    for row in terms:
        key, day, symbol = row["key"], row["day"], row["symbol"]
        at, rate = date.fromisoformat(day), split_lists._ratio(row["rate"])
        first, second = answers[(symbol, "first")], answers.get((symbol, "second"))
        sec_lists = lists_say[(key, day)]
        judged = rules.already_trades(first, second, at, sec_lists=sec_lists, number=row["cik"])
        step = base.the_series_step(key, at, files)
        parent = step["parents_close_on_the_day"] if step else None
        factor = split_lists.spin_off_factor(parent, [(rate, judged["close_on_the_day"])]) if judged["passes"] and parent else None
        series_step = step["fully_adjusted_step"] if step else None
        product = factor * series_step if factor is not None and series_step else None
        own_close = the_labs_own_close(symbol, at, files)
        out_rows.append({"key": key, "day": day, "symbol": symbol, "company": row["company"], "rate": rate, "rate_in_the_table": row["rate"],
                         "rate_is_approximate": row["rate_is_approximate"] == "yes", "second_rate": row["second_rate"] or None,
                         "rate_accession": row["rate_accession"], "symbol_accession": row["symbol_accession"] or None,
                         "symbol_source": row["symbol_source"], "cik": row["cik"],
                         "the_companys_bar_on_the_day": judged["bar"], "the_check": {k: v for k, v in judged.items() if k != "bar"},
                         "sec_lists": sec_lists, "the_series": step, "the_engines_spin_off_factor": factor,
                         "the_series_own_factor_one_over_its_step": 1.0 / series_step if series_step else None,
                         "the_engines_factor_times_the_series_step": product, "gap": abs(product - 1.0) if product is not None else None,
                         "a_cash_dividend_of_the_parent_on_the_day": [r["rate"] for r in listed if r["symbol"] == key and str(r["ex_date"])[:10] == day],
                         "NOT_A_CHECK": {"the_labs_own_close_of_the_symbol_on_the_day": own_close,
                                         "the_answers_close_on_the_day": judged["bar"]["close"] if judged["bar"] else None}})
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
        bar, check, beside = row["the_companys_bar_on_the_day"], row["the_check"], row["NOT_A_CHECK"]
        shown = f"{row['symbol']} close {bar['close']} volume {bar['volume']:.0f} open {bar['open']}" if bar else f"{row['symbol']} no bar"
        if row["the_engines_spin_off_factor"] is None:
            print(f"   {row['key']:5s} {row['day']} | {shown} | NO FACTOR: {check['why_not']}")
            continue
        print(f"   {row['key']:5s} {row['day']} parent {row['the_series']['parents_close_on_the_day']} | {shown} x {row['rate']:.6f} | {check['identity']} | "
              f"the engine's factor {row['the_engines_spin_off_factor']:.4f} | the series' own {row['the_series_own_factor_one_over_its_step']:.4f} | "
              f"product {row['the_engines_factor_times_the_series_step']:.4f} | gap {100 * row['gap']:.2f}% | a dividend of the parent that day: "
              f"{row['a_cash_dividend_of_the_parent_on_the_day'] or 'none'} | beside: the lab's own close of {row['symbol']} that day "
              f"{beside['the_labs_own_close_of_the_symbol_on_the_day']}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main())
