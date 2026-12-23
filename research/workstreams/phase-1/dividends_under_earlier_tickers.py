"""Alpaca's list of cash dividends under the EARLIER tickers of four companies
whose ticker another dividend payer used before them: BNY, COR, DOC, CADE.
(the owner, 11 Dec 2026: "BNY, COR, DOC, CADE: check the reading first. Ask
Alpaca's dividend list under the earlier tickers (count first, my go) and
match the dates.") Written and committed before it is run. This script only
ASKS AND SAVES. The match is whose_dividends_match.py, whose rule is
committed before any row of the answer is seen.

THE READING TO BE CHECKED (10 Dec 2026, the lead's, not a ruling): the fully
adjusted series Alpaca gives for a symbol takes out the dividends recorded
under that symbol, whoever paid them, so these four series carry the
dividends of the company that used the ticker before.

THE EARLIER TICKERS, each from a source and none from memory:
  - for each key, the company SEC's dated ticker lists carry under the key's
    symbol in their LAST copy (58 copies, January 2021 to November 2026),
    and every other symbol those lists carry for that company's number. A
    symbol with a "-" in it is another class of security (a preferred
    share): named, and not asked.
  - HCP, for Healthpeak (the key DOC) before the first dated list: from the
    company's own filing already cited in spin_off_terms_as_is.csv
    (0001104659-16-153366: "one share of QCP common stock for every five
    shares of HCP common stock").
If a key's company carries no other symbol in the lists, the script says so
and asks nothing for it.

WHAT IS ASKED: types=cash_dividend, 1 January 2016 to 30 November 2026, the
earlier tickers in one request of at most 100 symbols, and one more call for
each further 1,000 rows of an answer. Saved as it comes, beside the first
list. Alpaca is read only; only between noon and midnight NZ; no faster than
100 calls a minute; a list already saved is never asked for again.

NOTHING IS COMPUTED HERE. No price, no return, no score.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/dividends_under_earlier_tickers.py --dry-run
    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/dividends_under_earlier_tickers.py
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

import json  # noqa: E402
import os  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin, results  # noqa: E402
from research.lab0 import identity, manifest  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "dividends_under_earlier_tickers.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"
START, END = "2016-01-01", "2026-11-30"          # as the first list: matched by Alpaca against the day a dividend is processed
SAVED = "cash_dividends_earlier_tickers_2016-01-01_to_2026-11-30.json"
SYMBOLS_PER_CALL = 100
KEYS = ("BNY", "COR", "DOC", "CADE")
CITED = {"DOC": [{"symbol": "HCP", "source": "the company's own filing 0001104659-16-153366, cited in spin_off_terms_as_is.csv: "
                                             "'one share of QCP common stock for every five shares of HCP common stock'"}]}


def folder() -> Path:
    return paths.raw("alpaca", "corporate_actions")


def earlier_tickers(history: list) -> dict:
    """{key: {"company", "name", "asked": [{symbol, source}], "not_asked": [{symbol, why}]}} from SEC's dated lists and CITED."""
    out = {}
    for key in KEYS:
        last = [copy[key] for _, copy in history if key in copy]
        if not last:
            out[key] = {"company": None, "name": None, "asked": list(CITED.get(key, [])), "not_asked": [],
                        "note": "SEC's dated lists never carry the key's symbol"}
            continue
        cik, name = last[-1]
        spans: dict[str, list] = {}
        for day, copy in history:
            for symbol, (number, _) in copy.items():
                if number == cik and symbol != key:
                    span = spans.setdefault(symbol, [day, day, 0])
                    span[1], span[2] = day, span[2] + 1
        asked, not_asked = [], []
        for symbol, (first, last_day, copies) in sorted(spans.items()):
            source = f"SEC's dated ticker lists carry {symbol} for {cik} on {copies} copies, {first} to {last_day}"
            if "-" in symbol:
                not_asked.append({"symbol": symbol, "why": f"another class of security ({source})"})
            else:
                asked.append({"symbol": symbol, "source": source})
        out[key] = {"company": cik, "name": name, "asked": asked + list(CITED.get(key, [])), "not_asked": not_asked}
    return out


def main() -> int:
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))
    tickers = earlier_tickers(history)
    symbols = sorted({item["symbol"] for found in tickers.values() for item in found["asked"]})
    saved = folder() / SAVED
    batches = -(-len(symbols) // SYMBOLS_PER_CALL)
    now = datetime.now(timezone.utc)
    for key, found in tickers.items():
        print(f"   {key:5s} {found['company']} {found['name']}: ask {[item['symbol'] for item in found['asked']]}; "
              f"not asked {[item['symbol'] for item in found['not_asked']]}")
    print(f"symbols to ask: {len(symbols)} {symbols} | calls to make now: "
          f"{0 if saved.is_file() else f'at least {batches} (one for each {SYMBOLS_PER_CALL} symbols, and one more for each further 1,000 rows of an answer)'}")
    print(f"now {now.astimezone(pull.NZ):%a %d %b %H:%M} NZ | inside the noon-to-midnight window: {pull.in_window(now)}")
    if DRY_RUN:
        print("dry run: no key was read and no call was made")
        return 0
    if not symbols:
        print("STOP: no earlier ticker to ask. Nothing asked.")
        return 2

    made = 0
    if not saved.is_file():
        if not pull.in_window(now):
            print("outside the window: nothing asked")
            return 3
        import requests

        from engine.data_sources import alpaca_client

        key_id, secret = alpaca_client._require_keys()
        pacer = pull.Pacer()
        rows = []
        for i in range(0, len(symbols), SYMBOLS_PER_CALL):
            params = {"symbols": ",".join(symbols[i:i + SYMBOLS_PER_CALL]), "start": START, "end": END, "types": "cash_dividend", "limit": 1000}
            while True:
                pacer.wait()
                response = requests.get(alpaca_client._CORPORATE_ACTIONS_URL, params=params, timeout=30,
                                        headers={"APCA-API-KEY-ID": key_id, "APCA-API-SECRET-KEY": secret})
                response.raise_for_status()          # an outage must not read as "no dividends"
                body = response.json()
                rows += (body.get("corporate_actions") or {}).get("cash_dividends") or []
                token = body.get("next_page_token")
                if not token:
                    break
                params = {**params, "page_token": token}
        made = pacer.calls
        partial = saved.with_name(saved.name + ".part")
        partial.write_text(json.dumps({"asked_utc": now.isoformat(), "start": START, "end": END, "types": "cash_dividend",
                                       "symbols": symbols, "symbols_asked": len(symbols), "calls": made, "rows": rows}), encoding="utf-8")
        os.replace(partial, saved)
        home = REPO_RAW / "alpaca" / "corporate_actions"
        kept = json.loads((home / manifest.MANIFEST).read_text(encoding="utf-8"))["files"]
        entries = [{"file": f["file"], "rows": f["rows"], "query": f["query"]} for f in kept if f["file"] != SAVED]
        entries.append({"file": SAVED, "rows": len(rows),
                        "query": f"types=cash_dividend, start={START}, end={END}, symbols {','.join(symbols)}, {made} calls"})
        recorded = manifest.record(folder(), pulled_at=datetime.now(timezone.utc),
                                   source="Alpaca corporate actions (cash dividends) and the raw closes of the days before "
                                          "their ex-dates, read only, by research/workstreams/phase-1",
                                   entries=entries)
        if home.resolve() != folder().resolve():
            os.replace(recorded, home / manifest.MANIFEST)

    answer = json.loads(saved.read_text(encoding="utf-8"))
    by_symbol: dict[str, list] = {}
    for row in answer["rows"]:
        by_symbol.setdefault(row["symbol"], []).append(row["ex_date"])
    each = {symbol: {"rows": len(by_symbol.get(symbol, [])), "first_ex_day": min(by_symbol[symbol]) if symbol in by_symbol else None,
                     "last_ex_day": max(by_symbol[symbol]) if symbol in by_symbol else None} for symbol in symbols}
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "Alpaca's cash dividends under the earlier tickers, saved as they came; counts only; the match is "
                                            "whose_dividends_match.py",
                            "calls_this_run": made, "rows": len(answer["rows"]), "tickers": tickers, "rows_a_symbol": each,
                            "symbols_in_the_answer_that_were_not_asked": sorted(set(by_symbol) - set(symbols))}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"calls made: {made} | rows: {len(answer['rows'])} | a symbol: " + "; ".join(
        f"{symbol} {item['rows']} ({item['first_ex_day']} to {item['last_ex_day']})" for symbol, item in each.items()))
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main())
