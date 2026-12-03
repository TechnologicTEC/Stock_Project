"""
The Phase 0 return panel: scores and forward returns on both grids, for every
name that was ever in either index in the window.

Grid M (registry `grids.M`, made exact in CHANGELOG.md): the score uses what was
public at the last close of a month; the position is entered at the close of
the next month's first trading day and held 21, 63, 126 or 252 trading days.
Grid R is the stored validation's (every 30 days, 91 calendar days), already
scored; this adds its total return and sector.

For each (name, date): the engine's score and factor scores; the same with the
corrected market cap (WS00-S1); membership of today's list (A) and of the index
on that date (D); price-only return (the engine's series) and total return
(Alpaca's fully adjusted closes). A name that stops trading inside a horizon
gets its return to its last traded close (WS00-U4).

Writes research/data/panels/phase0/panel_M_<index>.parquet and
panel_R_<index>.parquet, and results/return_panel.json (coverage only: no IC is
computed here).

Run from the repo root, after s1_split_test.py and pull_all_adjusted.py:
    python research/workstreams/ws-00/build_return_panel.py 2026-12-02
"""
from __future__ import annotations

import json
import os
import sys
from bisect import bisect_right
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"

import pandas as pd  # noqa: E402

from engine import config  # noqa: F401,E402
from engine import price_history, screener, spinoffs, universe  # noqa: E402
from research.lab0 import edgar_raw, load, manifest, market_cap, membership, past_prices, rebuild, returns, splits  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import membership_stage1 as stage1  # noqa: E402
from gate1_loop_equality import RAW, sec_ticker_listing  # noqa: E402
from pull_past_members import wide_span  # noqa: E402
from s1_split_test import SAME, load_closes  # noqa: E402
from survivorship_stage34 import _not_pulled, past_specs  # noqa: E402

HERE = Path(__file__).resolve().parent
PANELS = HERE.parents[1] / "data" / "panels" / "phase0"
ALL = RAW / "alpaca" / "all_adjusted"
HORIZONS = (21, 63, 126, 252)
FACTORS = ("valuation", "growth", "profitability", "momentum")


def all_closes(key: str):
    path = ALL / f"{past_prices.file_stem(key)}.json"
    if not path.is_file():
        return None
    rows = json.loads(path.read_text(encoding="utf-8"))["rows"]
    return pd.DataFrame({"close": [r[1] for r in rows]}, index=[date.fromisoformat(r[0]) for r in rows])


def spin_offs_the_adjusted_series_misses(names: dict, closes: dict, total: dict) -> list[dict]:
    """Recorded spin-offs (engine/spinoffs.py) whose crash is still in Alpaca's
    fully adjusted series. For those the total return would need the engine's
    factor on top. Listed so the report can say how many there were."""
    missed = []
    for ticker, adjustments in spinoffs.recorded().items():
        if ticker not in names or ticker not in closes or total.get(ticker) is None:
            continue
        raw, adjusted = closes[ticker][0], total[ticker]["close"]
        days = sorted(set(raw.index) & set(adjusted.index))
        for item in adjustments:
            ex = date.fromisoformat(item["ex_date"])
            if ex not in days or days.index(ex) == 0:
                continue
            before = days[days.index(ex) - 1]
            relative = (adjusted[ex] / adjusted[before]) / (raw[ex] / raw[before])
            if abs(relative - 1.0) < abs(relative - 1.0 / item["factor"]):      # nearer "no adjustment"
                missed.append({"ticker": ticker, "ex_date": item["ex_date"], "factor": item["factor"]})
    return missed


def main(snapshot_date: str) -> int:
    snapshot = RAW / "prod_snapshot" / snapshot_date
    for folder in (ALL, RAW / "alpaca" / "raw_and_split", RAW / "alpaca" / "past_members"):
        if problems := manifest.verify(folder):
            print(f"{folder} changed since it was recorded:", problems[:5])
            return 1
    stored = {r["cache_key"].split(":")[1]: json.loads(r["value_json"])
              for r in manifest.read_rows(snapshot, "api_cache.universe_validation")}
    windows = {n: (date.fromisoformat(stored[n]["window_start"]), date.fromisoformat(stored[n]["window_end"]))
               for n in ("sp500", "sp400")}
    lo, hi = wide_span(snapshot)
    calendar = list(price_history.get_history_df("SPY", lo, hi).index)
    grids = {n: returns.month_starts(calendar, s, e) for n, (s, e) in windows.items()}
    score_dates = sorted({p for pairs in grids.values() for p, _ in pairs})
    print(f"calendar {calendar[0]} -> {calendar[-1]} | grid M: " + ", ".join(
        f"{n} {len(g)} months ({g[0][0]} -> {g[-1][0]})" for n, g in grids.items()), flush=True)

    # --- names ----------------------------------------------------------------
    todays = {n: set(universe.tickers(n)) for n in windows}
    union = sorted(todays["sp500"] | todays["sp400"])
    names, _ = load.current_names(
        union, lo, hi, cik_by_ticker=edgar_raw.ticker_map(sec_ticker_listing()),
        profile_rows=manifest.read_rows(snapshot, "api_cache.profile"), edgar_folder=RAW / "edgar" / "companyfacts")
    specs, _ = past_specs(snapshot)
    bars = RAW / "alpaca" / "past_members"
    past, _ = load.past_names(specs, edgar_folder=RAW / "edgar" / "companyfacts",
                              load_prices=lambda spec: past_prices.cached_bars(spec["key"], bars, _not_pulled)[0])
    past_keys = set(past)
    names.update(past)
    closes = {k: load_closes(k) for k in names}
    closes = {k: v for k, v in closes.items() if v is not None}
    events = {k: splits.split_events(*v) for k, v in closes.items()}
    total = {k: all_closes(k) for k in names}
    missed = spin_offs_the_adjusted_series_misses(names, closes, total)
    print(f"{len(names)} names ({len(past_keys)} past) | raw closes {len(closes)} | fully adjusted "
          f"{sum(v is not None and not v.empty for v in total.values())} | recorded spin-offs the adjusted "
          f"series misses: {missed}", flush=True)
    if missed:
        print("STOP: total returns would need the engine's spin-off factor for these; not implemented.")
        return 1

    # --- membership on the information dates -----------------------------------
    wiki = RAW / "wikipedia" / snapshot_date
    pages = {"sp500": (wiki / "sp500_changes.wikitext").read_text(encoding="utf-8"),
             "sp400": (wiki / "sp400.wikitext").read_text(encoding="utf-8")}
    lists = {n: stage1.project_list(n) for n in windows}
    logs = {}
    for n in windows:
        changes, _, _ = stage1.load_log(pages[n], stage1.load_aliases(n), stage1.extra_changes(n))
        logs[n] = [c for c in changes if c.date <= stage1.LIST_DATE]
    members, membership_report = {}, {}
    for n, pairs in grids.items():
        deviations, unloadable = [], set()
        for p, _ in pairs:
            then, _ = membership.members_on(p, lists[n], logs[n])
            members[(n, p)] = then
            deviations.append(len(then - stage1.SECOND_CLASSES) - stage1.TARGET[n])
            unloadable |= then - set(names)
        membership_report[n] = {
            "months": len(pairs), "deviation_range": [min(deviations), max(deviations)],
            "months_outside_tolerance": sum(abs(d) > stage1.TOLERANCE[n] for d in deviations),
            "members_with_no_data": sorted(unloadable)}
        print(f"{n} membership on {len(pairs)} month-ends: company count deviation {membership_report[n]['deviation_range']}"
              f" | members with no data loaded: {sorted(unloadable)}", flush=True)

    # --- scores: engine, then the corrected market cap for the names it touches --
    lookback = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
    factor_for = {}
    for key, name in names.items():
        days = list(name.prices.index)
        raw = closes.get(key, (None, None))[0]
        for p in score_dates:
            i = bisect_right(days, p)
            day = days[i - 1] if i and days[i - 1] >= p - lookback else None
            got = market_cap.correction(
                name.pit.get("shares", []), p, events.get(key, []),
                raw_close=float(raw[day]) if day and raw is not None and day in raw.index and raw[day] == raw[day] else None,
                engine_close=float(name.prices["close"].iloc[i - 1]) if day else None) if day else None
            if got and abs(got["k"] - 1.0) >= SAME:
                factor_for[(key, p)] = got["k"]
    touched = sorted({key for key, _ in factor_for})
    print(f"scoring {len(names)} names x {len(score_dates)} month-ends; then {len(touched)} names again with the "
          f"corrected market cap ({len(factor_for)} name-dates differ)", flush=True)
    engine_rows, _ = rebuild.score_dates(names, score_dates)
    frame = rebuild.to_frame(engine_rows)
    corrected_rows, _ = rebuild.score_dates(
        {k: names[k] for k in touched}, score_dates,
        adjust=lambda key, as_of, m: market_cap.scale(m, factor_for.get((key, as_of), 1.0)))
    corrected = rebuild.to_frame(corrected_rows)[["key", "date", "score", "f_valuation"]].rename(
        columns={"score": "score_corrected", "f_valuation": "f_valuation_corrected"})
    frame = frame.merge(corrected, on=["key", "date"], how="left")
    untouched = ~frame["key"].isin(touched)
    frame.loc[untouched, "score_corrected"] = frame.loc[untouched, "score"]
    frame.loc[untouched, "f_valuation_corrected"] = frame.loc[untouched, "f_valuation"]
    frame["k"] = [factor_for.get((k, d), 1.0) for k, d in zip(frame["key"], frame["date"])]
    keep = ["date", "key", "ticker", "status", "sector_bucket", "score", "score_corrected", "f_valuation_corrected",
            "k", *[f"f_{f}" for f in FACTORS]]
    frame = frame[keep]

    # --- grid M: returns from the entry day ------------------------------------
    report = {"calendar": [calendar[0].isoformat(), calendar[-1].isoformat()], "membership": membership_report,
              "names": len(names), "past_names": len(past_keys), "name_dates_market_cap_corrected": len(factor_for)}
    PANELS.mkdir(parents=True, exist_ok=True)
    for n, pairs in grids.items():
        entry_of = dict(pairs)
        wanted = {p for p, _ in pairs}
        panel = frame[frame["date"].isin(wanted)].copy()
        panel["in_A"] = panel["key"].isin(todays[n])
        panel["in_D"] = [k in members[(n, d)] for k, d in zip(panel["key"], panel["date"])]
        panel = panel[panel["in_A"] | panel["in_D"]].copy()
        panel["past"] = panel["key"].isin(past_keys)
        panel["entry"] = panel["date"].map(entry_of)
        for h in HORIZONS:
            price, tot, gone = [], [], []
            for key, entry in zip(panel["key"], panel["entry"]):
                a = returns.forward_return_td(names[key].prices, entry, h, calendar)
                b = returns.forward_return_td(total[key], entry, h, calendar)
                price.append(a["return_pct"])
                tot.append(b["return_pct"])
                gone.append(a["gone"])
            panel[f"fwd_{h}d_price"], panel[f"fwd_{h}d_total"], panel[f"gone_{h}d"] = price, tot, gone
        panel.assign(universe=n).to_parquet(PANELS / f"panel_M_{n}.parquet", index=False)
        scored = panel[panel["status"] == rebuild.SCORED]
        report[f"M_{n}"] = {
            "months": len(pairs), "first_as_of": pairs[0][0].isoformat(), "last_as_of": pairs[-1][0].isoformat(),
            "rows": len(panel), "scored": len(scored),
            "mean_names_A": float(scored[scored["in_A"]].groupby("date").size().mean()),
            "mean_names_D": float(scored[scored["in_D"]].groupby("date").size().mean()),
            "mean_true_members": float(sum(len(members[(n, p)]) for p in wanted) / len(wanted)),
            **{f"with_{h}d_price": int(scored[f"fwd_{h}d_price"].notna().sum()) for h in HORIZONS},
            **{f"with_{h}d_total": int(scored[f"fwd_{h}d_total"].notna().sum()) for h in HORIZONS},
            **{f"months_with_{h}d": int(scored[scored[f"fwd_{h}d_price"].notna()]["date"].nunique()) for h in HORIZONS},
            "price_but_no_total_21d": int((scored["fwd_21d_price"].notna() & scored["fwd_21d_total"].isna()).sum()),
            "gone_inside_21d": int(scored["gone_21d"].sum()),
        }
        r = report[f"M_{n}"]
        print(f"panel_M_{n}: {r['rows']} rows, {r['scored']} scored | names a month A {r['mean_names_A']:.0f}, "
              f"D {r['mean_names_D']:.0f} of {r['mean_true_members']:.0f} members | months with a finished return: "
              + ", ".join(f"{h}d {r[f'months_with_{h}d']}" for h in HORIZONS)
              + f" | price but no total (21d) {r['price_but_no_total_21d']} | gone inside 21d {r['gone_inside_21d']}",
              flush=True)

    # --- grid R: add the total return and the sector to the rows already scored --
    for n in windows:
        panel = pd.read_parquet(PANELS / f"s1_corrected_on_{n}_grid_R.parquet")
        panel = panel[panel["in_A"] | panel["in_D"]].copy()
        panel["fwd_91d_total"] = [
            (lambda got: round(got, 2) if got is not None else None)(
                returns.forward_return(total.get(k), d, 91, calendar)["return_pct"])
            for k, d in zip(panel["key"], panel["date"])]
        panel["sector_bucket"] = panel["key"].map(lambda k: names[k].profile[0] if k in names else None)
        panel = panel.rename(columns={"score_end": "score_corrected", "val_end": "f_valuation_corrected"})
        panel.to_parquet(PANELS / f"panel_R_{n}.parquet", index=False)
        scored = panel[(panel["status"] == rebuild.SCORED) & panel["fwd_91d_price"].notna()]
        report[f"R_{n}"] = {"rows": len(panel), "scored_with_price_return": len(scored),
                            "of_which_with_total_return": int(scored["fwd_91d_total"].notna().sum()),
                            "no_sector": int(panel["sector_bucket"].isna().sum())}
        print(f"panel_R_{n}: {report[f'R_{n}']}", flush=True)

    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "return_panel.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
