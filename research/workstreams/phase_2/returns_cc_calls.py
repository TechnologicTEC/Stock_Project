"""
THE LAST SIX CALLS OF THE RETURNS (the owner's rulings CC, 26 Dec 2026, and GG, 27 Dec 2026). At most 3 at SEC and 3 at Alpaca, after a dry run of each, counted apart from
the 30 and the 26 of part B and from the review's 40. NOTHING IS DECIDED FROM A FILING HERE, and nothing is applied to a price.

  sec       three filings, each whole as sent, its exhibits too: Pfizer's report of 16 Nov 2020, Starwood's of 12 May 2016 and Occidental's of 27 Jul 2020
  alpaca    three answers, read only, bars as traded: Orion's second (30 days before the day to 14 after, asked as of 14 after), and the first closes of WK Kellogg and of Net
            Lease Office (to 7 days after, asked as of 7 after). Noon to midnight NZ. As the earlier pulls asked
  judge     no call: what the three answers give, by the rules below, written before any was seen. Written to results/returns_cc_closes.json

EVERY TRY IS WRITTEN DOWN BEFORE IT IS MADE (tries.json beside what it saves), so one that fails is spent. Each is made once: no further calls (ruling CC).

THE RULES
  Orion (Realty Income, 15 Nov 2021)   ruling CC: "goes in if Alpaca's second answer and a later copy of SEC's list both give ONL to Orion; an out-of-date copy then does not
      count." The second answer must be one series with the first, with no traded bar over 20 trading days before the day and a traded bar on it. A later copy is one dated
      after the day; those within 45 days of it are read, as the pull reads them, there must be one, and every one must give ONL to Orion's number
  WK Kellogg (K, 2 Oct 2023) and Net Lease Office (WPC, 2 Nov 2023)   the pull's own check from 2021 (spin_off_rules.a_new_listing with SEC's dated copies). Then ruling V: put
      right only if the lab's day is over 1 point off a holder's, by the typed rate

    (from the working copy's top) RESEARCH_DATA_ROOT=<data> [RESEARCH_ENV_FILE=<main .env>]
    python -m research.workstreams.phase_2.returns_cc_calls sec|alpaca|judge [--dry-run]
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOST, TRIES = 3, "tries.json"
SEC_FOLDER, ALPACA_FOLDER = "returns_cc", "phase2_returns_cc"
FILINGS = [("PFE 2020-11-17", "0000078003", "0001193125-20-294847"), ("HOT 2016-05-13", "0000316206", "0001104659-16-120268"), ("OXY 2020-08-03", "0000797468", "0001140361-20-016673")]
# the key, the day, the new company, its symbol, its number (SEC's dated copies), its rate on Alpaca's typed list, which answer is asked
CLOSES = [("O", date(2021, 11, 15), "Orion Office", "ONL", "0001873923", 0.1, "second"), ("K", date(2023, 10, 2), "WK Kellogg", "KLG", "0001959348", 0.25, "first"),
          ("WPC", date(2023, 11, 2), "Net Lease Office", "NLOP", "0001952976", 1 / 15, "first")]
AFTER = {"first": 7, "second": 14}
BEFORE, NEAR = 30, 45


def closes_asked() -> list[dict]:
    return [{"symbol": symbol, "which": which, "first": day - timedelta(days=BEFORE), "last": day + timedelta(days=AFTER[which]), "asof": day + timedelta(days=AFTER[which])} for _, day, _, symbol, _, _, which in CLOSES]


def tried(folder: Path) -> list[dict]:
    path = folder / TRIES
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []


def left(names: list[str], folder: Path) -> list[str]:
    """The names not tried yet. Over three in all, nothing is asked."""
    done = [one["what"] for one in tried(folder)]
    out = [name for name in names if name not in done]
    if len(done) + len(out) > MOST:
        raise SystemExit(f"{len(done)} tries made and {len(out)} asked for: more than the {MOST} ruled. None was made.")
    return out


def note(folder: Path, name: str) -> None:
    """A try written down BEFORE it is made."""
    done = tried(folder)
    if name in [one["what"] for one in done] or len(done) >= MOST:
        raise SystemExit(f"{name}: each is tried once, and {MOST} in all")
    partial = folder / (TRIES + ".part")
    partial.write_text(json.dumps(done + [{"what": name, "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}], indent=1), encoding="utf-8")
    os.replace(partial, folder / TRIES)


def realty_income(first: list, second: list, market: list, history: list) -> dict:
    """Ruling CC on Orion's close, by the rule at the top. history: SEC's dated copies, [(day, {symbol: (number, title)})]."""
    from research.lab import spin_off_rules as rules

    _, day, _, symbol, number, _, _ = CLOSES[0]
    found = rules.a_new_listing(first, second, day, market)
    later = {copy.isoformat(): (listing.get(symbol) or (None,))[0] for copy, listing in history if day < copy <= day + timedelta(days=NEAR)}
    why = list(found["why_not"])
    if not later or set(later.values()) != {number}:
        why.append("the copies of SEC's list after the day do not all give the symbol to Orion, or there is none")
    return {**found, "passes": not why, "why_not": why, "close_on_the_day": found["bar"]["close"] if not why else None, "later_copies": later}


def over_one_point(before: float, close: float, step: float, rate: float, new_close: float) -> dict:
    """Ruling V: the lab's day at the vendor's own amount beside a holder's."""
    lab, holder = step * close / before - 1, (close + rate * new_close) / before - 1
    return {"the_labs_day": round(lab, 6), "a_holders_day": round(holder, 6), "gap": round(lab - holder, 6), "over_one_point": abs(lab - holder) > 0.01}


def _manifest(folder: Path, parts: tuple[str, ...], source: str) -> None:
    from research.lab0 import manifest

    entries = [{"file": path.name, "rows": 1, "query": "one call, see the script"} for path in sorted(folder.glob("*")) if path.is_file() and path.name != manifest.MANIFEST]
    made = manifest.record(folder, pulled_at=datetime.now(timezone.utc), source=source, entries=entries)
    home = HERE.parents[1].joinpath("data", "raw", *parts)
    if home.resolve() != folder.resolve():
        home.mkdir(parents=True, exist_ok=True)
        os.replace(made, home / manifest.MANIFEST)


def _save(path: Path, body: bytes) -> None:
    partial = path.with_name(path.name + ".part")
    partial.write_bytes(body)
    os.replace(partial, path)


def sec(dry: bool) -> None:
    from research.lab import paths, pull
    from research.workstreams.phase_2.returns_b_filings import is_whole

    pull.start_up_sec()
    folder = paths.raw("edgar_phase1", "filings_read") / SEC_FOLDER
    ask = left([event for event, _, _ in FILINGS], folder)
    print(json.dumps({"what": "sec", "calls": len(ask), "tried": len(tried(folder)), "allowed": MOST, "events": ask}))
    if dry:
        return
    from engine.data_sources import edgar_client

    folder.mkdir(parents=True, exist_ok=True)
    for event, cik, accession in FILINGS:
        if event not in ask:
            continue
        note(folder, event)
        try:
            body = edgar_client._throttled_get(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/{accession}.txt").content
        except Exception as failed:                                  # spent, and said: the others are still asked
            print(event, "FAILED", type(failed).__name__, str(failed)[:120])
            continue
        if not is_whole(body):
            print(event, "FAILED: not a filing as sent; it begins", body[:80])
            continue
        _save(folder / f"CIK{cik}_{accession}_whole.txt", body)
        print(event, len(body), "bytes", flush=True)
    _manifest(folder, ("edgar_phase1", "filings_read", SEC_FOLDER), "SEC EDGAR, single filings read for a fact (research/workstreams/phase_2/returns_cc_calls.py)")


def alpaca(dry: bool) -> None:
    from research.lab import paths, pull
    from research.lab0 import guard, past_prices

    if dry:
        guard.use_scratch(paths.scratch_db())
    else:
        pull.start_up()
    folder, now = paths.raw("alpaca", ALPACA_FOLDER), datetime.now(timezone.utc)
    names = {f"{ask['symbol']} {ask['which']}": ask for ask in closes_asked()}
    ask = left(list(names), folder)
    print(json.dumps({"what": "alpaca", "calls": len(ask), "tried": len(tried(folder)), "allowed": MOST, "answers": ask, "now": f"{now.astimezone(pull.NZ):%a %d %b %H:%M} NZ", "in_the_window": pull.in_window(now)}))
    if dry:
        return
    if not pull.in_window(now):
        raise SystemExit("outside the window, noon to midnight NZ. None was made.")
    from engine.data_sources import alpaca_client

    client, pacer = alpaca_client._data_client(), pull.Pacer()
    folder.mkdir(parents=True, exist_ok=True)
    for name in ask:
        one = names[name]
        note(folder, name)
        pacer.wait()
        try:
            bars = past_prices.plain_bars(pull.alpaca_symbol(one["symbol"]), one["first"], one["last"], client, adjustment="raw", asof=one["asof"])
        except Exception as failed:
            print(name, "FAILED", type(failed).__name__, str(failed)[:120])
            continue
        rows = [[day.isoformat(), float(row.close), float(row.volume), float(row.open)] for day, row in bars.iterrows()]
        _save(folder / f"{one['symbol']}.{one['which']}.json", json.dumps({"symbol": one["symbol"], "which": one["which"], "asked_from": one["first"].isoformat(), "asked_to": one["last"].isoformat(), "asof": one["asof"].isoformat(),
                                                                           "adjustment": "raw", "columns": ["day", "close", "volume", "open"], "rows": rows}).encode("utf-8"))
        print(name, len(rows), "bars", flush=True)
    _manifest(folder, ("alpaca", ALPACA_FOLDER), "Alpaca daily bars as traded, read only, the last closes of the returns (research/workstreams/phase_2/returns_cc_calls.py)")


def judge() -> None:
    from research.lab import calendar, engine_pin, paths, prices, results
    from research.lab import spin_off_rules as rules
    from research.lab0 import guard, identity

    guard.use_scratch(paths.scratch_db())
    files, folder = prices.default_files(), paths.raw("alpaca", ALPACA_FOLDER)
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))                        # the market's trading days alone; no price is read
    market = calendar.covered(sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip()), last_price_day=prices.last_price_day(files))
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))

    def saved(path: Path) -> list:
        return json.loads(path.read_text(encoding="utf-8"))["rows"] if path.is_file() else []

    each = []
    for key, day, company, symbol, number, rate, which in CLOSES:
        answer, step = saved(folder / f"{symbol}.{which}.json"), prices.series_step(key, day, files)
        if key == "O":
            check = realty_income(saved(paths.raw("alpaca", "phase2_returns_first_closes") / f"{symbol}.first.json"), answer, market, history)
        else:
            check = rules.a_new_listing(answer, None, day, market, sec_lists=identity.cik_at(symbol, day, day, history), number=number)
        old, new = step["close_as_traded_the_day_before"], step["close_as_traded_on_the_day"]
        each.append({"key": key, "day": day, "symbol": symbol, "new_company": company, "typed_rate": rate, "the_check": check, "the_series": {**step, "the_day_before": step["the_day_before"].isoformat()},
                     "measured": over_one_point(old, new, step["fully_adjusted_step"], rate, check["close_on_the_day"]) if check["passes"] else None})
        print(key, day, symbol, "passes", check["passes"], check["why_not"], "close", check["close_on_the_day"], each[-1]["measured"])
    print(results.write_new(HERE / "results" / "returns_cc_closes.json", {"what_it_is": __doc__, "run": engine_pin.stamp(), "tries": tried(folder), "each": each}, default=str).name)


def main(argv: list[str]) -> None:
    words = [word for word in argv if word != "--dry-run"]
    if words not in (["sec"], ["alpaca"], ["judge"]):
        raise SystemExit("one of sec, alpaca, judge")
    if words == ["judge"]:
        judge()
    else:
        {"sec": sec, "alpaca": alpaca}[words[0]]("--dry-run" in argv)


if __name__ == "__main__":
    from research.lab import pull

    if sys.argv[1:2] == ["judge"]:
        with pull.no_network():
            main(sys.argv[1:])
    else:
        with pull.no_network_on_a_dry_run(sys.argv):
            main(sys.argv[1:])
