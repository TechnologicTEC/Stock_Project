"""
The Step 4 checks that need no new scoring (registry WS00-M1, C1, B1 a and b,
L1, H1, X1, P1). Everything is read from the saved panels, the saved filings and
the copied production blobs.

  M1  mid caps beside large caps on the same months; coverage; the restricted set
  C1  forward return by label and by score decile
  B1  how many names sit on the default sector, and stored against fresh scores
  L1  filings accepted after the close, and filings dated on the as-of day
  H1  how often ten random names flip a factor's sign
  X1  how far back the filings make each factor computable
  P1  how close the four-factor score is to the live six-factor one

Run from the repo root, after build_return_panel.py:
    python research/workstreams/ws-00/step4_panel_tests.py 2026-12-02
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from engine import config  # noqa: F401,E402
from engine import screener, screener_history, universe  # noqa: E402
from research.lab0 import edgar_raw, manifest, rebuild, sectors, stats  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from factor_tables import FACTORS, VERSIONS, points  # noqa: E402
from gate1_loop_equality import RAW, sec_ticker_listing  # noqa: E402

HERE = Path(__file__).resolve().parent
PANELS = HERE.parents[1] / "data" / "panels" / "phase0"
LABELS = [("Strong Buy", 75, 101), ("Buy", 60, 75), ("Hold", 40, 60), ("Sell", 25, 40), ("Strong Sell", -1, 25)]
SEED = 20261202


def summary(series, step, horizon):
    return stats.summarise(series, step_days=step, horizon_days=horizon)


# ---------------------------------------------------------------- M1 ----------
def m1(panels: dict) -> dict:
    """Both universes on the months they share (monthly grid, 21 trading days)."""
    common = sorted(set(panels["sp500"]["date"]) & set(panels["sp400"]["date"]))
    out = {"common_months": len(common), "first": common[0].isoformat(), "last": common[-1].isoformat()}
    for version, ret in (("platform", "fwd_21d_price"), ("baseline", "fwd_21d_total")):
        member, composite, valuation = VERSIONS[version]
        entry, series = {}, {}
        for u, panel in panels.items():
            frame = panel[panel["date"].isin(common)]
            scored = frame[frame[member] & (frame["status"] == rebuild.SCORED)]
            factor_columns = {"valuation": valuation, **{f: f"f_{f}" for f in FACTORS[1:]}}
            has_all = scored[list(factor_columns.values())].notna().all(axis=1)
            real_sector = scored["sector_bucket"] != screener.DEFAULT_SECTOR_BUCKET
            restricted = frame[frame.index.isin(scored[has_all & real_sector].index)]
            by_sector = scored.assign(all_four=has_all).groupby("sector_bucket").agg(
                name_dates=("key", "size"), all_four=("all_four", "mean"))
            entry[u] = {
                "scored_name_dates": len(scored),
                "coverage": {f: float(scored[c].notna().mean()) for f, c in factor_columns.items()},
                "all_four_factors": float(has_all.mean()),
                "on_default_sector": float((~real_sector).mean()),
                "in_restricted_set": float((has_all & real_sector).mean()),
                "by_sector": {s: {"name_dates": int(r.name_dates), "all_four_factors": float(r.all_four)}
                              for s, r in by_sector.iterrows()},
            }
            for label, sub in (("all", frame), ("restricted", restricted)):
                ic = stats.ic_by_date(points(sub, version, ret))
                series[(u, label)] = ic
                entry[u][f"composite_{label}"] = summary(ic, 21, 21)
        for label in ("all", "restricted"):
            entry[f"sp500_minus_sp400_{label}"] = stats.paired(series[("sp500", label)], series[("sp400", label)],
                                                               step_days=21, horizon_days=21)
        gap = entry["sp500_minus_sp400_restricted"]
        u1, u2 = entry["sp500"]["composite_restricted"], entry["sp400"]["composite_restricted"]
        se1 = u1["sd"] / np.sqrt(u1["n_dates_eff"])
        entry["reading"] = {"sp500_standard_error": float(se1), "gap_restricted": gap["mean"],
                            "within_one_standard_error": bool(abs(u1["mean"] - u2["mean"]) <= se1)}
        out[version] = entry
    return out


# ---------------------------------------------------------------- C1 ----------
def c1(frames: dict) -> dict:
    """Mean return over the equal-weight universe, by label and by decile."""
    out = {}
    for grid, (frame, stem, step, horizon) in frames.items():
        for version, ret in (("platform", f"{stem}_price"), ("baseline", f"{stem}_total")):
            member, composite, _ = VERSIONS[version]
            sub = frame[frame[member] & (frame["status"] == rebuild.SCORED) & frame[ret].notna()].copy()
            sub["score_used"] = sub[composite]
            sub["excess"] = sub[ret] - sub.groupby("date")[ret].transform("mean")
            sub["decile"] = sub.groupby("date")["score_used"].transform(
                lambda s: np.ceil(s.rank(method="first") * 10 / len(s)).astype(int))
            entry = {"labels": {}, "deciles": {}}
            for name, lo, hi in LABELS:
                rows = sub[(sub["score_used"] >= lo) & (sub["score_used"] < hi)]
                per_date = rows.groupby("date")["excess"].mean()
                per_date = per_date[rows.groupby("date").size() >= 5]
                s = summary(per_date.to_dict(), step, horizon)
                entry["labels"][name] = {"name_dates": len(rows), "share": len(rows) / max(len(sub), 1),
                                         "dates_with_5_or_more": int(len(per_date)),
                                         "mean_excess": s["mean"], "t_stat": s["t_stat"], "t_bar": s["t_bar"]}
            for d in range(1, 11):
                per_date = sub[sub["decile"] == d].groupby("date")["excess"].mean()
                s = summary(per_date.to_dict(), step, horizon)
                entry["deciles"][d] = {"mean_excess": s["mean"], "t_stat": s["t_stat"]}
            means = [entry["labels"][n]["mean_excess"] for n, _, _ in LABELS]
            ordered = [m for m in means if m is not None]
            entry["label_pairs_in_wrong_order"] = sum(a < b for a, b in zip(ordered, ordered[1:]))
            entry["label_order_rank_correlation"] = float(pd.Series(ordered).corr(
                pd.Series(range(len(ordered), 0, -1)), method="spearman")) if len(ordered) > 2 else None
            decile_means = [entry["deciles"][d]["mean_excess"] for d in range(1, 11)]
            entry["decile_rank_correlation"] = float(pd.Series(decile_means).corr(
                pd.Series(range(1, 11)), method="spearman"))
            entry["top_minus_bottom_decile"] = decile_means[9] - decile_means[0]
            out[f"{grid}_{version}"] = entry
    return out


# ---------------------------------------------------------------- B1 ----------
def b1(snapshot: Path, panel_r: pd.DataFrame, names_by_universe: dict, profile_rows) -> dict:
    out = {"default_sector": {}}
    for u, tickers in names_by_universe.items():
        cover = sectors.sector_coverage(tickers, profile_rows)
        out["default_sector"][u] = {
            "names": cover["n_tickers"], "no_profile": len(cover["no_profile"]),
            "no_industry": len(cover["no_industry"]), "industry_no_keyword_matches": len(cover["unmatched_industry"]),
            "unmatched_industries": dict(Counter(cover["unmatched_industry"].values()).most_common(12))}
    # stored points against the fresh rebuild (S&P 500; the only universe whose points are stored)
    stored = []
    for row in manifest.read_rows(snapshot, "api_cache.wf_points"):
        ticker = row["cache_key"].split(":")[1]
        for p in json.loads(row["value_json"]):
            stored.append({"key": ticker, "date": date.fromisoformat(p["date"]), "stored_score": p["score"],
                           **{f"stored_{f}": p["factors"].get(f) for f in FACTORS}})
    stored = pd.DataFrame(stored)
    fresh = panel_r[panel_r["in_A"] & (panel_r["status"] == rebuild.SCORED)]
    both = stored.merge(fresh, on=["key", "date"], how="outer", indicator=True)
    matched = both[both["_merge"] == "both"]
    differs = {f: int(((matched[f"stored_{f}"] - matched[f"f_{f}"]).abs() > 0.05).sum()) for f in FACTORS}
    differs["score"] = int(((matched["stored_score"] - matched["score"]).abs() > 0.05).sum())
    out["stored_against_fresh_sp500"] = {
        "stored_points": len(stored), "fresh_points": len(fresh), "in_both": len(matched),
        "stored_only": int((both["_merge"] == "left_only").sum()), "fresh_only": int((both["_merge"] == "right_only").sum()),
        "differing": differs,
        "names_with_a_differing_valuation": dict(Counter(
            matched[(matched["stored_valuation"] - matched["f_valuation"]).abs() > 0.05]["key"]).most_common(10))}
    return out


# ---------------------------------------------------------------- L1 ----------
def l1(ciks: dict, panels: dict, pit_of) -> dict:
    """SEC stamps each filing with the time it was accepted (UTC). The filing date
    is that day if accepted by 17:30 New York time, otherwise the next business day."""
    counts, names_seen = Counter(), 0
    for key, cik in ciks.items():
        path = RAW / "edgar" / "submissions" / f"CIK{cik}.submissions.json.gz"
        if not path.is_file():
            continue
        recent = edgar_raw.read_json(path).get("filings", {}).get("recent", {})
        found = False
        for form, filed, accepted in zip(recent.get("form", []), recent.get("filingDate", []),
                                         recent.get("acceptanceDateTime", [])):
            if form not in ("10-K", "10-Q") or not ("2021-07-01" <= filed <= "2026-11-30") or not accepted:
                continue
            local = pd.Timestamp(accepted).tz_convert("America/New_York")
            found = True
            counts["filings"] += 1
            same_day = local.date().isoformat() == filed
            counts["accepted_on_the_filing_date"] += same_day
            counts["after_16_00_on_the_filing_date"] += same_day and (local.hour, local.minute) >= (16, 0)
            counts["before_09_30_on_the_filing_date"] += same_day and (local.hour, local.minute) < (9, 30)
            counts["accepted_the_evening_before"] += local.date().isoformat() < filed
        names_seen += found
    out = {"names_with_filings_in_the_window": names_seen, **dict(counts),
           "share_after_the_close": (counts["after_16_00_on_the_filing_date"] + counts["accepted_the_evening_before"])
           / max(counts["filings"], 1),
           "share_after_16_00_on_the_filing_date": counts["after_16_00_on_the_filing_date"] / max(counts["filings"], 1)}
    # name-dates whose newest visible fundamentals were filed on the as-of date itself
    for grid, frames in panels.items():
        n = hit = 0
        for frame in frames.values():
            scored = frame[(frame["status"] == rebuild.SCORED) & (frame["in_A"] | frame["in_D"])]
            for key, as_of in zip(scored["key"], scored["date"]):
                pit = pit_of(key)
                newest = max((f["filed"] for series in pit.values() for f in series
                              if f["filed"] <= as_of.isoformat()), default=None)
                n += 1
                hit += newest == as_of.isoformat()
        out[f"name_dates_{grid}"] = n
        out[f"newest_filing_dated_the_as_of_day_{grid}"] = hit
    return out


# ---------------------------------------------------------------- H1 ----------
def h1(panel_r: pd.DataFrame, n_names: int = 10, draws: int = 2000) -> dict:
    """Ten random names, the dates of the stored holdings run, the pooled rank
    correlation that run used: how often does a factor's sign differ from the
    whole universe's?"""
    lo, hi = date(2024, 7, 16), date(2026, 4, 16)
    frame = panel_r[panel_r["in_A"] & (panel_r["status"] == rebuild.SCORED) & panel_r["fwd_91d_price"].notna()
                    & (panel_r["date"] >= lo) & (panel_r["date"] <= hi)]
    columns = {"composite": "score", **{f: f"f_{f}" for f in FACTORS}}

    def pooled(sub) -> dict:
        out = {}
        for name, column in columns.items():
            ok = sub[column].notna()
            out[name] = (sub.loc[ok, column].rank().corr(sub.loc[ok, "fwd_91d_price"].rank())
                         if ok.sum() >= 10 else np.nan)
        return out

    universe_ic = pooled(frame)
    by_key = {k: g for k, g in frame.groupby("key")}
    keys = sorted(by_key)
    rng = np.random.default_rng(SEED)
    flips = Counter()
    n_flipped = Counter()
    for _ in range(draws):
        chosen = rng.choice(len(keys), size=n_names, replace=False)
        ic = pooled(pd.concat([by_key[keys[i]] for i in chosen]))
        flipped = [f for f in FACTORS if not np.isnan(ic[f]) and np.sign(ic[f]) != np.sign(universe_ic[f])]
        for f in flipped:
            flips[f] += 1
        flips["composite"] += (not np.isnan(ic["composite"])
                               and np.sign(ic["composite"]) != np.sign(universe_ic["composite"]))
        n_flipped[len(flipped)] += 1
    return {"names_per_draw": n_names, "draws": draws, "seed": SEED, "dates": int(frame["date"].nunique()),
            "window": [lo.isoformat(), hi.isoformat()], "universe_names": len(keys),
            "universe_pooled_ic": {k: float(v) for k, v in universe_ic.items()},
            "share_of_draws_with_the_sign_flipped": {k: flips[k] / draws for k in columns},
            "share_with_at_least_one_of_four_flipped": 1 - n_flipped[0] / draws,
            "share_with_at_least_three_of_four_flipped": (n_flipped[3] + n_flipped[4]) / draws,
            "distribution_of_factors_flipped": {str(k): n_flipped[k] / draws for k in range(5)}}


# ---------------------------------------------------------------- X1 ----------
def x1(keys: list[str], pit_of) -> dict:
    groups = {"valuation": ("peTTM", "pbAnnual", "psTTM"), "growth": ("revenueGrowthTTMYoy", "epsGrowthTTMYoy"),
              "profitability": ("grossMarginTTM", "netProfitMarginTTM", "roeTTM", "totalDebt/totalEquityAnnual")}
    years = list(range(2010, 2027))
    counts = {y: Counter() for y in years}
    first_end = {m: [] for m in ("revenue", "net_income", "eps_diluted", "equity", "shares")}
    for key in keys:
        pit = pit_of(key)
        for metric in first_end:
            if pit.get(metric):
                first_end[metric].append(min(f["end"] for f in pit[metric])[:4])
        for y in years:
            as_of = date(y, 1, 1)
            price = pd.DataFrame({"close": [100.0]}, index=[as_of - timedelta(days=1)])
            metrics = screener_history.pit_fundamentals_metrics(key, as_of, price_df=price, series=pit) if pit else None
            have = {g: bool(metrics) and any(m in metrics for m in fields) for g, fields in groups.items()}
            for g, ok in have.items():
                counts[y][g] += ok
            counts[y]["all_three"] += all(have.values())
    n = len(keys)
    return {"names": n,
            "note": "names that were in an index in 2021-26, not the index members of each earlier year",
            "share_computable_on_1_january": {str(y): {g: counts[y][g] / n for g in (*groups, "all_three")} for y in years},
            "first_period_end_year": {m: {"names_with_any": len(v),
                                          "median": sorted(v)[len(v) // 2] if v else None,
                                          "by_2012": sum(x <= "2012" for x in v) / n,
                                          "by_2016": sum(x <= "2016" for x in v) / n}
                                      for m, v in first_end.items()}}


# ---------------------------------------------------------------- P1 ----------
def p1(snapshot: Path) -> dict:
    out = {}
    four = [f for f in screener.FACTOR_WEIGHTS if f in FACTORS]
    for row in manifest.read_rows(snapshot, "api_cache.leaderboard"):
        blob = json.loads(row["value_json"])
        rows = []
        for r in blob["rows"]:
            factors = {f: screener.FactorResult(score=r["factor_scores"].get(f), reasons=[]) for f in four}
            rows.append({"ticker": r["ticker"], "six": r["score"], "four": screener.combine_factor_scores(factors),
                         "has_sentiment": r["factor_scores"].get("sentiment") is not None,
                         "has_analyst": r["factor_scores"].get("analyst_confidence") is not None})
        frame = pd.DataFrame(rows).dropna(subset=["six", "four"])
        top = lambda col, n: set(frame.nlargest(n, col)["ticker"])  # noqa: E731
        strong_six, strong_four = set(frame[frame["six"] >= 75]["ticker"]), set(frame[frame["four"] >= 75]["ticker"])
        out[blob["universe"]] = {
            "generated_at": blob.get("generated_at"), "rows": len(frame),
            "rank_correlation": float(frame["six"].rank().corr(frame["four"].rank())),
            "top_15_overlap": len(top("six", 15) & top("four", 15)), "top_50_overlap": len(top("six", 50) & top("four", 50)),
            "top_decile_overlap": len(top("six", len(frame) // 10) & top("four", len(frame) // 10)),
            "top_decile_size": len(frame) // 10,
            "at_75_or_more_six_factor": len(strong_six), "at_75_or_more_four_factor": len(strong_four),
            "at_75_or_more_both": len(strong_six & strong_four),
            "mean_absolute_score_gap": float((frame["six"] - frame["four"]).abs().mean()),
            "rows_with_sentiment": int(frame["has_sentiment"].sum()), "rows_with_analyst": int(frame["has_analyst"].sum())}
    return out


def main(snapshot_date: str) -> int:
    snapshot = RAW / "prod_snapshot" / snapshot_date
    panels_m = {u: pd.read_parquet(PANELS / f"panel_M_{u}.parquet") for u in ("sp500", "sp400")}
    panels_r = {u: pd.read_parquet(PANELS / f"panel_R_{u}.parquet") for u in ("sp500", "sp400")}
    profile_rows = manifest.read_rows(snapshot, "api_cache.profile")
    live = edgar_raw.ticker_map(sec_ticker_listing())
    with open(HERE / "past_members.csv", encoding="utf-8", newline="") as handle:
        past_cik = {r["key"]: r["cik"] for r in csv.DictReader(handle) if r["status"] == "ok"}
    keys = sorted(set().union(*(set(p["key"]) for p in (*panels_m.values(), *panels_r.values()))))
    ciks = {k: (past_cik.get(k) or live.get(k)) for k in keys}
    ciks = {k: c for k, c in ciks.items() if c}
    cache: dict[str, dict] = {}

    def pit_of(key: str) -> dict:
        if key not in cache:
            path = RAW / "edgar" / "companyfacts" / f"CIK{ciks.get(key)}.json.gz"
            cache[key] = edgar_raw.pit_from_file(path) if path.is_file() else {}
        return cache[key]

    results = {}
    print("M1 ...", flush=True)
    results["M1"] = m1(panels_m)
    print("C1 ...", flush=True)
    results["C1"] = {u: c1({"R_91d": (panels_r[u], "fwd_91d", 30, 91), "M_21d": (panels_m[u], "fwd_21d", 21, 21)})
                     for u in ("sp500", "sp400")}
    print("B1 ...", flush=True)
    results["B1"] = b1(snapshot, panels_r["sp500"], {u: sorted(universe.tickers(u)) for u in ("sp500", "sp400")},
                       profile_rows)
    print("P1 ...", flush=True)
    results["P1"] = p1(snapshot)
    print("H1 ...", flush=True)
    results["H1"] = {"n_10": h1(panels_r["sp500"], 10), "n_12": h1(panels_r["sp500"], 12)}
    print(f"X1 ({len(keys)} names) ...", flush=True)
    results["X1"] = x1(keys, pit_of)
    print("L1 ...", flush=True)
    results["L1"] = l1(ciks, {"R": panels_r, "M": panels_m}, pit_of)

    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "step4_panel_tests.json").write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")

    # ---- printed summary ---------------------------------------------------------
    for version in ("platform", "baseline"):
        e = results["M1"][version]
        print(f"\nM1 {version}, {results['M1']['common_months']} shared months:")
        for u in ("sp500", "sp400"):
            x = e[u]
            print(f"  {u}: all {x['composite_all']['mean']:+.4f} (t {x['composite_all']['t_stat']:+.2f}) | restricted "
                  f"{x['composite_restricted']['mean']:+.4f} (t {x['composite_restricted']['t_stat']:+.2f}) | coverage "
                  + ", ".join(f"{f} {c:.0%}" for f, c in x["coverage"].items())
                  + f" | all four {x['all_four_factors']:.0%} | default sector {x['on_default_sector']:.0%} "
                  f"| in restricted set {x['in_restricted_set']:.0%}")
        for label in ("all", "restricted"):
            g = e[f"sp500_minus_sp400_{label}"]
            print(f"  S&P 500 minus S&P 400, {label}: {g['mean']:+.4f} (t {g['t_stat']:+.2f})")
        print(f"  reading: {e['reading']}")
    for u in ("sp500", "sp400"):
        for cell_name, entry in results["C1"][u].items():
            print(f"\nC1 {u} {cell_name}: wrong-order label pairs {entry['label_pairs_in_wrong_order']}, label rank "
                  f"correlation {entry['label_order_rank_correlation']}, decile rank correlation "
                  f"{entry['decile_rank_correlation']:+.2f}, top minus bottom decile {entry['top_minus_bottom_decile']:+.2f}")
            print("   " + " | ".join(
                f"{n} {v['share']:.1%}: " + (f"{v['mean_excess']:+.2f} (t {v['t_stat']:+.2f})"
                                             if v["mean_excess"] is not None and v["t_stat"] is not None else "too few")
                for n, v in entry["labels"].items()))
            print("   deciles 1..10: " + " ".join(f"{entry['deciles'][d]['mean_excess']:+.2f}" for d in range(1, 11)))
    print("\nB1:", json.dumps(results["B1"], default=str)[:1500])
    print("\nP1:", json.dumps(results["P1"], default=str))
    for k, v in results["H1"].items():
        print(f"\nH1 {k}: universe pooled IC {({a: round(b, 3) for a, b in v['universe_pooled_ic'].items()})} | flipped "
              f"{v['share_of_draws_with_the_sign_flipped']} | at least one of four {v['share_with_at_least_one_of_four_flipped']:.1%}"
              f" | at least three {v['share_with_at_least_three_of_four_flipped']:.1%} | {v['dates']} dates")
    x = results["X1"]
    print("\nX1 share computable on 1 Jan: " + " | ".join(
        f"{y}: val {v['valuation']:.0%} gro {v['growth']:.0%} pro {v['profitability']:.0%} all {v['all_three']:.0%}"
        for y, v in x["share_computable_on_1_january"].items()))
    print("X1 first period end:", x["first_period_end_year"])
    print("\nL1:", results["L1"])
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
