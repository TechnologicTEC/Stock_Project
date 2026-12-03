"""
Gate 2(a) (registry WS00-G2): recompute the stored S&P 500 validation result
from the copied per-ticker points, with the engine's own summarize_universe, and
compare it with the stored summary. Same data, same code: it must match exactly
(mean IC to 3 dp, t to 2 dp).

Run from the repo root:
    python research/workstreams/ws-00/gate2a_stored_points.py 2026-12-02
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

from engine import screener_validation as validation  # noqa: E402
from research.lab0 import manifest  # noqa: E402

RAW = Path(__file__).resolve().parents[2] / "data" / "raw" / "prod_snapshot"
OUT = Path(__file__).resolve().parent / "results"


def load_points(folder: Path) -> tuple[list[dict], dict]:
    """The copied wf_points rows as one list of points, each tagged with its
    ticker (pooled_walk_forward adds the ticker after the cache read)."""
    points, info = [], {"rows": 0, "empty_tickers": [], "windows": set()}
    for row in manifest.read_rows(folder, "api_cache.wf_points"):
        _, ticker, *window = row["cache_key"].split(":")
        info["rows"] += 1
        info["windows"].add(":".join(window))
        pts = json.loads(row["value_json"])
        if not pts:
            info["empty_tickers"].append(ticker)
        for p in pts:
            points.append({**p, "ticker": ticker, "date": date.fromisoformat(p["date"])})
    info["windows"] = sorted(info["windows"])
    return points, info


def main(snapshot_date: str) -> int:
    folder = RAW / snapshot_date
    if problems := manifest.verify(folder):
        print("snapshot changed since it was recorded:", problems)
        return 1

    stored = {r["cache_key"]: json.loads(r["value_json"])
              for r in manifest.read_rows(folder, "api_cache.universe_validation")}["universe_validation:sp500"]
    points, info = load_points(folder)
    again = validation.summarize_universe(points, horizon_days=stored["horizon_days"],
                                          step_days=stored["step_days"])

    print(f"copied wf_points: {info['rows']} tickers, windows {info['windows']}, "
          f"{len(points)} points, tickers with no points: {info['empty_tickers'] or 'none'}")

    def line(label, a, b):
        same = a == b
        print(f"  {label:34} stored {a!s:>9}   recomputed {b!s:>9}   {'same' if same else 'DIFFERENT'}")
        return same

    ok = True
    ok &= line("points", stored["n_points"], again["n_points"])
    ok &= line("tickers with points", stored["n_tickers"], again["n_tickers"])
    for field in ("mean_ic", "t_stat", "n_dates", "n_dates_eff", "hit_rate", "ic_ir"):
        ok &= line(f"composite {field}", stored["overall"].get(field), again["overall"].get(field))
    for factor in ("valuation", "growth", "profitability", "momentum", "sentiment", "analyst_confidence"):
        for field in ("mean_ic", "t_stat", "n_dates"):
            ok &= line(f"{factor} {field}", stored["factor_ic"][factor].get(field),
                       again["factor_ic"][factor].get(field))
    ok &= line("single-test bar", stored["t_single"], again["t_single"])
    ok &= line("factor bar (n_tests)", (stored["t_threshold"], stored["n_tests"]),
               (again["t_threshold"], again["n_tests"]))

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "gate2a.json").write_text(json.dumps({
        "gate": "WS00-G2 (a)", "snapshot": snapshot_date, "passed": bool(ok),
        "stored": {k: stored[k] for k in ("overall", "factor_ic", "n_points", "n_tickers",
                                           "t_single", "t_threshold", "n_tests",
                                           "window_start", "window_end", "generated_at")},
        "recomputed": again, "copied_points": {**info, "n_points": len(points)},
    }, indent=2, default=str), encoding="utf-8")

    guard.assert_scratch()
    print("\nGate 2(a) PASSED: the stored result is reproduced exactly." if ok
          else "\nGate 2(a) FAILED: see the DIFFERENT lines.")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
