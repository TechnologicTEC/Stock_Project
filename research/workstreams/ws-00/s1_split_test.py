"""
The split test (registry WS00-S1), as a 2 x 2 with survivorship.

Market cap two ways:
  engine     split-adjusted close x shares as first reported (what the platform does)
  corrected  raw close on the as-of date x the same share count, the count scaled
             by any split after its own date and on or before the as-of date
Universe two ways:
  A  today's list on every date        D  every member on the date (stage 4)

P/E, P/B and P/S are each market cap over something, so the corrected ratios are
the engine's times k = corrected cap / engine cap, scored by the same engine
code (rebuild.score_dates with `adjust`). Nothing else changes: same dates, same
names, same forward returns as stages 2 to 4.

The share count's date is its period end (the registered rule); the same with
its filing date is the registered sensitivity. Both are reported.

Also counted here, with no return involved (WS00-S2, WS00-S3): name-dates whose
EPS growth compares two share bases, and name-dates whose "trailing twelve
months" is four quarters that are not consecutive.

Run from the repo root, after survivorship_stage34.py and pull_split_bars.py:
    python research/workstreams/ws-00/s1_split_test.py 2026-12-02
"""
from __future__ import annotations

import json
import os
import sys
from bisect import bisect_right
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"

import pandas as pd  # noqa: E402

from engine import config  # noqa: F401,E402
from engine import price_history, screener, screener_history, screener_validation as validation, universe  # noqa: E402
from research.lab0 import edgar_raw, load, manifest, market_cap, past_prices, rebuild, splits, stats  # noqa: E402
from research.lab0.rebuild import NameData  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate1_loop_equality import HORIZON, RAW, STEP, grid, sec_ticker_listing  # noqa: E402
from survivorship_stage34 import _not_pulled, past_specs  # noqa: E402

HERE = Path(__file__).resolve().parent
PANELS = HERE.parents[1] / "data" / "panels" / "phase0"
OUT = HERE / "results"
CLOSES = RAW / "alpaca" / "raw_and_split"
SAME = 0.002                 # |k - 1| under this is rounding in the adjusted price, not a difference
BASES = ("end", "filed")
TTM_METRICS = ("revenue", "net_income", "gross_profit", "eps_diluted")
AGE_METRICS = ("shares", "equity", "revenue", "net_income", "eps_diluted")
STALE_DAYS = (200, 400)      # a quarterly filer's newest fact is normally under about 140 days old
MAX_TTM_SPAN_DAYS = 290      # first to last period end of four consecutive quarters is about 273


def load_closes(key: str):
    path = CLOSES / f"{past_prices.file_stem(key)}.json"
    if not path.is_file():
        return None
    saved = json.loads(path.read_text(encoding="utf-8"))
    days = [date.fromisoformat(r[0]) for r in saved["rows"]]
    return (pd.Series([r[1] for r in saved["rows"]], index=days, dtype="float64"),
            pd.Series([r[2] for r in saved["rows"]], index=days, dtype="float64"))


def base_panel(index: str) -> pd.DataFrame:
    """Every scored (name, date) of stages 2 to 4 with its set flags, as saved."""
    union = pd.read_parquet(PANELS / f"union_on_{index}_grid_R.parquet")
    past = pd.read_parquet(PANELS / f"past_members_on_{index}_grid_R.parquet")
    union["in_D"], union["past"] = union["in_B"], False
    past["in_A"], past["in_B"], past["in_D"], past["past"] = False, False, True, True
    columns = ["date", "key", "status", "score", "fwd_91d_price", "past", "in_A", "in_B", "in_D",
               *[f"f_{f}" for f in screener.FACTOR_WEIGHTS]]
    return pd.concat([union[columns], past[columns]], ignore_index=True)


def points(frame: pd.DataFrame, score: str, valuation: str) -> list[dict]:
    return [{"date": r.date, "ticker": r.key, "score": getattr(r, score),
             "forward_return_pct": r.fwd_91d_price,
             "factors": {"valuation": getattr(r, valuation) if pd.notna(getattr(r, valuation)) else None}}
            for r in frame.itertuples()]


def ttm_checks(pit: dict, as_of: date, events) -> dict:
    """Without any return: is this name-date's EPS growth across a split, and is
    any of its trailing-twelve-month sums four quarters that are not consecutive?"""
    out = {"eps_growth_made": False, "eps_across_split": False}
    # How old is the newest fact the engine would use? (period end to as-of date)
    for metric in AGE_METRICS:
        visible = screener_history._visible_quarters(pit.get(metric, []), as_of)
        out[f"age_{metric}"] = (as_of - date.fromisoformat(visible[-1]["end"])).days if visible else None
    for metric in TTM_METRICS:
        visible = screener_history._visible_quarters(pit.get(metric, []), as_of)
        quarterly = bool(visible) and not screener_history._is_annual_series(visible)
        out[f"ttm_{metric}"] = quarterly and len(visible) >= 4
        out[f"gap_{metric}"] = False
        if out[f"ttm_{metric}"]:
            span = (date.fromisoformat(visible[-1]["end"]) - date.fromisoformat(visible[-4]["end"])).days
            out[f"gap_{metric}"] = span > MAX_TTM_SPAN_DAYS
        if metric == "eps_diluted" and quarterly and len(visible) >= 8:
            filed = [date.fromisoformat(f["filed"]) for f in visible[-8:]]
            out["eps_growth_made"] = True
            # A split after some of the eight quarters were filed and before the last was:
            # the earlier ones are on the old share basis, the later on the new.
            out["eps_across_split"] = any(min(filed) < day <= max(filed) for day, _ in events)
    return out


def main(snapshot_date: str) -> int:
    snapshot = RAW / "prod_snapshot" / snapshot_date
    if problems := manifest.verify(CLOSES):
        print("raw-and-split closes changed since they were recorded:", problems[:5])
        return 1
    stored = {r["cache_key"].split(":")[1]: json.loads(r["value_json"])
              for r in manifest.read_rows(snapshot, "api_cache.universe_validation")}
    windows = {n: (date.fromisoformat(stored[n]["window_start"]), date.fromisoformat(stored[n]["window_end"]))
               for n in ("sp500", "sp400")}
    spans = {n: (s - timedelta(days=validation._PRICE_WARMUP_DAYS), min(e + timedelta(days=HORIZON), date.today()))
             for n, (s, e) in windows.items()}
    wide = (min(lo for lo, _ in spans.values()), max(hi for _, hi in spans.values()))

    union = sorted(set(universe.tickers("sp500")) | set(universe.tickers("sp400")))
    print(f"loading {len(union)} current names and the past members", flush=True)
    names, _ = load.current_names(
        union, wide[0], wide[1], cik_by_ticker=edgar_raw.ticker_map(sec_ticker_listing()),
        profile_rows=manifest.read_rows(snapshot, "api_cache.profile"), edgar_folder=RAW / "edgar" / "companyfacts")
    specs, _ = past_specs(snapshot)
    bars = RAW / "alpaca" / "past_members"
    past_names, _ = load.past_names(specs, edgar_folder=RAW / "edgar" / "companyfacts",
                                    load_prices=lambda spec: past_prices.cached_bars(spec["key"], bars, _not_pulled)[0])
    clash = set(names) & set(past_names)
    assert not clash, f"a key is both a current and a past name: {sorted(clash)[:5]}"
    names.update(past_names)

    closes, events, no_closes = {}, {}, []
    for key in names:
        loaded = load_closes(key)
        if loaded is None or loaded[0].dropna().empty:
            no_closes.append(key)
            continue
        closes[key] = loaded
        events[key] = splits.split_events(*loaded)
    all_events = [(key, day, factor) for key, found in events.items() for day, factor in found]
    print(f"{len(names)} names | raw closes for {len(closes)} | none for {no_closes} | "
          f"{len(all_events)} splits in {sum(1 for e in events.values() if e)} names "
          f"({sum(1 for _, _, f in all_events if f > 1)} forward, {sum(1 for _, _, f in all_events if f < 1)} reverse)",
          flush=True)

    results = {"splits": {"n_names_with_closes": len(closes), "names_without_closes": no_closes,
                          "n_splits": len(all_events), "n_names_with_a_split": sum(1 for e in events.values() if e),
                          "events": [{"key": k, "date": d.isoformat(), "factor": round(f, 4)}
                                     for k, d, f in sorted(all_events, key=lambda e: (e[1], e[0]))]}}
    lookback = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)

    for index, (start, end) in windows.items():
        lo, hi = spans[index]
        dates = grid(start, end)
        panel = base_panel(index)
        keys = sorted(set(panel["key"]) & set(names))
        cut = {k: NameData(key=names[k].key, ticker=names[k].ticker, pit=names[k].pit, profile=names[k].profile,
                           prices=price_history.window(names[k].prices, lo, hi)) for k in keys}
        print(f"\n=== {index}: {len(keys)} names x {len(dates)} dates ===", flush=True)

        # --- k for every (name, date), and the S2 / S3 counts -------------------
        rows = []
        for key in keys:
            frame = cut[key].prices
            days = list(frame.index)
            raw = closes.get(key, (None, None))[0]
            found = events.get(key, [])
            for as_of in dates:
                i = bisect_right(days, as_of)
                price_day = days[i - 1] if i and days[i - 1] >= as_of - lookback else None
                engine_close = float(frame["close"].iloc[i - 1]) if price_day else None
                raw_close = (float(raw[price_day]) if price_day and raw is not None and price_day in raw.index
                             and raw[price_day] == raw[price_day] else None)
                row = {"key": key, "date": as_of, "engine_close": engine_close, "raw_close": raw_close}
                for basis in BASES:
                    got = market_cap.correction(cut[key].pit.get("shares", []), as_of, found, raw_close=raw_close,
                                                engine_close=engine_close, share_date=basis)
                    k = got["k"] if got else None
                    row[f"k_{basis}"] = 1.0 if k is not None and abs(k - 1.0) < SAME else k
                    row[f"since_{basis}"] = got["split_since_share_date"] if got else None
                    row["split_after"] = got["split_after_as_of"] if got else None
                row.update(ttm_checks(cut[key].pit, as_of, found))
                rows.append(row)
        ks = pd.DataFrame(rows)
        panel = panel.merge(ks, on=["key", "date"], how="left")

        # --- rescore the names the correction touches ---------------------------
        touched = sorted(set(ks[(ks["k_end"].notna() & (ks["k_end"] != 1.0))
                                | (ks["k_filed"].notna() & (ks["k_filed"] != 1.0))]["key"]))
        subset = {k: cut[k] for k in touched}
        lookup = {basis: {(r.key, r.date): getattr(r, f"k_{basis}") for r in ks.itertuples()
                          if getattr(r, f"k_{basis}") is not None and getattr(r, f"k_{basis}") != 1.0}
                  for basis in BASES}
        print(f"rescoring {len(touched)} names the correction touches", flush=True)
        plain = rebuild.to_frame(rebuild.score_dates(subset, dates)[0]) if subset else pd.DataFrame()
        variants = {}
        for basis in BASES:
            table = lookup[basis]
            rescored, _ = (rebuild.score_dates(
                subset, dates, adjust=lambda key, as_of, m, table=table: market_cap.scale(m, table.get((key, as_of), 1.0)))
                if subset else ([], None))
            variants[basis] = rebuild.to_frame(rescored) if subset else pd.DataFrame()

        # Gate: with no adjustment, the rescored names equal the saved panel exactly.
        if subset:
            check = panel.merge(plain[["key", "date", "score", "f_valuation"]], on=["key", "date"],
                                suffixes=("", "_again"))
            differing = int(((check["score"] != check["score_again"])
                             & ~(check["score"].isna() & check["score_again"].isna())).sum()
                            + ((check["f_valuation"] != check["f_valuation_again"])
                               & ~(check["f_valuation"].isna() & check["f_valuation_again"].isna())).sum())
            if differing:
                print(f"GATE FAILED: {differing} values differ between the saved panel and a plain rescore")
                return 1
            print(f"gate passed: plain rescore of the {len(touched)} names equals the saved panel "
                  f"({len(check)} rows, 0 differing)")

        for basis in BASES:
            panel[f"score_{basis}"], panel[f"val_{basis}"] = panel["score"], panel["f_valuation"]
            if subset:
                merged = panel[["key", "date"]].merge(
                    variants[basis][["key", "date", "score", "f_valuation"]], on=["key", "date"], how="left",
                    indicator=True)
                hit = (merged["_merge"] == "both").to_numpy()
                panel.loc[hit, f"score_{basis}"] = merged.loc[hit, "score"].to_numpy()
                panel.loc[hit, f"val_{basis}"] = merged.loc[hit, "f_valuation"].to_numpy()
        panel.assign(universe=index).to_parquet(PANELS / f"s1_corrected_on_{index}_grid_R.parquet", index=False)

        # --- how many name-dates, and of what kind ------------------------------
        scored = panel[(panel["status"] == rebuild.SCORED) & (panel["in_A"] | panel["in_D"])].copy()
        scored["year"] = [d.year for d in scored["date"]]
        has_cap = scored["k_end"].notna()
        look_ahead = has_cap & ((scored["split_after"] - 1.0).abs() > SAME)
        stale = has_cap & ((scored["since_end"] - 1.0).abs() > SAME)
        differs = has_cap & (scored["k_end"] != 1.0)
        no_split = differs & ~look_ahead & ~stale
        out = {"window": [start.isoformat(), end.isoformat()], "n_dates": len(dates),
               "names_rescored": len(touched), "counts": {}}
        for name, flag in (("A", scored["in_A"]), ("D", scored["in_D"])):
            sub, n = scored[flag], int((flag & has_cap).sum())
            out["counts"][name] = {
                "scored_name_dates": int(flag.sum()), "with_a_market_cap": n,
                "no_raw_close": int((flag & scored["raw_close"].isna() & scored["engine_close"].notna()).sum()),
                "cap_differs": int((flag & differs).sum()), "cap_differs_share": float((flag & differs).sum() / n),
                "split_after_as_of": int((flag & look_ahead).sum()),
                "split_between_share_date_and_as_of_flagged": int((flag & stale).sum()),
                "differs_without_a_split": int((flag & no_split).sum()),
                "differs_under_filed_basis": int((flag & has_cap & (scored["k_filed"] != 1.0)).sum()),
                "k_above_1": int((flag & has_cap & (scored["k_end"] > 1.0)).sum()),
                "k_below_1": int((flag & has_cap & (scored["k_end"] < 1.0)).sum()),
                "by_year_share": {int(y): float(((g["k_end"].notna()) & (g["k_end"] != 1.0)).sum()
                                                / max(int(g["k_end"].notna().sum()), 1))
                                  for y, g in sub.groupby("year")},
                "eps_growth_made": int(sub["eps_growth_made"].sum()),
                "eps_growth_across_a_split": int(sub["eps_across_split"].sum()),
                "ttm_gap": {m: {"made": int(sub[f"ttm_{m}"].sum()), "not_consecutive": int(sub[f"gap_{m}"].sum())}
                            for m in TTM_METRICS},
                "input_age": {m: {"with_a_fact": int(sub[f"age_{m}"].notna().sum()),
                                  "median_days": float(sub[f"age_{m}"].median()),
                                  **{f"older_than_{n}_days": int((sub[f"age_{m}"] > n).sum()) for n in STALE_DAYS},
                                  "names_older_than_400_days": int(sub[sub[f"age_{m}"] > 400]["key"].nunique())}
                              for m in AGE_METRICS},
            }
        out["names_differing_without_a_split"] = dict(Counter(scored[no_split]["key"]).most_common(15))

        # --- the 2 x 2 ----------------------------------------------------------
        usable = scored[scored["fwd_91d_price"].notna()]
        out["ic"] = {}
        for name in ("A", "D"):
            sub = usable[usable[f"in_{name}"]]
            ic = {"engine": {f: stats.ic_by_date(points(sub, "score", "f_valuation"), factor=f) for f in (None, "valuation")}}
            for basis in BASES:
                pts = points(sub, f"score_{basis}", f"val_{basis}")
                ic[basis] = {f: stats.ic_by_date(pts, factor=f) for f in (None, "valuation")}
            clean = sub[sub["k_end"].isna() | (sub["k_end"] == 1.0)]
            dirty = sub[sub["k_end"].notna() & (sub["k_end"] != 1.0)]
            ic_clean = stats.ic_by_date(points(clean, "score", "f_valuation"), factor="valuation")
            entry = {}
            for f, tag in ((None, "composite"), ("valuation", "valuation")):
                entry[tag] = {v: stats.summarise(ic[v][f], step_days=STEP, horizon_days=HORIZON)
                              for v in ("engine", *BASES)}
                for basis in BASES:
                    entry[tag][f"engine_minus_{basis}"] = stats.paired(ic["engine"][f], ic[basis][f],
                                                                       step_days=STEP, horizon_days=HORIZON)
            entry["valuation"]["engine_on_unaffected_name_dates_only"] = stats.summarise(
                ic_clean, step_days=STEP, horizon_days=HORIZON)
            entry["returns"] = {v: stats.group_returns(points(sub, s, val)) for v, s, val in
                                (("engine", "score", "f_valuation"), ("end", "score_end", "val_end"))}
            entry["affected_rows"] = {
                "n": len(dirty), "k_above_1": int((dirty["k_end"] > 1).sum()), "k_below_1": int((dirty["k_end"] < 1).sum()),
                "mean_91d_return_k_above_1": float(dirty[dirty["k_end"] > 1]["fwd_91d_price"].mean()),
                "mean_91d_return_k_below_1": float(dirty[dirty["k_end"] < 1]["fwd_91d_price"].mean()),
                "mean_91d_return_unaffected": float(clean["fwd_91d_price"].mean()),
                "mean_valuation_score_engine": float(dirty["f_valuation"].mean()),
                "mean_valuation_score_corrected": float(dirty["val_end"].mean()),
            }
            out["ic"][name] = entry
        results[index] = out

        for name in ("A", "D"):
            c, e = out["counts"][name], out["ic"][name]
            print(f"set {name}: {c['with_a_market_cap']} name-dates with a market cap; cap differs on "
                  f"{c['cap_differs']} ({c['cap_differs_share']:.2%}): split after the date {c['split_after_as_of']}, "
                  f"split between share count and date {c['split_between_share_date_and_as_of_flagged']}, "
                  f"no split {c['differs_without_a_split']} | k>1 {c['k_above_1']}, k<1 {c['k_below_1']} | "
                  f"no raw close {c['no_raw_close']} | differs on the filed basis {c['differs_under_filed_basis']}")
            print(f"   by year: " + ", ".join(f"{y} {s:.1%}" for y, s in c["by_year_share"].items()))
            for tag in ("composite", "valuation"):
                t = e[tag]
                print(f"   {tag:10} engine {t['engine']['mean']:+.4f} (t {t['engine']['t_stat']:+.2f}) | corrected "
                      f"{t['end']['mean']:+.4f} (t {t['end']['t_stat']:+.2f}) | engine - corrected "
                      f"{t['engine_minus_end']['mean']:+.4f} (t {t['engine_minus_end']['t_stat']:+.2f}) | filed basis "
                      f"{t['filed']['mean']:+.4f} (t {t['filed']['t_stat']:+.2f}), engine - filed "
                      f"{t['engine_minus_filed']['mean']:+.4f} (t {t['engine_minus_filed']['t_stat']:+.2f})")
            u = e["valuation"]["engine_on_unaffected_name_dates_only"]
            a = e["affected_rows"]
            print(f"   valuation on unaffected name-dates only: {u['mean']:+.4f} (t {u['t_stat']:+.2f})")
            print(f"   affected rows: 91-day return {a['mean_91d_return_k_above_1']:+.2f}% where the engine was too low "
                  f"(k>1), {a['mean_91d_return_k_below_1']:+.2f}% where too high (k<1), "
                  f"{a['mean_91d_return_unaffected']:+.2f}% unaffected | valuation score "
                  f"{a['mean_valuation_score_engine']:.1f} engine, {a['mean_valuation_score_corrected']:.1f} corrected")
            print(f"   EPS growth across a split: {c['eps_growth_across_a_split']} of {c['eps_growth_made']} | "
                  "TTM not consecutive: " + ", ".join(
                      f"{m} {v['not_consecutive']}/{v['made']}" for m, v in c["ttm_gap"].items()), flush=True)
        for name in ("A", "D"):
            print(f"   set {name} input age: " + " | ".join(
                f"{m}: median {v['median_days']:.0f} d, >200 d {v['older_than_200_days'] / max(v['with_a_fact'], 1):.1%}, "
                f">400 d {v['older_than_400_days'] / max(v['with_a_fact'], 1):.1%} ({v['names_older_than_400_days']} names)"
                for m, v in out["counts"][name]["input_age"].items()))
        print(f"names whose cap differs with no split found: {out['names_differing_without_a_split']}")

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "s1_split_test.json").write_text(json.dumps({"snapshot": snapshot_date, **results}, indent=2, default=str),
                                            encoding="utf-8")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
