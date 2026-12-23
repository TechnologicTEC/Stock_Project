"""
Survivorship column C, with four dead companies taken out of it (the owner, 3 Dec 2026).

Column C of the survivorship table is "today's members that were members then,
plus past members that still trade". Phase 0 called a past member "still
trading" when its saved price series ran to the end of the calendar
(survivorship_stage34.py). Four series ran on though the company had left:

    Healthcare Realty (HR@2022-07-21) and WestRock (WRK): the series carries on
        as the company that absorbed it;
    IHS Markit (INFO) and SunPower (SPWR): the series carries on as a later
        holder of the ticker.

(past_members_series_check.py, splice_effect.py.) They belong in column D only.

This script reads the saved panels, shows that it reproduces the stored column
C and the "names added by C" figures exactly, then takes the four out of C and
computes column C again. Nothing else is touched: column D holds the same names
with the same saved returns as before, and columns A and B do not involve past
members at all.

Writes results/survivorship_column_c.json.

Run from the repo root:
    python research/workstreams/ws-00/survivorship_column_c.py 2026-12-02
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"

import pandas as pd  # noqa: E402

from engine import config  # noqa: F401,E402
from research.lab0 import manifest, rebuild  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate1_loop_equality import RAW, grid  # noqa: E402
from splice_effect import survivorship_table  # noqa: E402
from survivorship_stage34 import FACTORS, SETS  # noqa: E402

HERE = Path(__file__).resolve().parent
PANELS = HERE.parents[1] / "data" / "panels" / "phase0"
RESULTS = HERE / "results"
NOT_TRADING = {"HR@2022-07-21": "sp400", "WRK": "sp500", "INFO": "sp500", "SPWR": "sp400"}
NAMES = ("composite", "valuation", "growth", "profitability", "momentum")
TOLERANCE = 1e-9


def added_by_stage(union: pd.DataFrame, past: pd.DataFrame, dates: list[date]) -> dict:
    """The per-date figures of survivorship_stage34.main for the names each
    stage adds, averaged over dates the same way."""
    union, past = union.copy(), past.copy()
    union["in_C"], union["in_D"], union["gone"], union["past"] = union["in_B"], union["in_B"], False, False
    past["in_A"], past["in_B"], past["past"] = False, False, True
    past["in_C"], past["in_D"] = past["trades_today"], True
    columns = ["date", "key", "status", "score", "fwd_91d_price", "gone", "past", "in_A", "in_B", "in_C", "in_D",
               *[f"f_{f}" for f in FACTORS[1:]]]
    panel = pd.concat([union[columns], past[columns]], ignore_index=True)
    usable = panel[(panel["status"] == rebuild.SCORED) & panel["fwd_91d_price"].notna()]
    per_date = []
    for d in dates:
        u = usable[usable["date"] == d]
        added_c = u[u["in_C"] & ~u["in_B"]]
        added_d = u[u["in_D"] & ~u["in_C"]]
        per_date.append({
            **{f"n_{s}": int(u[f"in_{s}"].sum()) for s in SETS},
            "n_added_C": len(added_c), "n_added_D": len(added_d),
            "ret_added_C": added_c["fwd_91d_price"].mean() if len(added_c) else None,
            "ret_added_D": added_d["fwd_91d_price"].mean() if len(added_d) else None,
            "score_added_C": added_c["score"].mean() if len(added_c) else None,
            "score_added_D": added_d["score"].mean() if len(added_d) else None,
            "ret_B": u[u["in_B"]]["fwd_91d_price"].mean(), "score_B": u[u["in_B"]]["score"].mean()})
    pdf = pd.DataFrame(per_date)
    return {"mean_names_C": float(pdf["n_C"].mean()), "mean_names_D": float(pdf["n_D"].mean()),
            "mean_names_added_by_C": float(pdf["n_added_C"].mean()),
            "mean_names_added_by_D": float(pdf["n_added_D"].mean()),
            "mean_91d_return_of_names_added_by_C": float(pdf["ret_added_C"].mean()),
            "mean_91d_return_of_names_added_by_D": float(pdf["ret_added_D"].mean()),
            "mean_score_of_names_added_by_C": float(pdf["score_added_C"].mean()),
            "mean_score_of_names_added_by_D": float(pdf["score_added_D"].mean()),
            "mean_91d_return_B": float(pdf["ret_B"].mean()), "mean_score_B": float(pdf["score_B"].mean())}


def pick(summary: dict) -> dict:
    return {"mean": summary["mean"], "t_stat": summary["t_stat"], "n_dates": summary["n_dates"]}


def main(snapshot_date: str) -> int:
    snapshot = RAW / "prod_snapshot" / snapshot_date
    runs = {r["cache_key"].split(":")[1]: json.loads(r["value_json"])
            for r in manifest.read_rows(snapshot, "api_cache.universe_validation")}
    stored = json.loads((RESULTS / "survivorship_stage34.json").read_text(encoding="utf-8"))
    out = {"snapshot": snapshot_date, "taken_out_of_column_C": NOT_TRADING,
           "past_members_counted_as_still_trading": {"stored": stored["still_trade"], "now": None},
           "past_members_counted_as_gone": {"stored": stored["gone"], "now": None}, "universes": {}}
    moved = 0
    for index in ("sp500", "sp400"):
        dates = grid(date.fromisoformat(runs[index]["window_start"]), date.fromisoformat(runs[index]["window_end"]))
        union = pd.read_parquet(PANELS / f"union_on_{index}_grid_R.parquet")
        past = pd.read_parquet(PANELS / f"past_members_on_{index}_grid_R.parquet")

        # ---- as saved: must be the stored numbers
        table, sets = survivorship_table(union, past), added_by_stage(union, past, dates)
        off = [f"{n} {s} {f}" for n in NAMES for s in SETS for f in ("mean", "t_stat")
               if abs(table[n][s][f] - stored[index]["factors"][n][s][f]) > TOLERANCE]
        off += [k for k, v in sets.items() if abs(v - stored[index]["sets"][k]) > TOLERANCE]
        print(f"=== {index}: stored column C and stage figures reproduced: {not off}", flush=True)
        if off:
            print("STOP: this script does not compute what Phase 0 computed.", off[:8])
            return 1

        # ---- the four taken out of C
        mine = sorted(k for k, i in NOT_TRADING.items() if i == index)
        was_trading = {k: bool(past[past["key"] == k]["trades_today"].all()) and int((past["key"] == k).sum()) > 0
                       for k in mine}
        if not all(was_trading.values()):
            print("STOP: a name to take out was not in column C.", was_trading)
            return 1
        fixed = past.copy()
        fixed.loc[fixed["key"].isin(mine), "trades_today"] = False
        moved += len(mine)
        table_now, sets_now = survivorship_table(union, fixed), added_by_stage(union, fixed, dates)
        unchanged = all(abs(table_now[n][s][f] - table[n][s][f]) <= TOLERANCE
                        for n in NAMES for s in ("A", "B", "D") for f in ("mean", "t_stat"))
        entry = {"taken_out": mine, "rows_of_those_names": int(past["key"].isin(mine).sum()),
                 "columns_A_B_D_unchanged": unchanged, "column_C": {}, "C_minus_B": {}, "D_minus_C": {},
                 "stage_figures": {k: {"stored": sets[k], "now": sets_now[k]} for k in sets}}
        for n in NAMES:
            entry["column_C"][n] = {"stored": pick(table[n]["C"]), "now": pick(table_now[n]["C"])}
            for pair in ("C_minus_B", "D_minus_C"):
                entry[pair][n] = {"stored": pick(table[n][pair]), "now": pick(table_now[n][pair])}
        out["universes"][index] = entry
        print(f"taken out of C: {mine} ({entry['rows_of_those_names']} rows) | A, B and D unchanged: {unchanged}")
        for n in NAMES:
            c = entry["column_C"][n]
            print(f"   C {n:14} stored {c['stored']['mean']:+.4f} ({c['stored']['t_stat']:+.2f}) -> "
                  f"{c['now']['mean']:+.4f} ({c['now']['t_stat']:+.2f})")
        for k in ("mean_names_C", "mean_names_added_by_C", "mean_91d_return_of_names_added_by_C",
                  "mean_score_of_names_added_by_C", "mean_91d_return_B", "mean_score_B"):
            print(f"   {k:40} stored {sets[k]:+.3f} -> {sets_now[k]:+.3f}")
    out["past_members_counted_as_still_trading"]["now"] = stored["still_trade"] - moved
    out["past_members_counted_as_gone"]["now"] = stored["gone"] + moved
    (RESULTS / "survivorship_column_c.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8",
                                                        newline="\n")
    guard.assert_scratch()
    print(f"still trading {stored['still_trade']} -> {stored['still_trade'] - moved}; gone {stored['gone']} -> "
          f"{stored['gone'] + moved}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
