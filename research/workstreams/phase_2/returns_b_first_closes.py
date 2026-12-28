"""
THE FIRST CLOSES OF PART B OF THE RETURNS (ruling R, and the owner's word that the pull's own check is run on the closes already on disk too; 26 Dec 2026), and
the engine's factor from each. Written and committed before it is run. NOTHING IS APPLIED TO A SERIES HERE. Closes on single days: no return.

THE EVENTS are the rows of returns_b_terms.csv: each hand-out that goes in, with its rate for one share AS IT WAS AFTER THE DAY (DWDP and ENOV had a reverse
split the same day), and Pfizer's, whose close is checked though the event stays out (`goes_in` no: it gets no factor).

WHAT IS ASKED OF ALPACA, read only, bars as traded, one call an answer, as the pulls of 8 to 12 Dec asked:
  the first answer    30 days before the day to 7 days after, asked as of 7 days after. Not asked where the lab holds the company's bars: those are the first answer
  the second answer   30 days before the day to 14 days after, asked as of 14 days after. Not asked for a day from 2021, where SEC's dated ticker lists stand in its
                      place, nor where two answers are on disk already
NO MORE THAN 30 CALLS (ruling R), noon to midnight NZ. An answer that is saved is not asked again.

THE CHECK is the pull's own (research.lab.spin_off_rules): a_new_listing for a company that began to trade with the event, already_trades for one that traded before
(LogMeIn, Valvoline, Ingersoll Rand, Lennar's class B). ONE THAT FAILS HAS NO FACTOR and is read, never let through.

    (from the working copy's top) RESEARCH_DATA_ROOT=<data> [RESEARCH_ENV_FILE=<main .env>] python -m research.workstreams.phase_2.returns_b_first_closes [--dry-run]
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TERMS, RESULT = HERE / "returns_b_terms.csv", HERE / "results" / "returns_b_first_closes.json"
PULL, MOST = "phase2_returns_first_closes", 30
BEFORE, FIRST_AFTER, SECOND_AFTER, SEC_LISTS_FROM = 30, 7, 14, date(2021, 1, 1)
KINDS = ("new", "trades")
ON_DISK = ("", "one answer", "two answers")


def ratio(text: str) -> float:
    top, _, bottom = text.partition("/")
    return float(top) / float(bottom or 1)


def asks(terms: list[dict], folder: Path) -> list[dict]:
    """Every answer still needed from Alpaca, each once, whichever keys share it."""
    out: dict = {}
    for row in terms:
        if row["kind"] not in KINDS or row["on_disk"] not in ON_DISK:
            raise ValueError(f"{row['key']} {row['day']}: a kind or a place on disk this script does not know")
        day, symbol = date.fromisoformat(row["day"]), row["symbol"]
        for which, after, needed in (("first", FIRST_AFTER, row["on_disk"] == ""), ("second", SECOND_AFTER, row["on_disk"] in ("", "one answer") and day < SEC_LISTS_FROM)):
            if needed:
                out[symbol, which] = {"symbol": symbol, "which": which, "first": day - timedelta(days=BEFORE), "last": day + timedelta(days=after), "asof": day + timedelta(days=after),
                                      "path": folder / f"{symbol}.{which}.json"}
    return list(out.values())


def judged(row: dict, first: list, second: list | None, market: list, sec_lists: dict | None) -> dict:
    """The pull's own check on one event's answers."""
    from research.lab import spin_off_rules as rules

    day, number = date.fromisoformat(row["day"]), row["number"] or None
    if row["kind"] == "trades":
        return rules.already_trades(first, second, day, sec_lists=sec_lists, number=number)
    return rules.a_new_listing(first, second, day, market, sec_lists=sec_lists, number=number)


def factor_of(row: dict, parent_close: float, check: dict) -> float | None:
    """The engine's factor; None where the check failed or the event stays out."""
    from research.lab import split_lists

    if not check["passes"] or row["goes_in"] != "yes":
        return None
    return split_lists.spin_off_factor(parent_close, [(ratio(row["rate_after_the_day"]), check["close_on_the_day"])])


def main(argv: list[str]) -> None:
    from research.lab import calendar, engine_pin, paths, prices, pull, results
    from research.lab0 import guard, identity, manifest, past_prices
    from research.workstreams.phase_2.returns_events import rows_of

    dry = "--dry-run" in argv
    if dry:
        guard.use_scratch(paths.scratch_db())
    else:
        pull.start_up()
    terms, folder = rows_of(TERMS), paths.raw("alpaca", PULL)
    wanted = asks(terms, folder)
    to_ask = [ask for ask in wanted if not ask["path"].is_file()]
    now = datetime.now(timezone.utc)
    print(f"events {len(terms)} | answers needed {len(wanted)} | calls to make now {len(to_ask)} | allowed {MOST} | {now.astimezone(pull.NZ):%a %d %b %H:%M} NZ, in the window: {pull.in_window(now)}")
    if len(wanted) > MOST:
        raise SystemExit("more calls than were ruled. None was made.")
    if dry:
        print(", ".join(f"{ask['symbol']} {ask['which']}" for ask in to_ask))
        return
    made = 0
    if to_ask:
        from engine.data_sources import alpaca_client

        client, pacer = alpaca_client._data_client(), pull.Pacer()
        folder.mkdir(parents=True, exist_ok=True)
        for ask in to_ask:
            if not pull.in_window(datetime.now(timezone.utc)):
                raise SystemExit("outside the window: nothing more is asked")
            pacer.wait()
            bars = past_prices.plain_bars(pull.alpaca_symbol(ask["symbol"]), ask["first"], ask["last"], client, adjustment="raw", asof=ask["asof"])
            rows = [[day.isoformat(), float(row.close), float(row.volume), float(row.open)] for day, row in bars.iterrows()]
            partial = ask["path"].with_name(ask["path"].name + ".part")
            partial.write_text(json.dumps({"symbol": ask["symbol"], "which": ask["which"], "asked_from": ask["first"].isoformat(), "asked_to": ask["last"].isoformat(),
                                           "asof": ask["asof"].isoformat(), "adjustment": "raw", "columns": ["day", "close", "volume", "open"], "rows": rows}), encoding="utf-8")
            os.replace(partial, ask["path"])
        made = pacer.calls
        home = HERE.parents[1] / "data" / "raw" / "alpaca" / PULL
        home.mkdir(parents=True, exist_ok=True)
        entries = [{"file": path.name, "rows": len(json.loads(path.read_text(encoding="utf-8"))["rows"]), "query": "StockBarsRequest(adjustment=raw, 30 days before the day to 7 or 14 days after, asof the later day)"}
                   for path in sorted(folder.glob("*.json")) if path.name != manifest.MANIFEST]
        recorded = manifest.record(folder, pulled_at=datetime.now(timezone.utc), source="Alpaca daily bars as traded, read only, for the first closes of part B of the returns, by research/workstreams/phase_2/returns_b_first_closes.py", entries=entries)
        if home.resolve() != folder.resolve():
            os.replace(recorded, home / manifest.MANIFEST)

    files = prices.default_files()
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))                        # the market's trading days alone; no price is read
    market = calendar.covered(sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip()), last_price_day=prices.last_price_day(files))
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))

    def saved(path: Path) -> list:
        return json.loads(path.read_text(encoding="utf-8"))["rows"]

    def answers(row: dict) -> tuple[list, list | None, str]:
        """(the first answer, the second or None, where they came from)."""
        day, symbol = date.fromisoformat(row["day"]), row["symbol"]
        second = saved(folder / f"{symbol}.second.json") if (folder / f"{symbol}.second.json").is_file() else None
        if row["on_disk"] == "":
            return saved(folder / f"{symbol}.first.json"), second, "this pull"
        whole = json.loads((files.first / "raw" / f"{symbol}.json").read_text(encoding="utf-8"))
        first = [one for one in whole["rows"] if day - timedelta(days=BEFORE) <= date.fromisoformat(one[0]) <= day + timedelta(days=FIRST_AFTER)]
        if row["on_disk"] == "two answers":
            if whole.get("one_series") is not True:
                raise ValueError(f"{symbol}: the lab's file does not say its two answers are one series")
            return first, first, "the lab's file, whose two answers were one series when they were pulled"
        return first, second, "the lab's file, and this pull's second answer" if second is not None else "the lab's file"

    each = []
    for row in terms:
        day = date.fromisoformat(row["day"])
        first, second, where = answers(row)
        lists = identity.cik_at(row["symbol"], day, day, history) if day >= SEC_LISTS_FROM else None
        check = judged(row, first, second, market, lists)
        step = prices.series_step(row["key"], day, files)
        factor = factor_of(row, step["close_as_traded_on_the_day"], check)
        each.append({"key": row["key"], "day": row["day"], "symbol": row["symbol"], "new_company": row["new_company"], "rate_after_the_day": row["rate_after_the_day"], "goes_in": row["goes_in"], "answers_from": where,
                     "the_check": check, "the_series": {**step, "the_day_before": step["the_day_before"].isoformat()}, "the_engines_spin_off_factor": factor})
    failed = [(one["key"], one["day"], one["symbol"], one["the_check"]["why_not"]) for one in each if not one["the_check"]["passes"]]
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "calls_made_this_run": made, "answers_needed": len(wanted), "allowed": MOST, "events": len(each),
           "with_a_factor": sum(one["the_engines_spin_off_factor"] is not None for one in each), "failed_the_check": failed, "each": each}
    guard.assert_scratch(paths.scratch_db())
    for one in each:
        check = one["the_check"]
        print(one["key"], one["day"], one["symbol"], "parent", one["the_series"]["close_as_traded_on_the_day"], "close", check["close_on_the_day"], "factor", one["the_engines_spin_off_factor"] and round(one["the_engines_spin_off_factor"], 5),
              "" if check["passes"] else f"FAILS: {check['why_not']}")
    print(results.write_new(RESULT, out, default=str).name, "calls", made, "failed", failed)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network_on_a_dry_run(sys.argv):
        main(sys.argv[1:])
