"""Daily closes from 4 January 2016 for every name that was an index member
before September 2021 (plan tasks 2.7 and 2.8; approved by the owner on 4 Dec 2026).

Three series per name, one file each, under research/data/raw/alpaca/phase1_2016/:
  raw/    as traded: close and volume (volume tells a traded bar from a padded one)
  split/  split-adjusted close
  all/    fully adjusted close (splits, dividends, spin-offs), for total returns

Who is asked for, and how:
- a name Phase 0 already holds is asked for exactly as Phase 0 asked (the same
  symbol and "as of" day, read from its saved request), over the longer span;
- a name new to the lab is asked for by the ticker the change log removed it
  under, as of 15 and 45 days before the removal. The raw series is asked on
  both days and the two answers must be one series.

Rules (research/lab/pull.py): the scratch database first; the two Alpaca
market-data keys and nothing else from the main folder's .env; only between
noon and midnight NZ; no faster than 100 calls a minute; a file already saved
is never asked for again. Alpaca is read only.

NOTHING IS COMPUTED HERE. No score and no return, for any date. The report
counts bars and dates.

    RESEARCH_DATA_ROOT=<data folder> python research/workstreams/phase-1/pull_prices_2016.py --dry-run
    RESEARCH_DATA_ROOT=<data folder> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/pull_prices_2016.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

DRY_RUN = "--dry-run" in sys.argv
# --later: the names that joined an index only after August 2021 (approved by the owner on 4 Dec 2026, after the
# match against Phase 0 found the lab had no price file for them). Same span, same three series, same folder.
LATER = "--later" in sys.argv
ONLY = next((int(arg.split("=", 1)[1]) for arg in sys.argv if arg.startswith("--only=")), None)   # a first few names, to check the files

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

if DRY_RUN:
    guard.use_scratch(paths.scratch_db())      # no keys are read for a dry run
else:
    pull.start_up()

import json  # noqa: E402
import os  # noqa: E402
import time  # noqa: E402
from datetime import date, datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin  # noqa: E402
from research.lab0 import manifest, past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / ("pull_prices_later.json" if LATER else "pull_prices_2016.json")
MEMBERSHIP = HERE / "results" / "membership_2016.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"               # where this working copy keeps manifests
LO, HI = pull.FIRST_BAR, date(2026, 11, 30)               # Phase 0's saved series end on 30 Nov 2026
# Left out on purpose, each by name.
LEAVE_OUT = {
    "ACE": "the owner's ruling of 3 Dec 2026 (registry WS00-H2016, gate_0_ruling_on_ace): a change-log quirk. "
           "The log removes ticker ACE under the name Chubb, but ACE was the buyer. The company that left "
           "(the old Chubb Corp) did so in mid-January 2016 and can never enter the test.",
}


def folder(series: str) -> Path:
    return paths.raw("alpaca", "phase1_2016", series)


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


def load_jobs() -> tuple[list[dict], dict]:
    names = json.loads(MEMBERSHIP.read_text(encoding="utf-8"))["names_before_2021_09"]
    source = paths.must_exist(paths.raw("alpaca", "raw_and_split"))
    known, no_request = [], []
    for key in names["known_names"]:
        path = source / f"{past_prices.file_stem(key)}.json"
        if not path.is_file():
            no_request.append(key)
            continue
        request = json.loads(path.read_text(encoding="utf-8"))
        known.append({"key": key, "symbol": request["symbol"], "asof": request.get("asof")})
    jobs = pull.build_jobs(known, names["new_names"], leave_out=LEAVE_OUT)
    notes = {"known_names": len(names["known_names"]), "new_names": len(names["new_names"]),
             "known_with_no_phase0_request": no_request,
             "left_out": {key: why for key, why in LEAVE_OUT.items()}}
    return jobs, notes


def load_later_jobs() -> tuple[list[dict], dict]:
    """The names in Phase 0's monthly panels (index members or on today's lists in 2021-26) that the
    first pull's list did not hold, because they were not members before September 2021. Each is asked
    for exactly as Phase 0 asked (the same symbol and "as of" day), over the longer span."""
    import pandas as pd

    names = json.loads(MEMBERSHIP.read_text(encoding="utf-8"))["names_before_2021_09"]
    first_list = set(names["known_names"]) | {row["key"] for row in names["new_names"]}
    in_panels: set[str] = set()
    for index in ("sp500", "sp400"):
        panel = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")), columns=["key"])
        in_panels |= set(panel["key"])
    later = sorted(in_panels - first_list)
    source = paths.must_exist(paths.raw("alpaca", "raw_and_split"))
    known, no_request = [], []
    for key in later:
        path = source / f"{past_prices.file_stem(key)}.json"
        if not path.is_file():
            no_request.append(key)
            continue
        request = json.loads(path.read_text(encoding="utf-8"))
        known.append({"key": key, "symbol": request["symbol"], "asof": request.get("asof")})
    jobs = pull.build_jobs(known, [], leave_out=LEAVE_OUT)
    notes = {"known_names": len(later), "new_names": 0, "known_with_no_phase0_request": no_request,
             "names_in_phase0_panels": len(in_panels), "of_which_on_the_first_pulls_list": len(in_panels & first_list),
             "left_out": {key: why for key, why in LEAVE_OUT.items() if key in later}}
    return jobs, notes


def summary(frame) -> dict:
    return {"bars": int(len(frame)),
            "first": frame.index[0].isoformat() if len(frame) else None,
            "last": frame.index[-1].isoformat() if len(frame) else None}


def main() -> int:
    jobs, notes = load_later_jobs() if LATER else load_jobs()
    if ONLY is not None:
        jobs = jobs[:ONLY] + [job for job in jobs if job["kind"] == "new"][:ONLY]
    already = {(job["key"], series) for job in jobs for series in pull.SERIES if saved(job["key"], series)}
    to_make = pull.call_count(jobs, already_saved=already)
    total = pull.call_count(jobs)
    minutes = to_make / pull.MAX_CALLS_A_MINUTE
    print(f"names: {len(jobs)} ({sum(j['kind'] == 'known' for j in jobs)} known, "
          f"{sum(j['kind'] == 'new' for j in jobs)} new) | left out: {list(notes['left_out'])} | "
          f"known with no Phase 0 request: {notes['known_with_no_phase0_request']}")
    print(f"span {LO} to {HI} | calls in all: {total} | already saved: {total - to_make} | "
          f"TO MAKE NOW: {to_make} | at {pull.MAX_CALLS_A_MINUTE} a minute: at least {minutes:.0f} minutes")
    now = datetime.now(timezone.utc)
    print(f"now {now.astimezone(pull.NZ):%a %d %b %H:%M} NZ | inside the noon-to-midnight window: {pull.in_window(now)}")
    if DRY_RUN:
        print("dry run: no key was read and no call was made")
        return 0
    if not pull.in_window(now):
        print("outside the window: nothing asked")
        return 3

    from engine.data_sources import alpaca_client

    client = alpaca_client._data_client()
    pacer = pull.Pacer()
    started = time.monotonic()
    errors: dict[str, str] = {}
    stopped_at = None

    def ask(symbol: str, adjustment: str, asof):
        pacer.wait()
        return past_prices.plain_bars(symbol, LO, HI, client, adjustment=adjustment, asof=asof)

    for i, job in enumerate(jobs, start=1):
        if not pull.in_window(datetime.now(timezone.utc)):
            stopped_at = job["key"]
            break
        key, symbol, asofs = job["key"], job["symbol"], job["asofs"]
        asof_text = [d.isoformat() if d else None for d in asofs]
        base = {"key": key, "symbol": symbol, "kind": job["kind"], "asof": asof_text[0],
                "span": [LO.isoformat(), HI.isoformat()],
                # When this file was asked for. An adjusted close depends on the day it is asked.
                "pulled_utc": datetime.now(timezone.utc).isoformat()}
        try:
            if not saved(key, "raw"):
                frames = [ask(symbol, "raw", asof) for asof in asofs]
                answers = [{"asof": text, **summary(frame)} for text, frame in zip(asof_text, frames)]
                one = past_prices.same_series(answers) if len(answers) > 1 else None
                payload = {**base, "asofs": asof_text, "answers": answers, "one_series": one,
                           "columns": ["date", "close", "volume"],
                           "rows": [[d.isoformat(), float(c), float(v)] for d, c, v in
                                    zip(frames[0].index, frames[0]["close"], frames[0]["volume"])]}
                if one is False:        # kept so the difference can be looked at; the name is not used as it is
                    payload["other_rows"] = [[d.isoformat(), float(c), float(v)] for d, c, v in
                                             zip(frames[1].index, frames[1]["close"], frames[1]["volume"])]
                write(key, "raw", payload)
            for series in ("split", "all"):
                if not saved(key, series):
                    frame = ask(symbol, series, asofs[0])
                    write(key, series, {**base, **summary(frame), "columns": ["date", "close"],
                                        "rows": [[d.isoformat(), float(c)] for d, c in zip(frame.index, frame["close"])]})
        except Exception as exc:  # noqa: BLE001 - named in the report; the name is asked again on the next run
            errors[key] = f"{type(exc).__name__}: {str(exc)[:160]}"
        if i % 50 == 0:
            print(f"  {i}/{len(jobs)} names | {pacer.calls} calls | {(time.monotonic() - started) / 60:.1f} min | "
                  f"errors {len(errors)}", flush=True)

    minutes_taken = (time.monotonic() - started) / 60
    report = {"run": engine_pin.stamp(), "span": [LO.isoformat(), HI.isoformat()], **notes,
              "calls_made": pacer.calls, "minutes": round(minutes_taken, 1),
              "calls_a_minute": round(pacer.calls / minutes_taken, 1) if minutes_taken else None,
              "started_utc": now.isoformat(), "finished_utc": datetime.now(timezone.utc).isoformat(),
              "stopped_by_the_window_at": stopped_at, "errors": errors, "series": {}}
    pulled_at = datetime.now(timezone.utc)
    for series in pull.SERIES:
        files = sorted(p.name for p in folder(series).glob("*.json") if p.name != manifest.MANIFEST)
        made = manifest.record(folder(series), pulled_at=pulled_at,
                               source=f"Alpaca daily bars, adjustment={series}, read only, by "
                                      "research/workstreams/phase-1/pull_prices_2016.py",
                               entries=[{"file": f, "rows": 1, "query": f"StockBarsRequest(adjustment={series}, {LO}..{HI})"}
                                        for f in files])
        home = REPO_RAW / "alpaca" / "phase1_2016" / series
        if home.resolve() != folder(series).resolve():       # keep the manifest in this working copy's git
            home.mkdir(parents=True, exist_ok=True)
            os.replace(made, home / manifest.MANIFEST)
        missing = [job["key"] for job in jobs if not saved(job["key"], series)]
        report["series"][series] = {"files": len(files), "names_not_saved": missing}
        print(f"{series}: {len(files)} files | not saved: {len(missing)}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, report)
    guard.assert_scratch(paths.scratch_db())
    print(f"calls made: {pacer.calls} in {minutes_taken:.1f} minutes | errors: {len(errors)} | "
          f"stopped by the window at: {stopped_at}")
    print(f"wrote {OUT}")
    return 0 if not errors and stopped_at is None else 2


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main())
