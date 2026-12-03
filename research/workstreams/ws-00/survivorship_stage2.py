"""
Survivorship, stage 2 (registry WS00-U1, sets A and B).

A = today's list applied to every date (what the platform does).
B = the names of today's S&P 500 and S&P 400 lists that were members of this
    index on that date, each placed in the index it was in then.

B removes the look-ahead in WHO IS INCLUDED (a 2022 mid cap that has since been
promoted is no longer scored as a large cap in 2022). It cannot add the members
that have left both lists; that is stages 3 and 4. So B is still a survivor set,
and the report says how many true members it is missing on each date.

Same grid, horizon and return as the stored validation (every 30 days, 91-day
price-only return), same engine statistics, compared paired per date.

Run from the repo root, after membership_stage1.py:
    python research/workstreams/ws-00/survivorship_stage2.py 2026-12-02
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
from engine import price_history, screener_validation as validation, universe  # noqa: E402
from research.lab0 import edgar_raw, load, manifest, rebuild, stats  # noqa: E402
from research.lab0.rebuild import NameData  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate1_loop_equality import HORIZON, RAW, STEP, grid, sec_ticker_listing  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PANELS = ROOT / "data" / "panels" / "phase0"
OUT = Path(__file__).resolve().parent / "results"
FACTORS = (None, "valuation", "growth", "profitability", "momentum")


def label(factor):
    return factor or "composite"


def main(snapshot_date: str) -> int:
    snapshot = RAW / "prod_snapshot" / snapshot_date
    stored = {r["cache_key"].split(":")[1]: json.loads(r["value_json"])
              for r in manifest.read_rows(snapshot, "api_cache.universe_validation")}
    windows = {n: (date.fromisoformat(stored[n]["window_start"]), date.fromisoformat(stored[n]["window_end"]))
               for n in ("sp500", "sp400")}
    spans = {n: (s - timedelta(days=validation._PRICE_WARMUP_DAYS), min(e + timedelta(days=HORIZON), date.today()))
             for n, (s, e) in windows.items()}
    wide = (min(lo for lo, _ in spans.values()), max(hi for _, hi in spans.values()))
    todays = {n: set(universe.tickers(n)) for n in windows}
    union = sorted(todays["sp500"] | todays["sp400"])

    # --reuse: recompute the comparison from the scored panels already saved (the
    # scores do not depend on membership; only who is in set B does).
    reuse = "--reuse" in sys.argv and all((PANELS / f"union_on_{n}_grid_R.parquet").is_file() for n in windows)
    names, report = {}, {"reused_saved_panels": True}
    if not reuse:
        print(f"loading {len(union)} names over {wide[0]} -> {wide[1]}", flush=True)
        names, report = load.current_names(
            union, wide[0], wide[1], cik_by_ticker=edgar_raw.ticker_map(sec_ticker_listing()),
            profile_rows=manifest.read_rows(snapshot, "api_cache.profile"),
            edgar_folder=RAW / "edgar" / "companyfacts")
        print(f"loaded {report['n_loaded']} | no CIK {report['no_cik']} | facts errors {list(report['facts_error'])} | "
              f"no prices {report['no_prices']} | price errors {list(report['price_error'])}", flush=True)

    results = {}
    for index, (start, end) in windows.items():
        lo, hi = spans[index]
        # Each name's prices cut to this index's own span, so set A is scored on
        # exactly what the stored run (and Gate 2b) saw.
        dates = grid(start, end)
        if reuse:
            print(f"\n=== {index}: reusing the saved scored panel ===", flush=True)
            frame = pd.read_parquet(PANELS / f"union_on_{index}_grid_R.parquet").drop(
                columns=["in_A", "in_B", "universe"])
        else:
            cut = {k: NameData(key=n.key, ticker=n.ticker, pit=n.pit, profile=n.profile,
                               prices=price_history.window(n.prices, lo, hi)) for k, n in names.items()}
            print(f"\n=== {index}: scoring {len(cut)} names x {len(dates)} dates ===", flush=True)
            rows, _ = rebuild.score_dates(cut, dates)
            frame = rebuild.to_frame(rows)
            frame["fwd_91d_price"] = [
                (lambda f: round(f, 2) if f is not None else None)(
                    validation.forward_return_pct(r["ticker"], r["date"], HORIZON, cut[r["key"]].prices))
                if r["status"] == rebuild.SCORED else None for r in rows]
        members = pd.read_parquet(PANELS / f"membership_{index}.parquet")
        member_keys = {d: set(g["key"]) for d, g in members.groupby("date")}
        frame["in_A"] = frame["key"].isin(todays[index])
        frame["in_B"] = [k in member_keys[d] for k, d in zip(frame["key"], frame["date"])]
        PANELS.mkdir(parents=True, exist_ok=True)
        frame.assign(universe=index).to_parquet(PANELS / f"union_on_{index}_grid_R.parquet", index=False)

        usable = frame[(frame["status"] == rebuild.SCORED) & frame["fwd_91d_price"].notna()]

        def points(mask) -> list[dict]:
            sub = usable[mask(usable)]
            return [{"date": r.date, "ticker": r.key, "score": r.score, "forward_return_pct": r.fwd_91d_price,
                     "factors": {f: getattr(r, f"f_{f}") if pd.notna(getattr(r, f"f_{f}")) else None
                                 for f in FACTORS[1:]}}
                    for r in sub.itertuples()]

        A, B = points(lambda f: f["in_A"]), points(lambda f: f["in_B"])
        out = {"window": [start.isoformat(), end.isoformat()], "n_dates": len(dates), "factors": {}}
        for factor in FACTORS:
            ic_a, ic_b = stats.ic_by_date(A, factor=factor), stats.ic_by_date(B, factor=factor)
            out["factors"][label(factor)] = {
                "A": stats.summarise(ic_a, step_days=STEP, horizon_days=HORIZON),
                "B": stats.summarise(ic_b, step_days=STEP, horizon_days=HORIZON),
                "A_minus_B": stats.paired(ic_a, ic_b, step_days=STEP, horizon_days=HORIZON),
            }
        out["returns"] = {"A": stats.group_returns(A), "B": stats.group_returns(B)}

        # who moves between the sets, and how they did
        per_date = []
        for d, g in usable.groupby("date"):
            a, b = g[g["in_A"]], g[g["in_B"]]
            early, joined = g[g["in_A"] & ~g["in_B"]], g[g["in_B"] & ~g["in_A"]]
            per_date.append({
                "date": d, "n_A": len(a), "n_B": len(b), "true_members": len(member_keys[d]),
                "n_A_not_yet_members": len(early), "n_B_from_the_other_list": len(joined),
                "ret_A": a["fwd_91d_price"].mean(), "ret_B": b["fwd_91d_price"].mean(),
                "ret_not_yet_members": early["fwd_91d_price"].mean() if len(early) else None,
                "ret_from_the_other_list": joined["fwd_91d_price"].mean() if len(joined) else None,
                "score_not_yet_members": early["score"].mean() if len(early) else None,
                "score_A": a["score"].mean(),
            })
        pdf = pd.DataFrame(per_date)
        out["sets"] = {
            "mean_names_in_A": float(pdf["n_A"].mean()), "mean_names_in_B": float(pdf["n_B"].mean()),
            "B_share_of_true_members_first_date": float(pdf["n_B"].iloc[0] / pdf["true_members"].iloc[0]),
            "B_share_of_true_members_last_date": float(pdf["n_B"].iloc[-1] / pdf["true_members"].iloc[-1]),
            "B_share_of_true_members_mean": float((pdf["n_B"] / pdf["true_members"]).mean()),
            "mean_A_names_not_yet_members": float(pdf["n_A_not_yet_members"].mean()),
            "mean_B_names_from_the_other_list": float(pdf["n_B_from_the_other_list"].mean()),
            "mean_91d_return_A": float(pdf["ret_A"].mean()), "mean_91d_return_B": float(pdf["ret_B"].mean()),
            "mean_91d_return_of_A_names_not_yet_members": float(pdf["ret_not_yet_members"].mean()),
            "mean_91d_return_of_B_names_from_the_other_list": float(pdf["ret_from_the_other_list"].mean()),
            "mean_score_A": float(pdf["score_A"].mean()),
            "mean_score_of_A_names_not_yet_members": float(pdf["score_not_yet_members"].mean()),
        }
        out["per_date"] = [{**r, "date": r["date"].isoformat()} for r in per_date]
        results[index] = out

        s = out["sets"]
        print(f"names per date: A {s['mean_names_in_A']:.0f}, B {s['mean_names_in_B']:.0f} "
              f"(B holds {s['B_share_of_true_members_first_date']:.0%} of true members on the first date, "
              f"{s['B_share_of_true_members_last_date']:.0%} on the last, {s['B_share_of_true_members_mean']:.0%} on average)")
        print(f"in A but not yet members: {s['mean_A_names_not_yet_members']:.0f} a date on average; "
              f"their mean 91-day return {s['mean_91d_return_of_A_names_not_yet_members']:+.2f}% "
              f"against {s['mean_91d_return_A']:+.2f}% for all of A; mean score "
              f"{s['mean_score_of_A_names_not_yet_members']:.1f} against {s['mean_score_A']:.1f}")
        print(f"in B from today's other list: {s['mean_B_names_from_the_other_list']:.0f} a date; "
              f"their mean 91-day return {s['mean_91d_return_of_B_names_from_the_other_list']:+.2f}%")
        print(f"{'':14}{'A: IC':>9}{'t':>7}{'B: IC':>10}{'t':>7}{'A-B':>10}{'t':>7}{'bar':>6}")
        for factor in FACTORS:
            f = out["factors"][label(factor)]
            print(f"{label(factor):14}{f['A']['mean']:>+9.4f}{f['A']['t_stat']:>+7.2f}{f['B']['mean']:>+10.4f}"
                  f"{f['B']['t_stat']:>+7.2f}{f['A_minus_B']['mean']:>+10.4f}{f['A_minus_B']['t_stat']:>+7.2f}"
                  f"{f['A_minus_B']['t_bar']:>6.2f}")
        ra, rb = out["returns"]["A"], out["returns"]["B"]
        print(f"91-day return: universe A {ra['universe_mean_return']:+.2f}% B {rb['universe_mean_return']:+.2f}% | "
              f"top fifth minus universe A {ra['top_minus_universe']:+.2f} B {rb['top_minus_universe']:+.2f} | "
              f"top minus bottom A {ra['top_minus_bottom']:+.2f} B {rb['top_minus_bottom']:+.2f}", flush=True)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "survivorship_stage2.json").write_text(
        json.dumps({"snapshot": snapshot_date, "load_report": report, **results}, indent=2, default=str),
        encoding="utf-8")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
