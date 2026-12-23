"""SPY's daily closes from Alpaca, for the long-only figure "over SPY"
(PROGRAM.md Section 6.2, item 4). The owner, 12 Dec 2026, session 3: "first look
whether the store already holds SPY's daily bars for January 2016 to May
2024. If yes, read them from the store. If not, do a dry run with the count
and stop for my go. Total return, as for members." Written and committed
before it is run.

THE LOOK, made before this script was written (research/CHANGELOG.md, 12 Dec
2026, session 3): no Alpaca pull folder holds a file for SPY; the scratch
database's price cache holds SPY from 1 June 2020 only, split-adjusted; the
one file that covers January 2016 is Yahoo's, which is never a price source.

WHAT IS ASKED, exactly as a name of today's list was asked by
pull_prices_2016.py, over the same span (4 January 2016 to 30 November
2026):
  raw/SPY.json     the close as traded, and the volume          1 call
  split/SPY.json   the split-adjusted close                     1 call
  all/SPY.json     the fully adjusted close (total return)      1 call
and, as the lab's list of members' dividends was asked:
  cash_dividends.json   Alpaca's list of SPY's cash dividends with a pay day
                        from 1 January 2016 to 30 November 2026  1 call
                        (a second only if the answer runs past 1,000 rows;
                        SPY pays four dividends a year)
FOUR CALLS. Saved under raw/alpaca/spy/ in the data folder, each folder with
its manifest. A file already saved is never asked for again.

    --dry-run   the count: what is saved and what a run would ask. NO KEY IS
                READ AND NO CALL IS MADE.
    (nothing)   the pull. ONLY ON THE OWNER'S GO.

Rules (research/lab/pull.py): the scratch database first; the two Alpaca
market-data keys and nothing else from the main folder's .env; only between
noon and midnight NZ; no faster than 100 calls a minute. Alpaca is read
only.

AFTER THE PULL, THE CHECK (research.lab.spy.check; its rule is that module's
docstring, committed with this script before any bar of SPY is read), on
price levels only: every trading day has a bar; SPY never split; every
listed dividend is taken out of the fully adjusted series exactly once; the
series makes no step that is not a listed dividend. The market's trading
days are the dates of the Yahoo file the lab's calendar is made from (its
dates only). The result holds each file's hash and whether the check passed.
A run is handed SPY's closes only from the file this result names, and only
if it passed. If it does not pass, it is brought to the owner and nothing is
fixed.

NOTHING IS COMPUTED HERE. No return, for any date.

    RESEARCH_DATA_ROOT=<data folder> python research/workstreams/phase-1/pull_spy.py --dry-run
    RESEARCH_DATA_ROOT=<data folder> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/pull_spy.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

import json  # noqa: E402
import os  # noqa: E402
from datetime import date, datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import paths, pull, results, spy  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "pull_spy.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"               # where this working copy keeps manifests
LO, HI = pull.FIRST_BAR, date(2026, 11, 30)               # the span of the members' files
DIVIDENDS_FROM, DIVIDENDS_TO = "2016-01-01", "2026-11-30"  # matched by Alpaca against the day a dividend is processed (paid)


def plan(*, saved: set) -> list[str]:
    """What the dry run prints, and what the pull prints before it asks: what is saved, and the calls left."""
    count = spy.calls_to_make(saved=saved)
    return [f"SPY, {LO} to {HI} | saved already: {sorted(saved) or 'nothing'}",
            f"calls in all: 4 (3 for its daily bars: as traded, split-adjusted, fully adjusted; 1 for its dividend list) | "
            f"TO MAKE NOW: {count['calls']} ({count['bars']} for bars, {count['dividend_list']} for the dividend list)"]


def payload(series: str, frame, pulled_utc: str) -> dict:
    """One series as it is saved: the shape of a member's file of pull_prices_2016.py."""
    base = {**{name: spy.JOB[name] for name in ("key", "symbol", "kind")}, "asof": None, "span": [LO.isoformat(), HI.isoformat()],
            "pulled_utc": pulled_utc, "bars": int(len(frame)), "first": frame.index[0].isoformat() if len(frame) else None,
            "last": frame.index[-1].isoformat() if len(frame) else None}
    if series == "raw":
        return {**base, "columns": ["date", "close", "volume"],
                "rows": [[d.isoformat(), float(c), float(v)] for d, c, v in zip(frame.index, frame["close"], frame["volume"])]}
    return {**base, "columns": ["date", "close"], "rows": [[d.isoformat(), float(c)] for d, c in zip(frame.index, frame["close"])]}


def _write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + ".part")
    partial.write_text(json.dumps(data, indent=1), encoding="utf-8")
    os.replace(partial, path)


def main(argv: list[str]) -> int:
    from research.lab0 import guard

    dry_run = "--dry-run" in argv
    if dry_run:
        guard.use_scratch(paths.scratch_db())      # no keys are read for a dry run
    else:
        pull.start_up()
    saved = spy.saved()
    counted = spy.calls_to_make(saved=saved)
    for line in plan(saved=saved):
        print(line)
    now = datetime.now(timezone.utc)
    print(f"now {now.astimezone(pull.NZ):%a %d %b %H:%M} NZ | inside the noon-to-midnight window: {pull.in_window(now)}")
    if dry_run:
        print("dry run: no key was read and no call was made")
        return 0
    if OUT.exists():
        print(f"STOP: {OUT.name} is already there: SPY has been pulled. Nothing is asked again.")
        return 1
    if counted["calls"] and not pull.in_window(now):
        print("outside the window: nothing asked")
        return 3

    from research.lab import engine_pin
    from research.lab0 import manifest, past_prices

    pacer = pull.Pacer()
    if counted["bars"]:
        from engine.data_sources import alpaca_client

        client = alpaca_client._data_client()
        for series in spy.SERIES:
            if series not in saved:
                pacer.wait()
                frame = past_prices.plain_bars(spy.SYMBOL, LO, HI, client, adjustment=series, asof=None)
                _write(spy.file(series), payload(series, frame, datetime.now(timezone.utc).isoformat()))
    if counted["dividend_list"]:
        import requests

        from engine.data_sources import alpaca_client

        key, secret = alpaca_client._require_keys()
        rows, params = [], {"symbols": spy.SYMBOL, "start": DIVIDENDS_FROM, "end": DIVIDENDS_TO, "types": "cash_dividend", "limit": 1000}
        asked = 0
        while True:
            pacer.wait()
            asked += 1
            response = requests.get(alpaca_client._CORPORATE_ACTIONS_URL, params=params, timeout=20,
                                    headers={"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret})
            response.raise_for_status()            # an outage must not read as "no dividends"
            body = response.json()
            rows += (body.get("corporate_actions") or {}).get("cash_dividends") or []
            token = body.get("next_page_token")
            if not token:
                break
            params = {**params, "page_token": token}
        _write(spy.dividends_file(), {"asked_utc": datetime.now(timezone.utc).isoformat(), "start": DIVIDENDS_FROM, "end": DIVIDENDS_TO,
                                      "types": "cash_dividend", "symbols_asked": 1, "calls": asked, "rows": rows})

    pulled_at = datetime.now(timezone.utc)
    files = {}
    for series in spy.SERIES:
        folder = spy.file(series).parent
        made = manifest.record(folder, pulled_at=pulled_at, source=f"Alpaca daily bars, adjustment={series}, read only, by "
                                                                   "research/workstreams/phase-1/pull_spy.py",
                               entries=[{"file": spy.file(series).name, "rows": 1, "query": f"StockBarsRequest(SPY, adjustment={series}, {LO}..{HI})"}])
        home = REPO_RAW / "alpaca" / "spy" / series
        if home.resolve() != folder.resolve():       # keep the manifest in this working copy's git
            home.mkdir(parents=True, exist_ok=True)
            os.replace(made, home / manifest.MANIFEST)
        held = json.loads(spy.file(series).read_text(encoding="utf-8"))
        files[series] = {"file": spy.file(series).name, "bars": held["bars"], "first": held["first"], "last": held["last"],
                         "pulled_utc": held["pulled_utc"], "sha256": spy.file_hash(spy.file(series))}
    listed = json.loads(spy.dividends_file().read_text(encoding="utf-8"))
    made = manifest.record(spy.dividends_file().parent, pulled_at=pulled_at,
                           source="Alpaca corporate actions (v1beta1), cash dividends of SPY; start and end are matched against the "
                                  "process (pay) day; read only, by research/workstreams/phase-1/pull_spy.py",
                           entries=[{"file": spy.dividends_file().name, "rows": len(listed["rows"]),
                                     "query": f"types=cash_dividend, symbols=SPY, start={DIVIDENDS_FROM}, end={DIVIDENDS_TO}"}])
    home = REPO_RAW / "alpaca" / "spy"
    if home.resolve() != spy.dividends_file().parent.resolve():
        home.mkdir(parents=True, exist_ok=True)
        os.replace(made, home / manifest.MANIFEST)
    files["dividends"] ={"file": spy.dividends_file().name, "rows": len(listed["rows"]), "asked_utc": listed["asked_utc"],
                          "calls": listed["calls"], "sha256": spy.file_hash(spy.dividends_file())}

    market = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price of it is read
    trading_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in market.read_text(encoding="utf-8").splitlines() if line.strip())
    checked = spy.check(spy.read(spy.file("raw")), spy.read(spy.file("split")), spy.read(spy.file("all")),
                        [row for row in listed["rows"] if row.get("symbol") == spy.SYMBOL], trading_days)
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring and research.lab.spy's, committed before the pull",
           "span": [LO.isoformat(), HI.isoformat()], "calls_counted_beforehand": counted, "calls_made": pacer.calls,
           "started_utc": now.isoformat(), "finished_utc": datetime.now(timezone.utc).isoformat(), "files": files, "check": checked,
           "passes": checked["passes"]}
    results.write_new(OUT, out, default=str)       # the result is written BEFORE a line of it is printed
    guard.assert_scratch(paths.scratch_db())
    print(f"calls made: {pacer.calls} (counted beforehand: {counted['calls']}) | bars: {files['all']['bars']}, {files['all']['first']} to "
          f"{files['all']['last']} | dividends listed: {files['dividends']['rows']}")
    for name in ("a_every_trading_day_has_a_bar", "b_never_split", "c_every_listed_dividend_is_taken_out_once", "d_no_step_without_a_listed_dividend"):
        print(f"   {name}: {'passes' if checked[name]['passes'] else 'DOES NOT PASS'}")
    print(f"   PASSES: {checked['passes']} | wrote {OUT.name}")
    return 0 if checked["passes"] else 2


if __name__ == "__main__":
    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
