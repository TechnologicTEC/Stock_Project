"""
Gate 1 (registry WS00-G1): the research rebuild loop gives exactly the engine's
own answers.

On 20 tickers (every 25th name of today's S&P 500 list) over the stored S&P 500
window, compare research/lab0/rebuild.py with
engine.screener_validation.universe_walk_forward: the same (ticker, date) points,
identical overall score, factor scores, recommendation and forward return.

Run from the repo root:
    python research/workstreams/ws-00/gate1_loop_equality.py 2026-12-02
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"

from engine import config  # noqa: F401,E402
from engine import screener_validation as validation, universe  # noqa: E402
from engine.data_sources import edgar_client  # noqa: E402
from research.lab0 import edgar_raw, load, manifest, rebuild  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
OUT = Path(__file__).resolve().parent / "results"
STEP, HORIZON = 30, 91


def sec_ticker_listing() -> dict:
    """SEC's ticker list, saved once and read from disk afterwards."""
    path = RAW / "edgar" / "company_tickers.json"
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        resp = edgar_client._throttled_get("https://www.sec.gov/files/company_tickers.json")
        path.write_bytes(resp.content)
    return json.loads(path.read_text(encoding="utf-8"))


def grid(start: date, end: date) -> list[date]:
    """The monthly job's dates (screener_validation.py:429-433)."""
    last = min(end, date.today() - timedelta(days=HORIZON))
    dates, current = [], start
    while current <= last:
        dates.append(current)
        current += timedelta(days=STEP)
    return dates


def main(snapshot_date: str) -> int:
    snapshot = RAW / "prod_snapshot" / snapshot_date
    stored = {r["cache_key"]: json.loads(r["value_json"])
              for r in manifest.read_rows(snapshot, "api_cache.universe_validation")}["universe_validation:sp500"]
    start, end = date.fromisoformat(stored["window_start"]), date.fromisoformat(stored["window_end"])
    tickers = universe.tickers("sp500")[::25]
    print(f"{len(tickers)} tickers: {tickers}")
    print(f"window {start} -> {end}, step {STEP}d, horizon {HORIZON}d")

    # --- the engine's own loop ------------------------------------------------
    engine_points = validation.universe_walk_forward(
        tickers, start, end, step_days=STEP, horizon_days=HORIZON,
        include_news=False, include_analyst=False)
    engine = {(p["ticker"], p["date"]): p for p in engine_points}
    print(f"engine loop: {len(engine)} points")

    # --- the research loop ------------------------------------------------------
    span_lo = start - timedelta(days=validation._PRICE_WARMUP_DAYS)
    span_hi = min(end + timedelta(days=HORIZON), date.today())
    names, report = load.current_names(
        tickers, span_lo, span_hi, cik_by_ticker=edgar_raw.ticker_map(sec_ticker_listing()),
        profile_rows=manifest.read_rows(snapshot, "api_cache.profile"),
        edgar_folder=RAW / "edgar" / "companyfacts")
    print(f"research load: {report}")
    rows, coverage = rebuild.score_dates(names, grid(start, end))
    research = {}
    for row in rows:
        if row["status"] != rebuild.SCORED:
            continue
        fwd = validation.forward_return_pct(row["ticker"], row["date"], HORIZON, names[row["key"]].prices)
        if fwd is None:
            continue
        research[(row["ticker"], row["date"])] = {
            "score": row["score"], "recommendation": row["recommendation"],
            "forward_return_pct": round(fwd, 2), "factors": row["factors"]}
    print(f"research loop: {len(rows)} name-dates in, {len(research)} points with a score and a return")

    # --- compare ----------------------------------------------------------------
    only_engine = sorted(set(engine) - set(research))
    only_research = sorted(set(research) - set(engine))
    differing = []
    for key in sorted(set(engine) & set(research)):
        e, r = engine[key], research[key]
        fields = [f for f in ("score", "recommendation", "forward_return_pct", "factors") if e[f] != r[f]]
        if fields:
            differing.append({"ticker": key[0], "date": key[1].isoformat(),
                              **{f: {"engine": e[f], "research": r[f]} for f in fields}})
    passed = not (only_engine or only_research or differing) and len(engine) > 0

    print(f"\npoints in both: {len(set(engine) & set(research))}")
    print(f"only in the engine's loop: {len(only_engine)} {only_engine[:5]}")
    print(f"only in the research loop: {len(only_research)} {only_research[:5]}")
    print(f"differing points: {len(differing)}")
    for d in differing[:10]:
        print("  ", d)
    not_scored = [(r["key"], r["date"].isoformat(), r["status"]) for r in rows if r["status"] != rebuild.SCORED]
    print(f"name-dates the research loop kept but could not score: {len(not_scored)} {not_scored[:6]}")

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "gate1.json").write_text(json.dumps({
        "gate": "WS00-G1", "passed": passed, "tickers": tickers,
        "window": [start.isoformat(), end.isoformat()], "step_days": STEP, "horizon_days": HORIZON,
        "n_engine_points": len(engine), "n_research_points": len(research),
        "only_engine": [[t, d.isoformat()] for t, d in only_engine],
        "only_research": [[t, d.isoformat()] for t, d in only_research],
        "differing": differing, "load_report": report, "not_scored": not_scored,
    }, indent=2), encoding="utf-8")

    guard.assert_scratch()
    print("\nGate 1 PASSED: identical points and identical scores." if passed else "\nGate 1 FAILED.")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
