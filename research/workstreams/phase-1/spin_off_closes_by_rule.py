"""The closes the owner's two rules of 8 Dec 2026 need, the engine's factor from
each, and its comparison with the series' own. Written and committed before
it is run. Registered first: research/registry/phase-1.yaml,
decisions_added_8_dec_2026_evening (bars_before_the_listed_day,
a_company_that_already_trades_is_handed_out, the_calls_a_rule_needs) and
research/CHANGELOG.md ("a fresh session, 5:30pm").

RULE 5, A NEW COMPANY WITH BARS BEFORE ITS LISTED DAY. "Bars up to 10 trading
days before the listed day are taken as trading in the shares before issue
and ignored. The listed day's close is used if it passes the identity rule.
That applies to PKY, BHF, DOW and Emergent's Aptevo."
  CUZ   7 October 2016   New Parkway (PKY), 1 for 8
  MET   7 August 2017    Brighthouse (BHF), 1 for 11
  DD and DWDP, 2 April 2019   Dow (DOW), 1 for 3
  EBS   1 August 2016    Aptevo (APVO), 1 for 2
  HSIC  8 February 2019  Covetrus (CVET), "approximately 0.4": a new listing
        whose rate is an expectation to one figure (read 8 Dec). Its close
        is asked so that the owner has the figure. Its row is NOT moved by this.

RULE 7, A COMPANY THAT ALREADY TRADES IS HANDED OUT. "its close on the
distribution day times the cited shares per parent share."
  HPE   3 April 2017     DXC, "approximately 0.086"
  HPE   1 September 2017 Micro Focus ADSs (MFGP), 0.13732611
  FMC   4 March 2019     Livent (LTHM), 0.935301
  DELL  2 November 2021  VMware (VMW), 0.440626
  (TT, 2 March 2020: no rate is cited, so nothing is asked.)

WHAT IS ASKED OF ALPACA, read only, bars as traded, one call an answer:
  THE FIRST ANSWER   PKY, BHF, DOW and APVO have one saved (7 and 8 Dec:
                     seven days before the day to seven after, asked as of
                     seven days after). For every other symbol: 30 days
                     before the day to 7 days after, asked as of 7 days
                     after.
  THE SECOND ANSWER  30 days before the day to 14 days after, asked as of 14
                     days after: another day the symbol meant the company,
                     and a window long enough to show a bar more than 10
                     trading days before the listed day. Not asked for a day
                     from 2021 (VMW): there SEC's dated ticker lists stand in
                     its place.
  So: second answers for PKY, BHF, DOW, APVO (4); both answers for CVET, DXC,
  MFGP and LTHM (8); one for VMW (1). 13 CALLS. An answer that is saved is
  not asked again. Each bar is saved with its open, which the earlier
  answers did not keep.

THE CHECKS (research.lab.spin_off_rules, tested):
  a new listing        no bar of either answer more than 10 trading days
                       before the listed day (the market's own days); the
                       listed day's bar traded, volume above zero, in both;
                       the two answers one series on the days they share
  a company that       its bar on the day traded; before 2021 the two
  already trades       answers one series; from 2021 SEC's dated lists carry
                       its number, and only it, under the symbol
An event that fails a check has NO factor and is listed with why.

THE FACTOR is the engine's own (research.lab.split_lists.spin_off_factor):
parent's close / (parent's close + rate x the company's close), closes as
traded on the day, the parent's from the lab's own file.

THE COMPARISON, as registered on 8 Dec (how_a_spin_offs_factor_is_compared):
the engine's factor times the table's listed factor is 1 where the two
agree. THE GAP is its distance from 1. A GAP THAT READS 5.5% OR MORE to one
decimal place is NOT TAKEN ON TRUST (the owner on PKY: "a 5.5% gap is too big to
take on trust"; the lead's reading, written before any of these closes was
read): that row is not moved and is brought to him. Emergent's listed factor
(0.5) was ruled a false one on 7 Dec, so there is no series' own factor to
compare its engine's factor with.

SHOWN BESIDE, NOT A CHECK AND NOT A FINDING: the new company's open on the
day, and the price of it that the series' own factor would imply IF that
factor had been worked out from the parent's close the day before (parent's
close the day before x (1 - one over the listed factor) / the rate). Two
price levels; no price change of one series is read.

NOTHING IS APPLIED TO ANY SERIES and no row of the table is changed here.
Closes on single days. No return, no score.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/spin_off_closes_by_rule.py --dry-run
    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/spin_off_closes_by_rule.py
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
OUT = HERE / "results" / "spin_off_closes_by_rule.json"
FIXES = HERE / "split_list_fixes.csv"
REPO_RAW = HERE.parents[1] / "data" / "raw"
FIRST_PULL = "phase1_spin_off_closes"                # the first answers of 7 and 8 Dec
PULL = "phase1_spin_off_closes_by_rule"
BEFORE, FIRST_AFTER, SECOND_AFTER = 30, 7, 14
SEC_LISTS_FROM = date(2021, 1, 1)
# (parent's key, the day, the symbol, where its terms are, the kind)
NEW = "a new listing with bars before the listed day"
TRADES = "a company that already trades"
EVENTS = (
    ("EBS", "2016-08-01", "APVO", "spin_off_terms.csv", NEW),
    ("CUZ", "2016-10-07", "PKY", "spin_off_terms_as_is.csv", NEW),
    ("MET", "2017-08-07", "BHF", "spin_off_terms_as_is.csv", NEW),
    ("DD", "2019-04-02", "DOW", "spin_off_terms_as_is.csv", NEW),
    ("DWDP", "2019-04-02", "DOW", "spin_off_terms_as_is.csv", NEW),
    ("HSIC", "2019-02-08", "CVET", "spin_off_terms_not_a_first_bar.csv", NEW),
    ("HPE", "2017-04-03", "DXC", "spin_off_terms_not_a_first_bar.csv", TRADES),
    ("HPE", "2017-09-01", "MFGP", "spin_off_terms_not_a_first_bar.csv", TRADES),
    ("FMC", "2019-03-04", "LTHM", "spin_off_terms_not_a_first_bar.csv", TRADES),
    ("DELL", "2021-11-02", "VMW", "spin_off_terms_not_a_first_bar.csv", TRADES),
)
HAVE_A_FIRST_ANSWER = ("APVO", "PKY", "BHF", "DOW")
RATE_IS_AN_EXPECTATION = {("HSIC", "2019-02-08")}


def rows_of(name: str) -> list[dict]:
    with open(HERE / name, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def terms_of(key: str, day: str, symbol: str, table: str) -> dict:
    """The cited rate of one event, from its own table: {"rate", "rate_in_the_filing", "rate_accession", "symbol_accession"}."""
    found = [row for row in rows_of(table) if row["key"] == key and row["day"] == day and row.get("new_symbol", row.get("symbol")) == symbol]
    if len(found) != 1:
        raise RuntimeError(f"{key} {day} {symbol}: {len(found)} rows in {table}, not one")
    row = found[0]
    text = row.get("rate_per_share_after_the_day") or row["rate"]
    if not text or not row["rate_accession"] or not row["symbol_accession"]:
        raise RuntimeError(f"{key} {day} {symbol}: the rate or the symbol is not cited in {table}")
    return {"rate": split_lists._ratio(text), "rate_in_the_filing": row["rate"], "rate_accession": row["rate_accession"],
            "symbol_accession": row["symbol_accession"]}


def asks() -> list[dict]:
    """Every answer the rules need, one a call: {"symbol", "which", "first", "last", "asof", "path"}."""
    folder, first_pull = paths.raw("alpaca", PULL), paths.raw("alpaca", FIRST_PULL)
    out, seen = [], set()
    for _, day, symbol, _, _ in EVENTS:
        if symbol in seen:
            continue
        seen.add(symbol)
        at = date.fromisoformat(day)
        if symbol in HAVE_A_FIRST_ANSWER:
            out.append({"symbol": symbol, "which": "first", "path": first_pull / f"{symbol}.json", "asked_before": True})
        else:
            out.append({"symbol": symbol, "which": "first", "first": at - timedelta(days=BEFORE), "last": at + timedelta(days=FIRST_AFTER),
                        "asof": at + timedelta(days=FIRST_AFTER), "path": folder / f"{symbol}.first.json", "asked_before": False})
        if at < SEC_LISTS_FROM:
            out.append({"symbol": symbol, "which": "second", "first": at - timedelta(days=BEFORE), "last": at + timedelta(days=SECOND_AFTER),
                        "asof": at + timedelta(days=SECOND_AFTER), "path": folder / f"{symbol}.second.json", "asked_before": False})
    return out


def market_days() -> list[date]:
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))          # the market's trading DAYS only; no price is read
    days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    return calendar.covered(days, last_price_day=prices.last_price_day(prices.default_files()))


def main() -> int:
    wanted = asks()
    missing_first = [ask["symbol"] for ask in wanted if ask["asked_before"] and not ask["path"].is_file()]
    if missing_first:
        print(f"STOP: the first answer of {missing_first} is not saved. Nothing is asked.")
        return 2
    to_ask = [ask for ask in wanted if not ask["asked_before"] and not ask["path"].is_file()]
    now = datetime.now(timezone.utc)
    print(f"events: {len(EVENTS)} | symbols: {len({event[2] for event in EVENTS})} | answers the rules need: {len(wanted)} "
          f"({sum(ask['asked_before'] for ask in wanted)} saved on 7 and 8 Dec) | calls to make now: {len(to_ask)} (one an answer)")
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
                                   source="Alpaca daily bars as traded, read only, for the closes the owner's rules of 8 Dec 2026 need (a second answer "
                                          "for a new company with bars before its listed day; the bar of a company that already traded), by "
                                          "research/workstreams/phase-1/spin_off_closes_by_rule.py",
                                   entries=entries)
        if home.resolve() != folder.resolve():
            os.replace(recorded, home / manifest.MANIFEST)
    not_saved = [f"{ask['symbol']} {ask['which']}" for ask in wanted if not ask["path"].is_file()]
    if not_saved:
        print(f"STOP: not every answer is saved ({not_saved}). Nothing is worked out.")
        return 4

    answers = {(ask["symbol"], ask["which"]): json.loads(ask["path"].read_text(encoding="utf-8"))["rows"] for ask in wanted}
    days = market_days()
    files = prices.default_files()
    with open(FIXES, encoding="utf-8", newline="") as handle:
        fixes = {(row["key"], row["day"]): row for row in csv.DictReader(handle)}
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))
    number_of = {(row["key"], row["day"]): row["cik"] for row in rows_of("spin_off_symbol_companies.csv")}
    out_rows = []
    for key, day, symbol, table, kind in EVENTS:
        at = date.fromisoformat(day)
        terms = terms_of(key, day, symbol, table)
        first, second = answers[(symbol, "first")], answers.get((symbol, "second"))
        if kind == NEW:
            judged = rules.a_new_listing(first, second, at, days)
            bar = judged["bar"]
        else:
            sec_lists = identity.cik_at(symbol, at, at, history) if at >= SEC_LISTS_FROM else None
            judged = rules.already_trades(first, second, at, sec_lists=sec_lists, number=number_of.get((key, day)))
            bar = judged["bar"]
            judged["sec_lists"] = sec_lists
        parents = {d: close for d, close, _ in prices.own_bars(key, files)}
        parent, before = parents.get(at), max((d for d in parents if d < at), default=None)
        factor = split_lists.spin_off_factor(parent, [(terms["rate"], judged["close_on_the_day"])]) if judged["passes"] and parent else None
        fix = fixes[(key, day)]
        list_factor = float(fix["list_factor"])
        compared = list_factor > 1.0                    # a listed factor under 1 was ruled a false one on 7 Dec: nothing to compare with
        the_gap = rules.gap(factor, list_factor) if factor is not None and compared else None
        implied = parents[before] * (1.0 - 1.0 / list_factor) / terms["rate"] if before is not None and compared else None
        out_rows.append({
            "key": key, "day": day, "kind": kind, "symbol": symbol, **terms, "the_rate_is_an_expectation": (key, day) in RATE_IS_AN_EXPECTATION,
            "the_table_now": fix["price_series"], "what": fix["why"], "parents_close_on_the_day": parent,
            "the_companys_bar_on_the_day": bar, "the_check": {k: v for k, v in judged.items() if k != "bar"},
            "the_engines_spin_off_factor": factor, "list_factor": list_factor,
            "the_series_factor_one_over_it": 1.0 / list_factor if compared else None,
            "the_engines_factor_times_the_list_factor": factor * list_factor if factor is not None and compared else None,
            "gap": the_gap, "taken_on_trust": rules.taken_on_trust(the_gap) if compared else None,
            "NOT_A_CHECK": {"parents_close_the_day_before": parents.get(before), "the_day_before": before,
                            "the_companys_price_the_series_factor_would_imply_from_the_parents_close_the_day_before": implied,
                            "the_companys_open_on_the_day": bar["open"] if bar else None,
                            "the_companys_close_on_the_day": bar["close"] if bar else None}})
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, registry phase-1.yaml (decisions_added_8_dec_2026_evening) "
                                                               "and research/CHANGELOG.md, all committed before the run",
                            "what_this_is": "closes on one day, the factor they give and its comparison with the series' own; nothing is applied to a "
                                            "series and no row of the table is changed",
                            "calls_made_this_run": made, "answers": len(wanted), "events": len(out_rows),
                            "with_a_factor": sum(row["the_engines_spin_off_factor"] is not None for row in out_rows),
                            "no_factor": [(row["key"], row["day"], row["the_check"]["why_not"]) for row in out_rows if row["the_engines_spin_off_factor"] is None],
                            "not_taken_on_trust": [(row["key"], row["day"]) for row in out_rows if row["taken_on_trust"] is False],
                            "each": out_rows}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"calls made this run: {made}")
    for row in out_rows:
        bar, check, beside = row["the_companys_bar_on_the_day"], row["the_check"], row["NOT_A_CHECK"]
        shown = f"{row['symbol']} close {bar['close']} volume {bar['volume']:.0f} open {bar['open']}" if bar else f"{row['symbol']} no bar"
        if row["the_engines_spin_off_factor"] is None:
            print(f"   {row['key']:5s} {row['day']} parent {row['parents_close_on_the_day']} | {shown} | NO FACTOR: {check['why_not']}")
            continue
        early = check.get("early")
        note = (f"bars before the day {early['bars_before_the_listed_day']} (furthest {early['trading_days_before_the_listed_day']} trading days)"
                if early else check["identity"])
        compared = (f"the series' {row['the_series_factor_one_over_it']:.4f} | product {row['the_engines_factor_times_the_list_factor']:.4f} | gap "
                    f"{100 * row['gap']:.2f}% | {'taken on trust' if row['taken_on_trust'] else 'NOT TAKEN ON TRUST'}"
                    if row["gap"] is not None else "no series' own factor to compare with (the listed factor was ruled false)")
        implied = beside["the_companys_price_the_series_factor_would_imply_from_the_parents_close_the_day_before"]
        print(f"   {row['key']:5s} {row['day']} parent {row['parents_close_on_the_day']} | {shown} x {row['rate']:.6f} | {note} | the engine's factor "
              f"{row['the_engines_spin_off_factor']:.4f} | {compared}" + (f" | beside: the series' factor would imply {implied:.2f}" if implied else ""))
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main())
