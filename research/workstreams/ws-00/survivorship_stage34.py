"""
Survivorship, stages 3 and 4 (registry WS00-U1, sets C and D).

A = today's list applied to every date (what the platform does).
B = today's names that were members on that date (stage 2).
C = B plus past members that still trade today.
D = C plus past members that no longer trade (taken over, failed, moved away).

D is the corrected universe: every company that was in the index on the date,
as far as it could be identified, priced and scored.

Method fixed in the registry (`stages_c_d_method`) before any price for these
names was pulled. Same grid, horizon and return as the stored validation (every
30 days, 91-day price-only return), same engine scoring and statistics, compared
paired per date. A past member that stops trading inside the 91 days gets its
return to its last traded close.

Run from the repo root, after pull_past_members.py:
    python research/workstreams/ws-00/survivorship_stage34.py 2026-12-02
"""
from __future__ import annotations

import csv
import json
import os
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"

import pandas as pd  # noqa: E402

from engine import config  # noqa: F401,E402
from engine import price_history, screener, screener_validation as validation, universe  # noqa: E402
from research.lab0 import edgar_raw, identity, load, manifest, past_prices, rebuild, returns, sectors, stats  # noqa: E402
from research.lab0.rebuild import NameData  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate1_loop_equality import HORIZON, RAW, STEP, grid  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PANELS = ROOT / "data" / "panels" / "phase0"
OUT = HERE / "results"
FACTORS = (None, "valuation", "growth", "profitability", "momentum")
FAILURES = {"FRC", "SBNY", "SIVB"}           # FDIC receiverships (registry WS00-U1)
STILL_TRADES_WITHIN_DAYS = 10
SETS = ("A", "B", "C", "D")


def label(factor):
    return factor or "composite"


def _not_pulled():
    raise RuntimeError("bars not on disk: run pull_past_members.py first")


def past_specs(snapshot: Path) -> tuple[list[dict], dict]:
    """One spec per identified past member, with its sector and where the sector
    came from."""
    with open(HERE / "past_members.csv", encoding="utf-8", newline="") as handle:
        table = list(csv.DictReader(handle))
    todays = sorted(set(universe.tickers("sp500")) | set(universe.tickers("sp400")))
    live = edgar_raw.ticker_map(json.loads((RAW / "edgar" / "company_tickers.json").read_text(encoding="utf-8")))
    profiles = sectors.profile_inputs(todays, manifest.read_rows(snapshot, "api_cache.profile"))
    subs = RAW / "edgar" / "submissions"

    def filing_index(cik):
        path = subs / f"CIK{cik}.submissions.json.gz"
        return edgar_raw.read_json(path) if path.is_file() else {}

    known = [(str(filing_index(live[t]).get("sic") or ""), profiles[t][0])
             for t in todays if t in live and t in profiles]
    known = [(sic, bucket) for sic, bucket in known if sic]

    specs, sources = [], Counter()
    for row in table:
        if row["status"] != "ok":
            continue
        key, cik = row["key"], row["cik"]
        index_entry = filing_index(cik)
        sec_names = [index_entry.get("name") or "", row["sec_title"], row["log_name"]]
        profile_path = RAW / "finnhub" / "past_members" / f"{past_prices.file_stem(key)}.json"
        finnhub = json.loads(profile_path.read_text(encoding="utf-8")) if profile_path.is_file() else {}
        if finnhub.get("sector") and identity.names_agree(finnhub.get("name") or "", sec_names):
            profile = (screener.classify_sector_bucket(finnhub["sector"]), finnhub["sector"], finnhub["name"])
            source = "finnhub"
        else:
            bucket, digits = sectors.bucket_for_sic(index_entry.get("sic"), known)
            profile = (bucket or screener.DEFAULT_SECTOR_BUCKET, index_entry.get("sicDescription") or None,
                       index_entry.get("name") or row["sec_title"] or row["log_name"])
            source = f"sic_{digits}_digits" if bucket else "no_sector_found"
        sources[source] += 1
        specs.append({"key": key, "ticker": row["ticker"], "cik": cik, "profile": profile,
                      "sector_source": source, "log_name": row["log_name"]})
    excluded = Counter(r["status"].split(":")[0] for r in table if r["status"] != "ok")
    return specs, {"n_keys": len(table), "n_identified": len(specs), "not_added_by_status": dict(excluded),
                   "sector_source": dict(sources), "sic_reference_names": len(known)}


def main(snapshot_date: str) -> int:
    snapshot = RAW / "prod_snapshot" / snapshot_date
    stored = {r["cache_key"].split(":")[1]: json.loads(r["value_json"])
              for r in manifest.read_rows(snapshot, "api_cache.universe_validation")}
    windows = {n: (date.fromisoformat(stored[n]["window_start"]), date.fromisoformat(stored[n]["window_end"]))
               for n in ("sp500", "sp400")}
    spans = {n: (s - timedelta(days=validation._PRICE_WARMUP_DAYS), min(e + timedelta(days=HORIZON), date.today()))
             for n, (s, e) in windows.items()}
    wide = (min(lo for lo, _ in spans.values()), max(hi for _, hi in spans.values()))
    for folder in (RAW / "alpaca" / "past_members", RAW / "finnhub" / "past_members",
                   RAW / "edgar" / "companyfacts", RAW / "edgar" / "submissions"):
        if problems := manifest.verify(folder):
            print(f"{folder} changed since it was recorded:", problems[:5])
            return 1

    specs, identity_report = past_specs(snapshot)
    print(f"past members: {identity_report}", flush=True)
    bars_folder = RAW / "alpaca" / "past_members"
    names, load_report = load.past_names(
        specs, edgar_folder=RAW / "edgar" / "companyfacts",
        load_prices=lambda spec: past_prices.cached_bars(spec["key"], bars_folder, _not_pulled)[0])
    print(f"loaded {load_report['n_loaded']} | no filings {list(load_report['facts_error'])} | "
          f"no prices {load_report['no_prices']} | price errors {list(load_report['price_error'])}", flush=True)
    spec_by_key = {s["key"]: s for s in specs}

    calendar = list(price_history.get_history_df("SPY", wide[0], wide[1]).index)
    still_trades = {k: (not n.prices.empty
                        and n.prices.index[-1] >= calendar[-1] - timedelta(days=STILL_TRADES_WITHIN_DAYS))
                    for k, n in names.items()}
    print(f"market calendar {calendar[0]} -> {calendar[-1]} | still trade: {sum(still_trades.values())}, "
          f"gone: {sum(not v for v in still_trades.values())}", flush=True)

    results = {}
    for index, (start, end) in windows.items():
        lo, hi = spans[index]
        dates = grid(start, end)
        days = [d for d in calendar if lo <= d <= hi]
        members = pd.read_parquet(PANELS / f"membership_{index}.parquet")
        member_keys = {d: set(g["key"]) for d, g in members.groupby("date")}
        ever = set(members["key"])
        cut = {k: NameData(key=n.key, ticker=n.ticker, pit=n.pit, profile=n.profile,
                           prices=price_history.window(n.prices, lo, hi))
               for k, n in names.items() if k in ever}
        print(f"\n=== {index}: scoring {len(cut)} past members x {len(dates)} dates ===", flush=True)
        rows, _ = rebuild.score_dates(cut, dates)
        past = rebuild.to_frame(rows)
        fwd = [returns.forward_return(cut[r["key"]].prices, r["date"], HORIZON, days) for r in rows]
        past["fwd_91d_price"] = [round(f["return_pct"], 2) if f["return_pct"] is not None else None for f in fwd]
        past["gone"] = [f["gone"] for f in fwd]
        past["last_trade"] = [f["last_trade"] for f in fwd]
        past["is_member"] = [k in member_keys[d] for k, d in zip(past["key"], past["date"])]
        past["trades_today"] = past["key"].map(still_trades)
        past["sector_source"] = past["key"].map(lambda k: spec_by_key[k]["sector_source"])
        past["cik"] = past["key"].map(lambda k: spec_by_key[k]["cik"])
        past = past[past["is_member"]].copy()
        PANELS.mkdir(parents=True, exist_ok=True)
        past.assign(universe=index).to_parquet(PANELS / f"past_members_on_{index}_grid_R.parquet", index=False)

        union = pd.read_parquet(PANELS / f"union_on_{index}_grid_R.parquet")
        union["in_C"], union["in_D"], union["gone"], union["past"] = union["in_B"], union["in_B"], False, False
        past["in_A"], past["in_B"], past["past"] = False, False, True
        past["in_C"], past["in_D"] = past["trades_today"], True
        columns = ["date", "key", "status", "score", "fwd_91d_price", "gone", "past", "in_A", "in_B", "in_C", "in_D",
                   *[f"f_{f}" for f in FACTORS[1:]]]
        panel = pd.concat([union[columns], past[columns]], ignore_index=True)
        usable = panel[(panel["status"] == rebuild.SCORED) & panel["fwd_91d_price"].notna()]

        def points(frame) -> list[dict]:
            return [{"date": r.date, "ticker": r.key, "score": r.score, "forward_return_pct": r.fwd_91d_price,
                     "factors": {f: getattr(r, f"f_{f}") if pd.notna(getattr(r, f"f_{f}")) else None
                                 for f in FACTORS[1:]}}
                    for r in frame.itertuples()]

        sets = {name: points(usable[usable[f"in_{name}"]]) for name in SETS}
        failed = usable[usable["in_D"]].copy()
        hit = failed["key"].isin(FAILURES) & failed["gone"]
        failed.loc[hit, "fwd_91d_price"] = -100.0
        sets["D_failures_at_minus_100"] = points(failed)

        out = {"window": [start.isoformat(), end.isoformat()], "n_dates": len(dates), "factors": {}}
        for factor in FACTORS:
            ic = {name: stats.ic_by_date(pts, factor=factor) for name, pts in sets.items()}
            entry = {name: stats.summarise(ic[name], step_days=STEP, horizon_days=HORIZON) for name in sets}
            for a, b in (("C", "B"), ("D", "C"), ("A", "D"), ("D", "D_failures_at_minus_100")):
                entry[f"{a}_minus_{b}"] = stats.paired(ic[a], ic[b], step_days=STEP, horizon_days=HORIZON)
            out["factors"][label(factor)] = entry
        out["returns"] = {name: stats.group_returns(pts) for name, pts in sets.items()}

        per_date = []
        for d in dates:
            g, u = panel[panel["date"] == d], usable[usable["date"] == d]
            added_c = u[u["in_C"] & ~u["in_B"]]
            added_d = u[u["in_D"] & ~u["in_C"]]
            per_date.append({
                "date": d, "true_members": len(member_keys[d]),
                **{f"n_{s}": int(u[f"in_{s}"].sum()) for s in SETS},
                "D_member_rows": int(g["in_D"].sum()),
                "past_member_rows": int((g["in_D"] & g["past"]).sum()),
                "past_scored_with_return": int((u["in_D"] & u["past"]).sum()),
                "n_added_C": len(added_c), "n_added_D": len(added_d),
                "ret_added_C": added_c["fwd_91d_price"].mean() if len(added_c) else None,
                "ret_added_D": added_d["fwd_91d_price"].mean() if len(added_d) else None,
                "score_added_C": added_c["score"].mean() if len(added_c) else None,
                "score_added_D": added_d["score"].mean() if len(added_d) else None,
                "ret_B": u[u["in_B"]]["fwd_91d_price"].mean(), "score_B": u[u["in_B"]]["score"].mean(),
                "n_gone_in_horizon": int((u["in_D"] & u["gone"]).sum()),
            })
        pdf = pd.DataFrame(per_date)
        pdf["year"] = [d.year for d in pdf["date"]]
        pdf["D_share"] = pdf["n_D"] / pdf["true_members"]
        out["sets"] = {
            **{f"mean_names_{s}": float(pdf[f"n_{s}"].mean()) for s in SETS},
            "D_share_of_true_members_mean": float(pdf["D_share"].mean()),
            "D_share_of_true_members_first_date": float(pdf["D_share"].iloc[0]),
            "D_share_of_true_members_min": float(pdf["D_share"].min()),
            "D_share_of_true_members_by_year": {int(y): float(v) for y, v in pdf.groupby("year")["D_share"].mean().items()},
            "mean_names_added_by_C": float(pdf["n_added_C"].mean()),
            "mean_names_added_by_D": float(pdf["n_added_D"].mean()),
            "mean_91d_return_of_names_added_by_C": float(pdf["ret_added_C"].mean()),
            "mean_91d_return_of_names_added_by_D": float(pdf["ret_added_D"].mean()),
            "mean_score_of_names_added_by_C": float(pdf["score_added_C"].mean()),
            "mean_score_of_names_added_by_D": float(pdf["score_added_D"].mean()),
            "mean_91d_return_B": float(pdf["ret_B"].mean()), "mean_score_B": float(pdf["score_B"].mean()),
            "past_member_rows": int(pdf["past_member_rows"].sum()),
            "past_member_rows_scored_with_return": int(pdf["past_scored_with_return"].sum()),
        }
        member_past = past
        out["past_rows_by_status"] = {str(k): int(v) for k, v in member_past["status"].value_counts().items()}
        out["past_rows_without_return"] = int(member_past["fwd_91d_price"].isna().sum())
        gone_rows = usable[usable["in_D"] & usable["gone"]]
        out["gone_inside_horizon"] = [
            {"key": r.key, "date": r.date.isoformat(), "return_pct": r.fwd_91d_price,
             "failure": r.key in FAILURES} for r in gone_rows.sort_values(["date", "key"]).itertuples()]
        out["per_date"] = [{**r, "date": r["date"].isoformat()} for r in per_date]
        results[index] = out

        s = out["sets"]
        print(f"names per date: A {s['mean_names_A']:.0f}, B {s['mean_names_B']:.0f}, C {s['mean_names_C']:.0f}, "
              f"D {s['mean_names_D']:.0f} | D holds {s['D_share_of_true_members_mean']:.1%} of true members on average "
              f"({s['D_share_of_true_members_first_date']:.1%} on the first date, lowest {s['D_share_of_true_members_min']:.1%})")
        print(f"past-member rows {s['past_member_rows']}, scored with a return {s['past_member_rows_scored_with_return']} "
              f"| by status {out['past_rows_by_status']} | no return {out['past_rows_without_return']}")
        print(f"added by C: {s['mean_names_added_by_C']:.0f} a date, mean 91-day return "
              f"{s['mean_91d_return_of_names_added_by_C']:+.2f}%, mean score {s['mean_score_of_names_added_by_C']:.1f} | "
              f"added by D: {s['mean_names_added_by_D']:.0f} a date, {s['mean_91d_return_of_names_added_by_D']:+.2f}%, "
              f"score {s['mean_score_of_names_added_by_D']:.1f} | B: {s['mean_91d_return_B']:+.2f}%, score {s['mean_score_B']:.1f}")
        print(f"rows where the name stopped trading inside the 91 days: {len(out['gone_inside_horizon'])}")
        print(f"{'':14}" + "".join(f"{n + ': IC':>10}{'t':>6}" for n in SETS)
              + f"{'C-B':>9}{'t':>6}{'D-C':>9}{'t':>6}{'A-D':>9}{'t':>6}{'bar':>6}")
        for factor in FACTORS:
            f = out["factors"][label(factor)]
            line = f"{label(factor):14}" + "".join(f"{f[n]['mean']:>+10.4f}{f[n]['t_stat']:>+6.2f}" for n in SETS)
            for pair in ("C_minus_B", "D_minus_C", "A_minus_D"):
                line += f"{f[pair]['mean']:>+9.4f}{f[pair]['t_stat']:>+6.2f}"
            print(line + f"{f['A_minus_D']['t_bar']:>6.2f}")
        fs = out["factors"]["composite"]["D_failures_at_minus_100"]
        print(f"failures at -100%: composite IC {fs['mean']:+.4f} (t {fs['t_stat']:+.2f})")
        print("91-day return: " + " | ".join(
            f"{n} universe {out['returns'][n]['universe_mean_return']:+.2f}%, top fifth minus universe "
            f"{out['returns'][n]['top_minus_universe']:+.2f}, top minus bottom {out['returns'][n]['top_minus_bottom']:+.2f}"
            for n in SETS), flush=True)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "survivorship_stage34.json").write_text(
        json.dumps({"snapshot": snapshot_date, "identity": identity_report, "load_report": load_report,
                    "still_trade": sum(still_trades.values()), "gone": sum(not v for v in still_trades.values()),
                    **results}, indent=2, default=str), encoding="utf-8")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
