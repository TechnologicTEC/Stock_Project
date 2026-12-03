"""
Four tests that each need the universe scored again (registry WS00-S2, S3, T1
and the "every sector filled" half of B1).

All four are measured the same way: monthly grid, 21 trading days, total
return, 60 non-overlapping months, on the baseline (every member on the date,
corrected market cap), paired per date against the baseline itself.

  T1  every name scored on the generic curves (handed the default sector)
  S3  filing histories with the missing fourth quarters derived and put in
  S2  EPS growth with every EPS fact on the as-of date's share basis
  B1  names on the default sector given one from their SEC industry code

Each variant is scored by the unmodified engine (rebuild.score_dates). Built-in
checks: a name a variant does not touch must score exactly as in the baseline.

Run from the repo root, after build_return_panel.py:
    python research/workstreams/ws-00/step4_rescored_tests.py 2026-12-02
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter
from datetime import date
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"

import pandas as pd  # noqa: E402

from engine import config  # noqa: F401,E402
from engine import screener, screener_history, universe  # noqa: E402
from engine.data_sources import edgar_fundamentals  # noqa: E402
from research.lab0 import (edgar_raw, fundamentals_fix as fix, load, manifest, market_cap, past_prices, rebuild,  # noqa: E402
                           sectors, splits, stats)
from research.lab0.rebuild import NameData  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate1_loop_equality import RAW, sec_ticker_listing  # noqa: E402
from pull_past_members import wide_span  # noqa: E402
from s1_split_test import MAX_TTM_SPAN_DAYS, TTM_METRICS, load_closes  # noqa: E402
from survivorship_stage34 import _not_pulled, past_specs  # noqa: E402

HERE = Path(__file__).resolve().parent
PANELS = HERE.parents[1] / "data" / "panels" / "phase0"
FACTORS = ("valuation", "growth", "profitability", "momentum")
STEP = HORIZON = 21
RETURN = "fwd_21d_total"
FLOWS = ("revenue", "gross_profit", "net_income", "eps_diluted")


def frame_of(rows) -> pd.DataFrame:
    return rebuild.to_frame(rows)[["key", "date", "status", "score", *[f"f_{f}" for f in FACTORS]]]


def points(frame: pd.DataFrame) -> list[dict]:
    return [{"date": r.date, "ticker": r.key, "score": r.score, "forward_return_pct": getattr(r, RETURN),
             "factors": {f: (getattr(r, f"f_{f}") if pd.notna(getattr(r, f"f_{f}")) else None) for f in FACTORS}}
            for r in frame.itertuples()]


def compare(base: pd.DataFrame, variant: pd.DataFrame) -> dict:
    """IC of the baseline, of the variant, and variant minus baseline, on the
    rows both score."""
    usable = lambda f: f[(f["status"] == rebuild.SCORED) & f[RETURN].notna()]  # noqa: E731
    b, v = points(usable(base)), points(usable(variant))
    out = {"rows_baseline": len(b), "rows_variant": len(v)}
    for factor in (None, *FACTORS):
        ic_b, ic_v = stats.ic_by_date(b, factor=factor), stats.ic_by_date(v, factor=factor)
        out[factor or "composite"] = {
            "baseline": stats.summarise(ic_b, step_days=STEP, horizon_days=HORIZON),
            "variant": stats.summarise(ic_v, step_days=STEP, horizon_days=HORIZON),
            "variant_minus_baseline": stats.paired(ic_v, ic_b, step_days=STEP, horizon_days=HORIZON)}
    return out


def main(snapshot_date: str) -> int:
    snapshot = RAW / "prod_snapshot" / snapshot_date
    lo, hi = wide_span(snapshot)
    panels = {n: pd.read_parquet(PANELS / f"panel_M_{n}.parquet") for n in ("sp500", "sp400")}
    for n in panels:
        panels[n] = panels[n][panels[n]["in_D"]].copy()
    wanted_keys = sorted(set(panels["sp500"]["key"]) | set(panels["sp400"]["key"]))
    dates = sorted(set(panels["sp500"]["date"]) | set(panels["sp400"]["date"]))
    k_of = {(r.key, r.date): r.k for p in panels.values() for r in p.itertuples() if r.k != 1.0}

    # --- names, with what each variant needs -----------------------------------
    todays = sorted(set(universe.tickers("sp500")) | set(universe.tickers("sp400")))
    live = edgar_raw.ticker_map(sec_ticker_listing())
    names, _ = load.current_names(
        [t for t in todays if t in wanted_keys], lo, hi, cik_by_ticker=live,
        profile_rows=manifest.read_rows(snapshot, "api_cache.profile"), edgar_folder=RAW / "edgar" / "companyfacts")
    specs, _ = past_specs(snapshot)
    bars = RAW / "alpaca" / "past_members"
    past, _ = load.past_names([s for s in specs if s["key"] in wanted_keys], edgar_folder=RAW / "edgar" / "companyfacts",
                              load_prices=lambda spec: past_prices.cached_bars(spec["key"], bars, _not_pulled)[0])
    names.update(past)
    cik_of = {**{t: live[t] for t in names if t in live}, **{s["key"]: s["cik"] for s in specs if s["key"] in names}}
    events = {}
    for key in names:
        loaded = load_closes(key)
        events[key] = splits.split_events(*loaded) if loaded is not None else []
    print(f"{len(names)} names x {len(dates)} month-ends | {len(k_of)} name-dates with a corrected market cap", flush=True)

    def with_k(key, as_of, metrics):
        return market_cap.scale(metrics, k_of.get((key, as_of), 1.0))

    variants: dict[str, pd.DataFrame] = {}
    notes: dict[str, dict] = {}

    # --- T1: every name on the generic curves ------------------------------------
    generic = {k: NameData(key=n.key, ticker=n.ticker, pit=n.pit, prices=n.prices,
                           profile=(screener.DEFAULT_SECTOR_BUCKET, None, n.profile[2])) for k, n in names.items()}
    already_generic = {k for k, n in names.items() if n.profile[0] == screener.DEFAULT_SECTOR_BUCKET}
    print(f"T1: scoring all names on the generic curves ({len(already_generic)} are on them already)", flush=True)
    variants["T1_generic_curves"] = frame_of(rebuild.score_dates(generic, dates, adjust=with_k)[0])
    notes["T1_generic_curves"] = {"names_already_on_generic_curves": len(already_generic),
                                  "untouched": sorted(already_generic)}

    # --- S3: fourth quarters derived ------------------------------------------------
    repaired, quarter_report, touched_s3 = {}, {m: Counter() for m in FLOWS}, set()
    for key, name in names.items():
        pit = dict(name.pit)
        path = RAW / "edgar" / "companyfacts" / f"CIK{cik_of.get(key)}.json.gz"
        if name.pit and path.is_file():
            annual = edgar_fundamentals._to_usd(fix.annual_flow_series(edgar_raw.read_json(path)))
            for metric in FLOWS:
                series, report = fix.add_fourth_quarters(pit.get(metric, []), annual.get(metric, []))
                quarter_report[metric].update(report)
                if report["added"]:
                    pit[metric] = series
                    touched_s3.add(key)
        repaired[key] = NameData(key=name.key, ticker=name.ticker, pit=pit, prices=name.prices, profile=name.profile)
    print(f"S3: fourth quarters added for {len(touched_s3)} of {len(names)} names: "
          + ", ".join(f"{m} {dict(quarter_report[m])}" for m in FLOWS), flush=True)
    variants["S3_fourth_quarters"] = frame_of(rebuild.score_dates(repaired, dates, adjust=with_k)[0])
    notes["S3_fourth_quarters"] = {"names_with_a_quarter_added": len(touched_s3),
                                   "by_metric": {m: dict(quarter_report[m]) for m in FLOWS},
                                   "untouched": sorted(set(names) - touched_s3)}

    # how many trailing sums are still not consecutive after the repair (no return read)
    gaps = {m: Counter() for m in TTM_METRICS}
    member_rows = {(r.key, r.date) for p in panels.values() for r in p.itertuples()}
    for key, as_of in member_rows:
        for label, source in (("before", names[key].pit), ("after", repaired[key].pit)):
            for metric in TTM_METRICS:
                visible = screener_history._visible_quarters(source.get(metric, []), as_of)
                if visible and not screener_history._is_annual_series(visible) and len(visible) >= 4:
                    span = (date.fromisoformat(visible[-1]["end"]) - date.fromisoformat(visible[-4]["end"])).days
                    gaps[metric][f"{label}_made"] += 1
                    gaps[metric][f"{label}_not_consecutive"] += span > MAX_TTM_SPAN_DAYS
    notes["S3_fourth_quarters"]["trailing_sums"] = {m: dict(c) for m, c in gaps.items()}
    print("S3: trailing sums not consecutive, before -> after: " + ", ".join(
        f"{m} {c['before_not_consecutive'] / max(c['before_made'], 1):.1%} -> "
        f"{c['after_not_consecutive'] / max(c['after_made'], 1):.1%}" for m, c in gaps.items()), flush=True)

    # --- S2: EPS growth on one share basis ------------------------------------------
    split_names = {k: names[k] for k in names if events[k]}

    def with_eps(key, as_of, metrics):
        out = with_k(key, as_of, metrics)
        growth = fix.eps_growth_on_one_basis(names[key].pit.get("eps_diluted", []), events[key], as_of)
        out = {m: v for m, v in out.items() if m != "epsGrowthTTMYoy"}
        if growth is not None:
            out["epsGrowthTTMYoy"] = growth
        return out
    print(f"S2: scoring the {len(split_names)} names that had a split", flush=True)
    variants["S2_eps_one_basis"] = frame_of(rebuild.score_dates(split_names, dates, adjust=with_eps)[0])
    notes["S2_eps_one_basis"] = {"names_rescored": len(split_names)}

    # --- B1(c): default-sector names given a sector from their SEC industry code -----
    def sic_of(key):
        path = RAW / "edgar" / "submissions" / f"CIK{cik_of.get(key)}.submissions.json.gz"
        return str(edgar_raw.read_json(path).get("sic") or "") if path.is_file() else ""
    sic = {k: sic_of(k) for k in names}
    known = [(sic[k], n.profile[0]) for k, n in names.items()
             if sic[k] and n.profile[0] != screener.DEFAULT_SECTOR_BUCKET]
    filled, placed = {}, Counter()
    for key in sorted(already_generic):
        bucket, digits = sectors.bucket_for_sic(sic[key], known)
        placed[f"{digits}_digits" if bucket else "not_placed"] += 1
        if bucket:
            n = names[key]
            filled[key] = NameData(key=n.key, ticker=n.ticker, pit=n.pit, prices=n.prices,
                                   profile=(bucket, n.profile[1], n.profile[2]))
    print(f"B1: {len(already_generic)} names on the default sector; given one from the SEC code: {dict(placed)}",
          flush=True)
    variants["B1_sectors_filled"] = frame_of(rebuild.score_dates(filled, dates, adjust=with_k)[0])
    notes["B1_sectors_filled"] = {"names_on_default_sector": len(already_generic), "placed": dict(placed),
                                  "new_buckets": dict(Counter(n.profile[0] for n in filled.values()))}

    # --- compare each with the baseline, per index -----------------------------------
    results = {"grid": "M, 21 trading days, total return", "notes": {k: {a: b for a, b in v.items() if a != "untouched"}
                                                                      for k, v in notes.items()}}
    for index, panel in panels.items():
        base = panel[["key", "date", "status", RETURN, "score_corrected", "f_valuation_corrected",
                      *[f"f_{f}" for f in FACTORS[1:]]]].rename(
            columns={"score_corrected": "score", "f_valuation_corrected": "f_valuation"})
        out = {}
        for name, scored in variants.items():
            merged = base[["key", "date", RETURN]].merge(scored, on=["key", "date"], how="left", indicator=True)
            variant = merged[merged["_merge"] == "both"].drop(columns="_merge")
            rest = base[~base.set_index(["key", "date"]).index.isin(variant.set_index(["key", "date"]).index)]
            variant = pd.concat([variant, rest[variant.columns]], ignore_index=True)   # untouched names: baseline
            # built-in check: names the variant does not touch score exactly as in the baseline
            untouched = notes[name].get("untouched")
            if untouched is not None:
                both = base.merge(scored, on=["key", "date"], suffixes=("", "_v"))
                both = both[both["key"].isin(untouched)]
                differing = int(((both["score"] != both["score_v"]) & ~(both["score"].isna() & both["score_v"].isna())).sum())
                if differing:
                    print(f"CHECK FAILED ({name}, {index}): {differing} untouched rows differ from the baseline")
                    return 1
                out.setdefault("checks", {})[name] = {"untouched_rows_compared": len(both), "differing": 0}
            out[name] = compare(base, variant)
            both = base.merge(variant, on=["key", "date"], suffixes=("", "_v"))
            out[name]["rows_where_the_score_changed"] = int(
                ((both["score"] - both["score_v"]).abs() > 1e-9).sum())
            out[name]["mean_abs_score_change_where_changed"] = float(
                (both["score"] - both["score_v"]).abs()[(both["score"] - both["score_v"]).abs() > 1e-9].mean())
            variant.assign(variant=name, universe=index).to_parquet(
                PANELS / f"panel_M_{index}_{name}.parquet", index=False)
        results[index] = out
        print(f"\n=== {index} (baseline composite {out['T1_generic_curves']['composite']['baseline']['mean']:+.4f}) ===")
        for name in variants:
            e = out[name]
            print(f"{name}: score changed on {e['rows_where_the_score_changed']} rows "
                  f"(mean change {e['mean_abs_score_change_where_changed']:.1f} points)"
                  + (f" | untouched check: {out['checks'][name]}" if name in out.get("checks", {}) else ""))
            for factor in ("composite", *FACTORS):
                f = e[factor]
                d = f["variant_minus_baseline"]
                if d["t_stat"] is None:
                    continue
                print(f"   {factor:14} baseline {f['baseline']['mean']:+.4f} ({f['baseline']['t_stat']:+.2f}) | variant "
                      f"{f['variant']['mean']:+.4f} ({f['variant']['t_stat']:+.2f}) | variant - baseline "
                      f"{d['mean']:+.4f} (t {d['t_stat']:+.2f})")
        sys.stdout.flush()

    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "step4_rescored.json").write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
