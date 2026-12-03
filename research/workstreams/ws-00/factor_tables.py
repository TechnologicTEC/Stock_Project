"""
Factor tables on both grids (registry WS00-F1, F2, F3, R1) and the grid M
halves of the survivorship and split tests (WS00-U1, WS00-S1).

Two versions of every number:
  platform  today's list on every date, the engine's market cap (what the
            monthly job measures);
  baseline  every member on the date, the corrected market cap.

Per universe and grid: each factor and the composite on its own, raw and
sector-neutral; what each factor adds beyond the other three; the composite
against valuation alone; total against price-only returns.

Grid R: every 30 days, 91 calendar days. Grid M: month by month, 21, 63, 126 and
252 trading days from the first trading day's close. Same engine statistics
(research/lab0/stats.py). The bar is Student's t at the effective number of
independent dates; for the four factors as a family it is Bonferroni's.

Run from the repo root, after build_return_panel.py:
    python research/workstreams/ws-00/factor_tables.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import pandas as pd  # noqa: E402

from engine import config  # noqa: F401,E402
from engine import screener_validation as validation  # noqa: E402
from research.lab0 import rebuild, stats  # noqa: E402

HERE = Path(__file__).resolve().parent
PANELS = HERE.parents[1] / "data" / "panels" / "phase0"
FACTORS = ("valuation", "growth", "profitability", "momentum")
VERSIONS = {  # name: (set column, composite column, valuation column)
    "platform": ("in_A", "score", "f_valuation"),
    "A_corrected": ("in_A", "score_corrected", "f_valuation_corrected"),
    "D_engine": ("in_D", "score", "f_valuation"),
    "baseline": ("in_D", "score_corrected", "f_valuation_corrected"),
}
GRIDS = {  # name: (panel, return stem, step, horizon)
    "R_91d": ("R", "fwd_91d", 30, 91),
    "M_21d": ("M", "fwd_21d", 21, 21),
    "M_63d": ("M", "fwd_63d", 21, 63),
    "M_126d": ("M", "fwd_126d", 21, 126),
    "M_252d": ("M", "fwd_252d", 21, 252),
}


def points(frame: pd.DataFrame, version: str, return_column: str) -> list[dict]:
    member, composite, valuation = VERSIONS[version]
    sub = frame[frame[member] & (frame["status"] == rebuild.SCORED) & frame[return_column].notna()]
    columns = {"valuation": valuation, **{f: f"f_{f}" for f in FACTORS[1:]}}
    out = []
    for row in sub.itertuples():
        out.append({"date": row.date, "ticker": row.key, "sector": row.sector_bucket,
                    "score": getattr(row, composite), "forward_return_pct": getattr(row, return_column),
                    "factors": {f: (getattr(row, c) if pd.notna(getattr(row, c)) else None)
                                for f, c in columns.items()}})
    return out


def cell(pts: list[dict], step: int, horizon: int) -> dict:
    """Everything registered for one universe, grid, version and return."""
    def summary(series):
        return stats.summarise(series, step_days=step, horizon_days=horizon)

    out, raw = {}, {}
    for factor in (None, *FACTORS):
        name = factor or "composite"
        raw[name] = stats.ic_by_date(pts, factor=factor)
        neutral_points, left_out = stats.sector_neutral(pts, factor=factor)
        entry = {"raw": summary(raw[name]), "sector_neutral": summary(stats.ic_by_date(neutral_points)),
                 "sector_neutral_left_out": left_out}
        if factor:
            others = [f for f in FACTORS if f != factor]
            entry["incremental"] = summary(stats.ic_by_date(stats.residual_points(pts, factor, others)))
        out[name] = entry
    out["composite_minus_valuation"] = stats.paired(raw["composite"], raw["valuation"],
                                                    step_days=step, horizon_days=horizon)
    out["returns"] = stats.group_returns(pts)
    first = out["composite"]["raw"]
    df = first["n_dates_eff"] - 1
    out["bars"] = {"single": first["t_bar"], "four_factors": validation.bonferroni_t_threshold(len(FACTORS), df=df),
                   "n_dates": first["n_dates"], "n_dates_eff": first["n_dates_eff"]}
    out["n_points"] = len(pts)
    out["_raw"] = raw
    return out


def strip(entry: dict) -> dict:
    return {k: v for k, v in entry.items() if k != "_raw"}


def main() -> int:
    results = {}
    for universe in ("sp500", "sp400"):
        frames = {"R": pd.read_parquet(PANELS / f"panel_R_{universe}.parquet"),
                  "M": pd.read_parquet(PANELS / f"panel_M_{universe}.parquet")}
        out = {}
        for grid, (panel, stem, step, horizon) in GRIDS.items():
            cells = {(v, r): cell(points(frames[panel], v, f"{stem}_{r}"), step, horizon)
                     for v in VERSIONS for r in ("price", "total")}
            entry = {f"{v}_{r}": strip(c) for (v, r), c in cells.items()}
            # paired comparisons, on the same dates
            entry["paired"] = {}
            for r in ("price", "total"):
                for name in ("composite", *FACTORS):
                    def diff(a, b, name=name, r=r):
                        return stats.paired(cells[(a, r)]["_raw"][name], cells[(b, r)]["_raw"][name],
                                            step_days=step, horizon_days=horizon)
                    entry["paired"][f"{name}_{r}"] = {
                        "platform_minus_baseline": diff("platform", "baseline"),
                        "universe_A_minus_D_engine_cap": diff("platform", "D_engine"),
                        "universe_A_minus_D_corrected_cap": diff("A_corrected", "baseline"),
                        "cap_engine_minus_corrected_set_A": diff("platform", "A_corrected"),
                        "cap_engine_minus_corrected_set_D": diff("D_engine", "baseline"),
                    }
            for v in VERSIONS:
                for name in ("composite", *FACTORS):
                    entry["paired"].setdefault("total_minus_price", {})[f"{name}_{v}"] = stats.paired(
                        cells[(v, "total")]["_raw"][name], cells[(v, "price")]["_raw"][name],
                        step_days=step, horizon_days=horizon)
            out[grid] = entry
        results[universe] = out

        # ---- printed tables ----------------------------------------------------
        def line(grid, version, r, name, kind="raw"):
            s = out[grid][f"{version}_{r}"][name][kind]
            return f"{s['mean']:+.4f} ({s['t_stat']:+.2f})" if s["mean"] is not None else "n/a"

        print(f"\n================ {universe} ================")
        for grid in GRIDS:
            b = out[grid]["baseline_total"]["bars"]
            print(f"\n{grid}: {b['n_dates']} dates, {b['n_dates_eff']:.1f} effective; bar {b['single']:.2f} "
                  f"(four factors {b['four_factors']:.2f})")
            print(f"{'':14}{'platform price':>17}{'baseline price':>17}{'baseline total':>17}"
                  f"{'sector-neutral':>17}{'incremental':>17}")
            for name in ("composite", *FACTORS):
                print(f"{name:14}{line(grid, 'platform', 'price', name):>17}{line(grid, 'baseline', 'price', name):>17}"
                      f"{line(grid, 'baseline', 'total', name):>17}"
                      f"{line(grid, 'baseline', 'total', name, 'sector_neutral'):>17}"
                      + (f"{line(grid, 'baseline', 'total', name, 'incremental'):>17}" if name != 'composite' else ""))
            c = out[grid]["baseline_total"]["composite_minus_valuation"]
            ret = out[grid]["baseline_total"]["returns"]
            tp = out[grid]["paired"]["total_minus_price"]
            print(f"   composite minus valuation {c['mean']:+.4f} (t {c['t_stat']:+.2f}) | total minus price-only: "
                  + ", ".join(f"{n} {tp[f'{n}_baseline']['mean']:+.4f} (t {tp[f'{n}_baseline']['t_stat']:+.2f})"
                              for n in ("composite", "valuation")))
            print(f"   universe return {ret['universe_mean_return']:+.2f}% | top fifth minus universe "
                  f"{ret['top_minus_universe']:+.2f} | top minus bottom {ret['top_minus_bottom']:+.2f}")
        print("\nGrid M, 21 trading days, total return: the 2 x 2")
        for name in ("composite", "valuation"):
            p = out["M_21d"]["paired"][f"{name}_total"]
            print(f"   {name:10} A engine {line('M_21d', 'platform', 'total', name)} | A corrected "
                  f"{line('M_21d', 'A_corrected', 'total', name)} | D engine {line('M_21d', 'D_engine', 'total', name)} "
                  f"| D corrected {line('M_21d', 'baseline', 'total', name)}")
            print(f"   {'':10} universe A-D (engine cap) {p['universe_A_minus_D_engine_cap']['mean']:+.4f} "
                  f"(t {p['universe_A_minus_D_engine_cap']['t_stat']:+.2f}) | cap engine-corrected (set D) "
                  f"{p['cap_engine_minus_corrected_set_D']['mean']:+.4f} (t {p['cap_engine_minus_corrected_set_D']['t_stat']:+.2f})"
                  f" | platform - baseline {p['platform_minus_baseline']['mean']:+.4f} "
                  f"(t {p['platform_minus_baseline']['t_stat']:+.2f})", flush=True)

    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "factor_tables.json").write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
