"""Prices for the months a name was a member under an EARLIER ticker, or where
the first pull returned another company's bars (plan task 2.8; the list is
price_requests_earlier.csv, shown to the owner before anything is asked).

Each row asks for one name by the ticker it had then, as of two days on which
it still traded under that ticker: the raw series on both days (they must be
one series), then the split-adjusted and fully adjusted series. Saved under
research/data/raw/alpaca/phase1_2016_earlier/, one file per name and series.
The first pull's files are not changed or deleted.

Rules as for every pull (research/lab/pull.py): the scratch database first;
the two Alpaca market-data keys and nothing else from the main folder's .env;
only between noon and midnight NZ; no faster than 100 calls a minute; a file
already saved is never asked for again. Alpaca is read only.

NOTHING IS COMPUTED HERE. No score and no return, for any date.

    RESEARCH_DATA_ROOT=<data folder> python research/workstreams/phase-1/pull_prices_earlier.py --dry-run
    RESEARCH_DATA_ROOT=<data folder> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/pull_prices_earlier.py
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
import time  # noqa: E402
from datetime import date, datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin  # noqa: E402
from research.lab0 import manifest, past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
LIST = HERE / "price_requests_earlier.csv"
OUT = HERE / "results" / "pull_prices_earlier.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"
LO, HI = pull.FIRST_BAR, date(2026, 11, 30)


def folder(series: str) -> Path:
    return paths.raw("alpaca", "phase1_2016_earlier", series)


def saved(key: str, series: str) -> bool:
    return (folder(series) / f"{past_prices.file_stem(key)}.json").is_file()


def write(key: str, series: str, payload: dict) -> None:
    path = folder(series) / f"{past_prices.file_stem(key)}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + ".part")
    try:
        partial.write_bytes(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
        os.replace(partial, path)
    finally:
        if partial.exists():
            partial.unlink()


def requests() -> list[dict]:
    with open(LIST, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    out = []
    for row in rows:
        asofs = [date.fromisoformat(row[name]) for name in ("asof_1", "asof_2") if row[name]]
        # BMS: the raw series is already held; only the adjusted series of its earlier piece are missing.
        series = ("split", "all") if row["key"] == "BMS" else pull.SERIES
        out.append({"key": row["key"], "symbol": pull.alpaca_symbol(row["ask_symbol"]), "asofs": asofs, "series": series})
    return out


def calls_for(job: dict) -> int:
    made = 0
    for series in job["series"]:
        if not saved(job["key"], series):
            made += len(job["asofs"]) if series == "raw" else 1
    return made


def summary(frame) -> dict:
    return {"bars": int(len(frame)),
            "first": frame.index[0].isoformat() if len(frame) else None,
            "last": frame.index[-1].isoformat() if len(frame) else None}


def main() -> int:
    jobs = requests()
    to_make = sum(calls_for(job) for job in jobs)
    now = datetime.now(timezone.utc)
    print(f"requests: {len(jobs)} | calls to make now: {to_make} | at {pull.MAX_CALLS_A_MINUTE} a minute: "
          f"about {max(1, round(to_make / pull.MAX_CALLS_A_MINUTE))} minute(s)")
    print(f"now {now.astimezone(pull.NZ):%a %d %b %H:%M} NZ | inside the noon-to-midnight window: {pull.in_window(now)}")
    if DRY_RUN:
        for job in jobs:
            print(f"   {job['key']:6s} ask {job['symbol']:6s} as of {[d.isoformat() for d in job['asofs']]} "
                  f"series {list(job['series'])} calls {calls_for(job)}")
        print("dry run: no key was read and no call was made")
        return 0
    if not pull.in_window(now):
        print("outside the window: nothing asked")
        return 3

    from engine.data_sources import alpaca_client

    client = alpaca_client._data_client()
    pacer = pull.Pacer()
    started = time.monotonic()
    errors, rows = {}, []

    def ask(symbol: str, adjustment: str, asof):
        pacer.wait()
        return past_prices.plain_bars(symbol, LO, HI, client, adjustment=adjustment, asof=asof)

    for job in jobs:
        if not pull.in_window(datetime.now(timezone.utc)):
            errors[job["key"]] = "stopped by the window"
            continue
        key, symbol, asofs = job["key"], job["symbol"], job["asofs"]
        asof_text = [d.isoformat() for d in asofs]
        base = {"key": key, "symbol": symbol, "asof": asof_text[0], "span": [LO.isoformat(), HI.isoformat()]}
        got = {"key": key, "symbol": symbol, "asofs": asof_text}
        try:
            if "raw" in job["series"] and not saved(key, "raw"):
                frames = [ask(symbol, "raw", asof) for asof in asofs]
                answers = [{"asof": text, **summary(frame)} for text, frame in zip(asof_text, frames)]
                one = past_prices.same_series(answers) if len(answers) > 1 else None
                payload = {**base, "asofs": asof_text, "answers": answers, "one_series": one,
                           "columns": ["date", "close", "volume"],
                           "rows": [[d.isoformat(), float(c), float(v)] for d, c, v in
                                    zip(frames[0].index, frames[0]["close"], frames[0]["volume"])]}
                if one is False:
                    payload["other_rows"] = [[d.isoformat(), float(c), float(v)] for d, c, v in
                                             zip(frames[1].index, frames[1]["close"], frames[1]["volume"])]
                write(key, "raw", payload)
                got.update({"answers": answers, "one_series": one})
            for series in ("split", "all"):
                if series in job["series"] and not saved(key, series):
                    frame = ask(symbol, series, asofs[0])
                    write(key, series, {**base, **summary(frame), "columns": ["date", "close"],
                                        "rows": [[d.isoformat(), float(c)] for d, c in zip(frame.index, frame["close"])]})
        except Exception as exc:  # noqa: BLE001 - named in the report; asked again on the next run
            errors[key] = f"{type(exc).__name__}: {str(exc)[:160]}"
        rows.append(got)

    minutes = (time.monotonic() - started) / 60
    pulled_at = datetime.now(timezone.utc)
    for series in pull.SERIES:
        if not folder(series).is_dir():
            continue
        files = sorted(p.name for p in folder(series).glob("*.json") if p.name != manifest.MANIFEST)
        made = manifest.record(folder(series), pulled_at=pulled_at,
                               source=f"Alpaca daily bars, adjustment={series}, by an earlier ticker, read only, by "
                                      "research/workstreams/phase-1/pull_prices_earlier.py",
                               entries=[{"file": f, "rows": 1, "query": f"StockBarsRequest(adjustment={series}, {LO}..{HI})"}
                                        for f in files])
        home = REPO_RAW / "alpaca" / "phase1_2016_earlier" / series
        if home.resolve() != folder(series).resolve():
            home.mkdir(parents=True, exist_ok=True)
            os.replace(made, home / manifest.MANIFEST)
    report = {"run": engine_pin.stamp(), "requests": len(jobs), "calls_made": pacer.calls, "minutes": round(minutes, 2),
              "started_utc": now.isoformat(), "finished_utc": pulled_at.isoformat(), "errors": errors, "rows": rows}
    previous = json.loads(OUT.read_text(encoding="utf-8")).get("runs", []) if OUT.is_file() else []
    report["runs"] = previous + [{k: report[k] for k in ("started_utc", "finished_utc", "calls_made", "errors")}]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, report)
    guard.assert_scratch(paths.scratch_db())
    for row in rows:
        print(f"   {row['key']:6s} asked {row['symbol']:6s}: {row.get('answers')} one series: {row.get('one_series')}")
    print(f"calls made: {pacer.calls} in {minutes:.1f} minutes | errors: {errors}")
    print(f"wrote {OUT}")
    return 0 if not errors else 2


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main())
