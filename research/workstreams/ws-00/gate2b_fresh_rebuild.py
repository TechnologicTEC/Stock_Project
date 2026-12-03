"""
Gate 2(b) (registry WS00-G2): a fresh rebuild reproduces the stored validation.

For each universe: today's list, the stored window, the monthly job's grid (every
30 days, 91-day forward return, price-only), market cap as the engine computes
it. Scored by the research loop from freshly pulled SEC filings and prices, then
summarised with the engine's own summarize_universe.

Pass if the composite's mean IC is within 0.005 and its t within 0.30 of the
stored run (tolerance fixed in the registry before this ran).

Also compares, point by point, with the per-ticker points production stored
(S&P 500 only: the S&P 400 points are not in production), so any gap can be
traced to names and dates instead of being explained away.

Saves the scored panel to research/data/panels/phase0/<universe>_R.parquet.

Run from the repo root, after cold_pull.py:
    python research/workstreams/ws-00/gate2b_fresh_rebuild.py 2026-12-02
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

import pandas as pd  # noqa: E402

from engine import config  # noqa: F401,E402
from engine import screener_validation as validation, universe  # noqa: E402
from research.lab0 import edgar_raw, load, manifest, rebuild  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate1_loop_equality import HORIZON, RAW, STEP, grid, sec_ticker_listing  # noqa: E402
from gate2a_stored_points import load_points  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PANELS = ROOT / "data" / "panels" / "phase0"
OUT = Path(__file__).resolve().parent / "results"
IC_TOLERANCE, T_TOLERANCE = 0.005, 0.30


def unrounded(points: list[dict], factor: str | None = None) -> dict:
    """Mean IC and t without the 3- and 2-decimal rounding the summary applies,
    using the engine's own per-date ICs and the same formula
    (screener_validation.py:730-736)."""
    ics = pd.Series(validation.per_date_ics(points, factor=factor))
    eff = max(1.0, len(ics) * min(STEP / HORIZON, 1.0))
    sd = float(ics.std(ddof=1))
    return {"mean_ic": float(ics.mean()), "t_stat": float(ics.mean() / (sd / eff ** 0.5)),
            "n_dates": int(len(ics)), "n_dates_eff": eff}


def run(name: str, stored: dict, snapshot: Path, ciks: dict, profile_rows: list[dict]) -> dict:
    start, end = date.fromisoformat(stored["window_start"]), date.fromisoformat(stored["window_end"])
    span_lo = start - timedelta(days=validation._PRICE_WARMUP_DAYS)
    span_hi = min(end + timedelta(days=HORIZON), date.today())
    tickers = list(universe.tickers(name))
    dates = grid(start, end)
    print(f"\n=== {name}: {len(tickers)} names x {len(dates)} dates, {start} -> {end} ===", flush=True)

    names, report = load.current_names(tickers, span_lo, span_hi, cik_by_ticker=ciks,
                                       profile_rows=profile_rows,
                                       edgar_folder=RAW / "edgar" / "companyfacts")
    print(f"loaded {report['n_loaded']} of {report['n_requested']} | no CIK {report['no_cik']} | "
          f"facts errors {report['facts_error']} | no prices {report['no_prices']} | "
          f"price errors {report['price_error']} | no profile {report['no_profile']}", flush=True)

    rows, coverage = rebuild.score_dates(names, dates)
    points, no_return = [], 0
    for row in rows:
        row["fwd_91d_price"] = None
        if row["status"] != rebuild.SCORED:
            continue
        fwd = validation.forward_return_pct(row["ticker"], row["date"], HORIZON, names[row["key"]].prices)
        if fwd is None:
            no_return += 1
            continue
        row["fwd_91d_price"] = round(fwd, 2)
        points.append({"date": row["date"], "ticker": row["ticker"], "score": row["score"],
                       "recommendation": row["recommendation"],
                       "forward_return_pct": row["fwd_91d_price"], "factors": row["factors"]})

    statuses = pd.Series([r["status"] for r in rows]).value_counts().to_dict()
    n_in = len(rows)
    print(f"name-dates in {n_in} | {statuses} | scored but no forward return {no_return} | "
          f"points {len(points)} ({len(points) / n_in:.1%})")
    per_date = pd.DataFrame(coverage)
    print(f"scored per date: min {per_date['n_scored'].min()}, median {int(per_date['n_scored'].median())}, "
          f"max {per_date['n_scored'].max()} of {per_date['n_in'].iloc[0]}")
    by_sector: dict[str, dict] = {}
    for day in coverage:
        for bucket, c in day["by_sector"].items():
            agg = by_sector.setdefault(bucket, {"in": 0, "scored": 0})
            agg["in"] += c["in"]
            agg["scored"] += c["scored"]
    print("percent not scored, by sector: " + ", ".join(
        f"{b} {1 - c['scored'] / c['in']:.1%}" for b, c in sorted(by_sector.items())))

    summary = validation.summarize_universe(points, horizon_days=HORIZON, step_days=STEP)
    fresh, was = unrounded(points), stored["overall"]
    d_ic, d_t = fresh["mean_ic"] - was["mean_ic"], fresh["t_stat"] - was["t_stat"]
    passed = abs(d_ic) <= IC_TOLERANCE and abs(d_t) <= T_TOLERANCE
    print(f"composite: stored IC {was['mean_ic']} t {was['t_stat']} ({stored['n_points']} points, "
          f"{stored['n_tickers']} names) | fresh IC {fresh['mean_ic']:.4f} t {fresh['t_stat']:.2f} "
          f"({len(points)} points, {summary['n_tickers']} names) | "
          f"difference IC {d_ic:+.4f} t {d_t:+.2f} -> {'PASS' if passed else 'FAIL'}")
    for factor in ("valuation", "growth", "profitability", "momentum"):
        s, f = stored["factor_ic"][factor], unrounded(points, factor)
        print(f"  {factor:14} stored IC {s['mean_ic']:+.3f} t {s['t_stat']:+.2f} | "
              f"fresh IC {f['mean_ic']:+.4f} t {f['t_stat']:+.2f}")

    PANELS.mkdir(parents=True, exist_ok=True)
    frame = rebuild.to_frame(rows)
    frame["fwd_91d_price"] = [r["fwd_91d_price"] for r in rows]
    frame.insert(0, "universe", name)
    frame.to_parquet(PANELS / f"{name}_R.parquet", index=False)

    return {"universe": name, "passed": bool(passed), "window": [start.isoformat(), end.isoformat()],
            "n_names": len(tickers), "n_dates": len(dates), "name_dates_in": n_in, "statuses": statuses,
            "scored_without_forward_return": no_return, "n_points": len(points),
            "load_report": report, "fresh": fresh, "fresh_summary": summary,
            "stored": {"overall": was, "factor_ic": stored["factor_ic"], "n_points": stored["n_points"],
                       "n_tickers": stored["n_tickers"], "generated_at": stored.get("generated_at")},
            "difference": {"mean_ic": d_ic, "t_stat": d_t},
            "tolerance": {"mean_ic": IC_TOLERANCE, "t_stat": T_TOLERANCE},
            "coverage_by_date": [{**d, "date": d["date"].isoformat()} for d in coverage],
            "points": points}


def compare_with_stored_points(points: list[dict], snapshot: Path) -> dict:
    """Fresh S&P 500 points against the ones production stored on 1 Dec 2026."""
    stored_points, _ = load_points(snapshot)
    old = {(p["ticker"], p["date"]): p for p in stored_points}
    new = {(p["ticker"], p["date"]): p for p in points}
    both = sorted(set(old) & set(new))
    score_diff = pd.Series([new[k]["score"] - old[k]["score"] for k in both])
    ret_diff = pd.Series([new[k]["forward_return_pct"] - old[k]["forward_return_pct"] for k in both])
    factor_changed = {}
    for factor in ("valuation", "growth", "profitability", "momentum"):
        factor_changed[factor] = int(sum(
            1 for k in both if (new[k]["factors"] or {}).get(factor) != (old[k]["factors"] or {}).get(factor)))
    worst = sorted(both, key=lambda k: -abs(new[k]["score"] - old[k]["score"]))[:10]
    changed_names = pd.Series([k[0] for k in both if abs(new[k]["score"] - old[k]["score"]) > 0.05]).value_counts()
    out = {
        "points_in_both": len(both),
        "only_stored": len(set(old) - set(new)), "only_fresh": len(set(new) - set(old)),
        "only_stored_names": sorted({k[0] for k in set(old) - set(new)})[:40],
        "only_fresh_names": sorted({k[0] for k in set(new) - set(old)})[:40],
        "score_identical": int((score_diff.abs() < 1e-9).sum()),
        "score_within_1_point": int((score_diff.abs() <= 1.0).sum()),
        "score_max_abs_difference": float(score_diff.abs().max()),
        "return_identical": int((ret_diff.abs() < 0.005).sum()),
        "return_within_1_point": int((ret_diff.abs() <= 1.0).sum()),
        "factor_score_changed": factor_changed,
        "names_with_any_changed_score": int(len(changed_names)),
        "names_with_most_changed_dates": changed_names.head(15).to_dict(),
        "largest_score_changes": [
            {"ticker": k[0], "date": k[1].isoformat(), "stored": old[k]["score"], "fresh": new[k]["score"],
             "stored_factors": old[k]["factors"], "fresh_factors": new[k]["factors"]} for k in worst],
    }
    print(f"\npoint by point against production's stored S&P 500 points:")
    print(f"  in both {out['points_in_both']} | only stored {out['only_stored']} {out['only_stored_names'][:8]} | "
          f"only fresh {out['only_fresh']} {out['only_fresh_names'][:8]}")
    print(f"  score identical {out['score_identical']} ({out['score_identical'] / len(both):.1%}) | "
          f"within 1 point {out['score_within_1_point']} | largest change {out['score_max_abs_difference']:.1f}")
    print(f"  forward return identical {out['return_identical']} ({out['return_identical'] / len(both):.1%}) | "
          f"within 1 point {out['return_within_1_point']}")
    print(f"  ticker-dates whose factor score changed: {factor_changed}")
    print(f"  names with a changed score: {out['names_with_any_changed_score']}; "
          f"most affected: {out['names_with_most_changed_dates']}")
    return out


def main(snapshot_date: str) -> int:
    snapshot = RAW / "prod_snapshot" / snapshot_date
    stored = {r["cache_key"].split(":")[1]: json.loads(r["value_json"])
              for r in manifest.read_rows(snapshot, "api_cache.universe_validation")}
    profile_rows = manifest.read_rows(snapshot, "api_cache.profile")
    ciks = edgar_raw.ticker_map(sec_ticker_listing())

    results = {}
    for name in sys.argv[2:] or ["sp500", "sp400"]:
        results[name] = run(name, stored[name], snapshot, ciks, profile_rows)
        if name == "sp500":
            results[name]["against_stored_points"] = compare_with_stored_points(results[name]["points"], snapshot)
        del results[name]["points"]

    OUT.mkdir(parents=True, exist_ok=True)
    for name, result in results.items():
        (OUT / f"gate2b_{name}.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    guard.assert_scratch()
    ok = all(r["passed"] for r in results.values())
    print("\nGate 2(b) " + ("PASSED for every universe run." if ok else "FAILED for at least one universe."))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
