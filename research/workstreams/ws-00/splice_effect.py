"""
What two spliced price series did to the Phase 0 ICs (the owner, 3 Dec 2026).

The identity re-check (past_members_series_check.py) found two past members
whose saved bars run on, after the company left, as the company that absorbed
it, close enough to a member date for a Phase 0 forward return to read them:

    Healthcare Realty (key HR@2022-07-21, S&P 400), left 21 Jul 2022
    WestRock (WRK, S&P 500), merged into Smurfit Westrock on 8 Jul 2024

This script measures the effect. It changes nothing that Phase 0 saved: the
panels are read, the two names' forward returns are worked out again from a
series that stops the day before the company left (identity.own_bars), and
every IC is computed again with the same functions Phase 0 used
(factor_tables.cell, research/lab0/stats.py). A name whose series has ended
gets its return to its last traded close (WS00-U4), as registered.

Three versions of every number:
  saved    the panels as Phase 0 left them. Must reproduce the stored results
           exactly, or the script stops: that is the check that this script
           computes what Phase 0 computed.
  two      Healthcare Realty and WestRock ended on the day they left.
  ended    `two`, plus every other past member whose saved series is padded or
           runs into a later holder of its ticker, ended at its own last traded
           bar (identity.own_bars). This measures what padding does.

Only dates inside the stored windows are touched. No score is recomputed.
Writes results/splice_effect.json.

Run from the repo root:
    python research/workstreams/ws-00/splice_effect.py 2026-12-02
"""
from __future__ import annotations

import csv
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
from engine import price_history, screener_validation as validation  # noqa: E402
from research.lab0 import identity, manifest, past_prices, rebuild, returns, stats  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import factor_tables  # noqa: E402
from build_return_panel import HORIZONS, all_closes  # noqa: E402
from gate1_loop_equality import HORIZON, RAW, STEP  # noqa: E402
from pull_past_members import wide_span  # noqa: E402
from survivorship_stage34 import FACTORS as STAGE_FACTORS, FAILURES, SETS, STILL_TRADES_WITHIN_DAYS, _not_pulled, label  # noqa: E402

HERE = Path(__file__).resolve().parent
PANELS = HERE.parents[1] / "data" / "panels" / "phase0"
RESULTS = HERE / "results"
TWO = {"HR@2022-07-21": "sp400", "WRK": "sp500"}
D_VERSIONS = ("D_engine", "baseline")          # the two versions of factor_tables that use the members on the date
TOLERANCE = 1e-9


def left_on() -> dict[str, tuple[date, str]]:
    """The day each of the two left, read from the files that record it."""
    check = json.loads((RESULTS / "past_members_series_check.json").read_text(encoding="utf-8"))
    hr = next(r for r in check["rows"] if r["key"] == "HR@2022-07-21")
    with open(HERE / "extra_changes.csv", encoding="utf-8", newline="") as handle:
        wrk = next(r for r in csv.DictReader(handle) if r["removed"] == "WRK")
    return {"HR@2022-07-21": (date.fromisoformat(hr["removed"]), "the S&P 400 change log's removal row"),
            "WRK": (date.fromisoformat(wrk["date"]), "extra_changes.csv")}


def saved_frame(key: str):
    return past_prices.cached_bars(key, RAW / "alpaca" / "past_members", _not_pulled)[0]


def cut_total(total, last_day: date | None):
    """The fully adjusted closes have no volume column, so they are ended on the
    same day as the traded series."""
    if total is None or last_day is None:
        return total
    return total[total.index <= last_day]


# --- grid R, sets A to D: the survivorship table (survivorship_stage34.py) --------

def survivorship_table(union: pd.DataFrame, past: pd.DataFrame) -> dict:
    """The set-building and statistics of survivorship_stage34.main, unchanged."""
    union, past = union.copy(), past.copy()
    union["in_C"], union["in_D"], union["gone"], union["past"] = union["in_B"], union["in_B"], False, False
    past["in_A"], past["in_B"], past["past"] = False, False, True
    past["in_C"], past["in_D"] = past["trades_today"], True
    columns = ["date", "key", "status", "score", "fwd_91d_price", "gone", "past", "in_A", "in_B", "in_C", "in_D",
               *[f"f_{f}" for f in STAGE_FACTORS[1:]]]
    panel = pd.concat([union[columns], past[columns]], ignore_index=True)
    usable = panel[(panel["status"] == rebuild.SCORED) & panel["fwd_91d_price"].notna()]

    def points(frame) -> list[dict]:
        return [{"date": r.date, "ticker": r.key, "score": r.score, "forward_return_pct": r.fwd_91d_price,
                 "factors": {f: getattr(r, f"f_{f}") if pd.notna(getattr(r, f"f_{f}")) else None
                             for f in STAGE_FACTORS[1:]}}
                for r in frame.itertuples()]

    sets = {name: points(usable[usable[f"in_{name}"]]) for name in SETS}
    out = {}
    for factor in STAGE_FACTORS:
        ic = {name: stats.ic_by_date(pts, factor=factor) for name, pts in sets.items()}
        entry = {name: stats.summarise(ic[name], step_days=STEP, horizon_days=HORIZON) for name in sets}
        for a, b in (("C", "B"), ("D", "C"), ("A", "D")):
            entry[f"{a}_minus_{b}"] = stats.paired(ic[a], ic[b], step_days=STEP, horizon_days=HORIZON)
        out[label(factor)] = entry
    out["_gone_inside_horizon"] = int((usable["in_D"] & usable["gone"]).sum())
    out["_names_in_C_not_B"] = int(usable[usable["in_C"] & ~usable["in_B"]]["key"].nunique())
    return out


def reprice_grid_R(past: pd.DataFrame, frames: dict, lo: date, hi: date, days: list[date], calendar: list[date]) -> tuple[pd.DataFrame, list]:
    """`past` with the forward return, the gone flag and "still trades" of the
    names in `frames` worked out again from the given series, the way
    survivorship_stage34 works them out. Also the rows it changed."""
    past, changed = past.copy(), []
    for key, frame in frames.items():
        prices = price_history.window(frame, lo, hi)
        trades = (not frame.empty) and frame.index[-1] >= calendar[-1] - timedelta(days=STILL_TRADES_WITHIN_DAYS)
        for i in past.index[past["key"] == key]:
            got = returns.forward_return(prices, past.at[i, "date"], HORIZON, days)
            new = round(got["return_pct"], 2) if got["return_pct"] is not None else None
            old = past.at[i, "fwd_91d_price"]
            if (new is None) != pd.isna(old) or (new is not None and abs(new - old) > TOLERANCE) \
                    or bool(past.at[i, "gone"]) != got["gone"]:
                changed.append({"key": key, "date": past.at[i, "date"].isoformat(), "saved": None if pd.isna(old) else float(old),
                                "now": new, "gone_saved": bool(past.at[i, "gone"]), "gone_now": got["gone"]})
            past.at[i, "fwd_91d_price"], past.at[i, "gone"] = new, got["gone"]
        past.loc[past["key"] == key, "trades_today"] = trades
    return past, changed


# --- the factor tables on both grids (factor_tables.py) -------------------------

def reprice_panels(panel_R: pd.DataFrame, panel_M: pd.DataFrame, frames: dict, totals: dict,
                   lo: date, hi: date, days: list[date], calendar: list[date]) -> tuple[pd.DataFrame, pd.DataFrame, list]:
    panel_R, panel_M, changed = panel_R.copy(), panel_M.copy(), []

    def note(grid, key, day, column, old, new):
        if (new is None) != pd.isna(old) or (new is not None and abs(new - old) > TOLERANCE):
            changed.append({"grid": grid, "key": key, "date": day.isoformat(), "column": column,
                            "saved": None if pd.isna(old) else float(old), "now": new})

    for key, frame in frames.items():
        total = totals[key]
        windowed = price_history.window(frame, lo, hi)
        for i in panel_R.index[panel_R["key"] == key]:
            day = panel_R.at[i, "date"]
            got = returns.forward_return(windowed, day, HORIZON, days)["return_pct"]
            price = round(got, 2) if got is not None else None
            got = returns.forward_return(total, day, 91, calendar)["return_pct"]
            tot = round(got, 2) if got is not None else None
            note("R", key, day, "fwd_91d_price", panel_R.at[i, "fwd_91d_price"], price)
            note("R", key, day, "fwd_91d_total", panel_R.at[i, "fwd_91d_total"], tot)
            panel_R.at[i, "fwd_91d_price"], panel_R.at[i, "fwd_91d_total"] = price, tot
        for i in panel_M.index[panel_M["key"] == key]:
            day, entry = panel_M.at[i, "date"], panel_M.at[i, "entry"]
            for h in HORIZONS:
                a = returns.forward_return_td(frame, entry, h, calendar)
                b = returns.forward_return_td(total, entry, h, calendar)
                note("M", key, day, f"fwd_{h}d_price", panel_M.at[i, f"fwd_{h}d_price"], a["return_pct"])
                note("M", key, day, f"fwd_{h}d_total", panel_M.at[i, f"fwd_{h}d_total"], b["return_pct"])
                panel_M.at[i, f"fwd_{h}d_price"], panel_M.at[i, f"fwd_{h}d_total"] = a["return_pct"], b["return_pct"]
                panel_M.at[i, f"gone_{h}d"] = a["gone"]
    return panel_R, panel_M, changed


def factor_cells(panel_R: pd.DataFrame, panel_M: pd.DataFrame) -> dict:
    frames, out = {"R": panel_R, "M": panel_M}, {}
    for grid, (panel, stem, step, horizon) in factor_tables.GRIDS.items():
        for version in D_VERSIONS:
            for r in ("price", "total"):
                cell = factor_tables.strip(factor_tables.cell(
                    factor_tables.points(frames[panel], version, f"{stem}_{r}"), step, horizon))
                out[f"{grid}/{version}_{r}"] = cell
    return out


def pick(summary: dict) -> dict:
    return {"mean": summary["mean"], "t_stat": summary["t_stat"]}


def same(a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= TOLERANCE


def main(snapshot_date: str) -> int:
    snapshot = RAW / "prod_snapshot" / snapshot_date
    stored_runs = {r["cache_key"].split(":")[1]: json.loads(r["value_json"])
                   for r in manifest.read_rows(snapshot, "api_cache.universe_validation")}
    windows = {n: (date.fromisoformat(stored_runs[n]["window_start"]), date.fromisoformat(stored_runs[n]["window_end"]))
               for n in ("sp500", "sp400")}
    spans = {n: (s - timedelta(days=validation._PRICE_WARMUP_DAYS), min(e + timedelta(days=HORIZON), date.today()))
             for n, (s, e) in windows.items()}
    calendar = list(price_history.get_history_df("SPY", *wide_span(snapshot)).index)
    stored_stage34 = json.loads((RESULTS / "survivorship_stage34.json").read_text(encoding="utf-8"))
    stored_tables = json.loads((RESULTS / "factor_tables.json").read_text(encoding="utf-8"))
    check = json.loads((RESULTS / "past_members_series_check.json").read_text(encoding="utf-8"))
    history = identity.load_history(RAW / "sec_ticker_history")
    left = left_on()

    # Who is ended, and where. `two`: the day the company left. `ended`: also the
    # padded names, and the names whose later bars are another holder of the ticker.
    index_of = {r["key"]: r["indexes"] for r in check["rows"]}
    cik_of = {r["key"]: r["cik"] for r in check["rows"]}
    also = [r["key"] for r in check["rows"]
            if r["key"] not in TWO and (r["saved"]["verdict"] == identity.PADDED
                                        or (r["saved"]["verdict"] == identity.SPLICED and r["saved"]["traded_after_listing"]))]
    frames = {"two": {}, "ended": {}}
    ends = {}
    for key in TWO:
        own = identity.own_bars(saved_frame(key), None, left_on=left[key][0])
        frames["two"][key] = frames["ended"][key] = own
        ends[key] = {"last_bar_saved": saved_frame(key).index[-1].isoformat(), "last_own_bar": own.index[-1].isoformat(),
                     "left_on": left[key][0].isoformat(), "date_from": left[key][1]}
    for key in also:
        own = identity.own_bars(saved_frame(key), identity.listed_span(cik_of[key], history))
        frames["ended"][key] = own
        ends[key] = {"last_bar_saved": saved_frame(key).index[-1].isoformat(),
                     "last_own_bar": own.index[-1].isoformat() if len(own) else None}
    print("ended at:", {k: v["last_own_bar"] for k, v in ends.items()}, flush=True)

    out = {"snapshot": snapshot_date, "series_ended": ends, "also_ended_in_the_third_version": also, "universes": {}}
    for index, (start, end) in windows.items():
        lo, hi = spans[index]
        days = [d for d in calendar if lo <= d <= hi]
        union = pd.read_parquet(PANELS / f"union_on_{index}_grid_R.parquet")
        past = pd.read_parquet(PANELS / f"past_members_on_{index}_grid_R.parquet")
        panel_R = pd.read_parquet(PANELS / f"panel_R_{index}.parquet")
        panel_M = pd.read_parquet(PANELS / f"panel_M_{index}.parquet")
        here = lambda keys: {k: f for k, f in keys.items() if index in index_of[k]}  # noqa: E731

        # ---- saved: must reproduce the stored results, and re-pricing from the saved series must change nothing
        tables = {"saved": survivorship_table(union, past)}
        cells = {"saved": factor_cells(panel_R, panel_M)}
        off = []
        for name in ("composite", "valuation", "growth", "profitability", "momentum"):
            for s in SETS:
                for field in ("mean", "t_stat"):
                    if not same(tables["saved"][name][s][field], stored_stage34[index]["factors"][name][s][field]):
                        off.append(f"stage34 {name} {s} {field}")
            for cell_name, cell in cells["saved"].items():
                grid, version = cell_name.split("/")
                for kind in ("raw", "sector_neutral"):
                    for field in ("mean", "t_stat"):
                        if not same(cell[name][kind][field], stored_tables[index][grid][version][name][kind][field]):
                            off.append(f"factor_tables {cell_name} {name} {kind} {field}")
        saved_frames = {k: saved_frame(k) for k in here(frames["ended"])}
        totals_saved = {k: all_closes(k) for k in saved_frames}
        _, repriced_R = reprice_grid_R(past, saved_frames, lo, hi, days, calendar)
        _, _, repriced = reprice_panels(panel_R, panel_M, saved_frames, totals_saved, lo, hi, days, calendar)
        reproduced = not off and not repriced_R and not repriced
        print(f"\n=== {index}: stored results reproduced from the saved panels: {not off}; re-pricing the "
              f"{len(saved_frames)} names from their saved series changes {len(repriced_R) + len(repriced)} values", flush=True)
        if not reproduced:
            print("STOP: this script does not compute what Phase 0 computed.", off[:8], repriced_R[:4], repriced[:4])
            return 1

        entry = {"reproduces_the_stored_results": True, "names_ended": {}, "rows_changed": {}, "survivorship_grid_R": {},
                 "factor_tables": {}}
        for version in ("two", "ended"):
            mine = here(frames[version])
            totals = {k: cut_total(all_closes(k), f.index[-1] if len(f) else None) for k, f in mine.items()}
            past_v, changed_R = reprice_grid_R(past, mine, lo, hi, days, calendar)
            panel_R_v, panel_M_v, changed = reprice_panels(panel_R, panel_M, mine, totals, lo, hi, days, calendar)
            tables[version] = survivorship_table(union, past_v)
            cells[version] = factor_cells(panel_R_v, panel_M_v)
            entry["names_ended"][version] = sorted(mine)
            entry["rows_changed"][version] = {"survivorship_grid_R": changed_R, "panels": changed}
            print(f"{version}: {sorted(mine)} | grid R rows changed {len(changed_R)}, panel values changed {len(changed)}",
                  flush=True)

        for name in ("composite", "valuation", "growth", "profitability", "momentum"):
            entry["survivorship_grid_R"][name] = {
                s: {v: pick(tables[v][name][s]) for v in tables} for s in ("C", "D", "A_minus_D", "D_minus_C")}
            for cell_name in cells["saved"]:
                entry["factor_tables"].setdefault(cell_name, {})[name] = {
                    kind: {v: pick(cells[v][cell_name][name][kind]) for v in cells} for kind in ("raw", "sector_neutral")}
        entry["survivorship_counts"] = {v: {"gone_inside_horizon": tables[v]["_gone_inside_horizon"],
                                            "names_C_adds_to_B": tables[v]["_names_in_C_not_B"]} for v in tables}
        # Each number's own bar: Student's t for the composite and for a paired
        # difference; Bonferroni's over the four factors for a single factor.
        def family_bar(summary: dict, name: str) -> float:
            if name == "composite":
                return summary["t_bar"]
            return validation.bonferroni_t_threshold(len(factor_tables.FACTORS), df=summary["n_dates_eff"] - 1)

        for name, by_set in entry["survivorship_grid_R"].items():
            for s in by_set:
                by_set[s]["bar"] = (tables["saved"][name][s]["t_bar"] if "_minus_" in s
                                    else family_bar(tables["saved"][name][s], name))
        for cell_name, by_name in entry["factor_tables"].items():
            bars = cells["saved"][cell_name]["bars"]
            for name, by_kind in by_name.items():
                for kind in by_kind:
                    by_kind[kind]["bar"] = bars["single"] if name == "composite" else bars["four_factors"]

        # the largest move of any IC and any t, and any t that changes side of its bar, per version
        for version in ("two", "ended"):
            moves, crossed = [], []

            def compare(by_version: dict, where: str) -> None:
                before, after, bar = by_version["saved"], by_version[version], by_version["bar"]
                moves.append((abs(after["mean"] - before["mean"]), abs(after["t_stat"] - before["t_stat"]), where))
                if (abs(before["t_stat"]) >= bar) != (abs(after["t_stat"]) >= bar):
                    crossed.append({"where": where, "t_saved": before["t_stat"], "t_now": after["t_stat"], "bar": bar})

            for name, by_set in entry["survivorship_grid_R"].items():
                for s, by_version in by_set.items():
                    compare(by_version, f"survivorship {name} {s}")
            for cell_name, by_name in entry["factor_tables"].items():
                for name, by_kind in by_name.items():
                    for kind, by_version in by_kind.items():
                        compare(by_version, f"{cell_name} {name} {kind}")
            entry.setdefault("changes_side_of_its_bar", {})[version] = crossed
            print(f"   {version}: numbers that change side of their own bar: {crossed}")
            big_ic, big_t = max(moves, key=lambda m: m[0]), max(moves, key=lambda m: m[1])
            entry.setdefault("largest_move", {})[version] = {
                "numbers_compared": len(moves), "ic": big_ic[0], "ic_where": big_ic[2], "t": big_t[1], "t_where": big_t[2]}
            print(f"   {version}: {len(moves)} numbers compared | largest IC move {big_ic[0]:.5f} ({big_ic[2]}) | "
                  f"largest t move {big_t[1]:.3f} ({big_t[2]})")
        for where, cell_name in (("grid M, 21 days, baseline, total return", "M_21d/baseline_total"),
                                 ("grid R, 91 days, baseline, total return", "R_91d/baseline_total")):
            for name in ("composite", "valuation"):
                v = entry["factor_tables"][cell_name][name]["raw"]
                print(f"   {where}, {name}: saved {v['saved']['mean']:+.4f} (t {v['saved']['t_stat']:+.2f}) | two "
                      f"{v['two']['mean']:+.4f} (t {v['two']['t_stat']:+.2f}) | ended {v['ended']['mean']:+.4f} "
                      f"(t {v['ended']['t_stat']:+.2f})")
        for name in ("composite", "valuation"):
            for s in ("C", "D"):
                v = entry["survivorship_grid_R"][name][s]
                print(f"   survivorship table, {name}, set {s}: saved {v['saved']['mean']:+.4f} (t {v['saved']['t_stat']:+.2f}) | "
                      f"two {v['two']['mean']:+.4f} (t {v['two']['t_stat']:+.2f}) | ended {v['ended']['mean']:+.4f} "
                      f"(t {v['ended']['t_stat']:+.2f})")
        out["universes"][index] = entry

    (RESULTS / "splice_effect.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8", newline="\n")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
