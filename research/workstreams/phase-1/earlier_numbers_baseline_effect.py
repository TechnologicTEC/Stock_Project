"""What the corrected company numbers do to the 2021-26 baseline (the owner, 5 Dec
2026: "Measure the fix's effect on the 2021-26 baseline and report it beside
Phase 0's numbers without overwriting them").

Phase 0 held some names under a later company's SEC number, so on the months
before that number first reported they had no filings and were scored on
momentum alone (Exxon on 59 of its 60 months). earlier_numbers.csv and
predecessors.csv now say which company each was. This script measures what
that changes. Written and committed before it is run.

WHAT IT DOES
  1. Reads Phase 0's saved monthly panels (research/data/panels/phase0/
     panel_M_<index>.parquet). NOTHING IS WRITTEN BACK TO THEM.
  2. Finds the rows whose month belongs to an earlier company
     (research.lab.company_numbers.number_for) with a number other than the
     one Phase 0 held.
  3. THE CHECK THAT IT COMPUTES WHAT PHASE 0 COMPUTED: scores those rows with
     Phase 0's own function (research.lab0.rebuild.score_dates, the engine's
     reconstruction, the WS00-S1 market-cap correction) from the number Phase
     0 held, and compares every one with the saved row: the status, the two
     composite scores, the four factor scores and the correction factor. If
     any differs the script STOPS and reports it; nothing further is measured.
  4. Scores the same rows again from the earlier company's filings. Nothing
     else about a row changes: prices, sector, membership and returns are the
     saved ones.
  5. Computes the baseline (WS00-F1: true members, corrected market cap, total
     return, monthly grid, 21 trading days; research.lab0.stats) on the saved
     panel and on the panel with those rows replaced. The saved S&P 500 figure
     must come out as Phase 0 reported it, +0.0274 (t 1.80), or the script
     stops.

THE LOCK. No return dated before 1 September 2021 is read or used. The S&P 500
panel starts there. The S&P 400 panel holds one earlier month (entered 2
August 2021): its rows are dropped as the file is read, before anything is
computed. So the S&P 400 figures here are on the months entered from 1
September 2021, saved and corrected alike, and Phase 0's own +0.0226 (t 1.66),
which includes that one month, is shown beside them and is not reproduced.
No score is computed for a date before September 2021.

WHAT IT DOES NOT DO: it does not re-run Phase 0, change a Phase 0 file, or
touch WS00-H2016. The numbers it gives are reported BESIDE Phase 0's.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/earlier_numbers_baseline_effect.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"

import json  # noqa: E402
from bisect import bisect_right  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from engine import config  # noqa: F401,E402
from engine import price_history, screener  # noqa: E402
from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, paths  # noqa: E402
from research.lab0 import edgar_raw, guard, identity, manifest, past_prices, rebuild, sectors, splits, stats  # noqa: E402
from research.lab0 import market_cap as phase0_cap  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "earlier_numbers_baseline_effect.json"
SNAPSHOT = "2026-12-02"
LOCK = date(2021, 9, 1)
FACTORS = ("valuation", "growth", "profitability", "momentum")
SAME = 0.002                               # ws-00/s1_split_test.SAME: |k - 1| under this is rounding
PRICES_FROM, PRICES_TO = date(2019, 6, 1), date(2026, 12, 2)
PHASE0_REPORTED = {"sp500": {"mean": 0.0274, "t": 1.80}, "sp400": {"mean": 0.0226, "t": 1.66}}
COMPARED = ("status", "score", "score_corrected", "f_valuation_corrected", "k", "f_valuation", "f_growth",
            "f_profitability", "f_momentum")


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def raw_and_split(key: str):
    """(raw closes, split-adjusted closes) as Phase 0's s1_split_test.load_closes reads them."""
    path = paths.raw("alpaca", "raw_and_split") / f"{past_prices.file_stem(key)}.json"
    if not path.is_file():
        return None
    saved = json.loads(path.read_text(encoding="utf-8"))
    days = [date.fromisoformat(r[0]) for r in saved["rows"]]
    return (pd.Series([r[1] for r in saved["rows"]], index=days, dtype="float64"),
            pd.Series([r[2] for r in saved["rows"]], index=days, dtype="float64"))


def points(frame: pd.DataFrame) -> list[dict]:
    """ws-00/factor_tables.points for the version "baseline" and the return fwd_21d_total."""
    sub = frame[frame["in_D"] & (frame["status"] == rebuild.SCORED) & frame["fwd_21d_total"].notna()]
    columns = {"valuation": "f_valuation_corrected", "growth": "f_growth", "profitability": "f_profitability",
               "momentum": "f_momentum"}
    return [{"date": row.date, "ticker": row.key, "sector": row.sector_bucket, "score": row.score_corrected,
             "forward_return_pct": row.fwd_21d_total,
             "factors": {f: (getattr(row, c) if pd.notna(getattr(row, c)) else None) for f, c in columns.items()}}
            for row in sub.itertuples()]


def table(frame: pd.DataFrame) -> dict:
    pts = points(frame)
    out = {"name_dates": len(pts)}
    for factor in (None, *FACTORS):
        got = stats.summarise(stats.ic_by_date(pts, factor=factor), step_days=21, horizon_days=21)
        out[factor or "composite"] = {"mean_ic": round(got["mean"], 4), "t": round(got["t_stat"], 2),
                                      "months": got["n_dates"], "t_bar": round(got["t_bar"], 2)}
    return out


def main() -> int:
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    past = {row["key"]: row for row in cover.rows_of(HERE.parent / "ws-00" / "past_members.csv") if row["status"] == "ok"}
    profile_rows = manifest.read_rows(paths.must_exist(paths.raw("prod_snapshot", SNAPSHOT)), "api_cache.profile")

    panels, dropped = {}, {}
    for index in cover.INDEXES:
        frame = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")))
        frame["date"], frame["entry"] = frame["date"].map(the_day), frame["entry"].map(the_day)
        dropped[index] = int((frame["entry"] < LOCK).sum())
        panels[index] = frame[frame["entry"] >= LOCK].reset_index(drop=True)      # the lock: nothing earlier is kept

    # the rows whose month belongs to another company number than the one Phase 0 held
    affected: dict[str, dict] = {}
    for index, frame in panels.items():
        for row in frame[["key", "date", "entry"]].drop_duplicates().itertuples():
            held = today.get(row.key)
            now = numbers.number_for(row.key, row.date, row.entry, today, earlier)
            if now and held and now != held:
                item = affected.setdefault(row.key, {"held": held, "earlier": set(), "dates": set()})
                item["earlier"].add(now)
                item["dates"].add(row.date)
    for key, item in affected.items():
        if len(item["earlier"]) != 1:
            print(f"STOP: {key} has more than one earlier company in 2021-26: {item['earlier']}")
            return 2

    def name_data(key: str, cik: str, saved_bucket: str) -> rebuild.NameData:
        facts = paths.raw("edgar", "companyfacts") / f"CIK{cik}.json.gz"
        if not facts.is_file():
            facts = paths.must_exist(paths.raw("edgar_phase1", "companyfacts") / f"CIK{cik}.json.gz")
        if key in past:                                             # a past member, as survivorship_stage34.past_specs has it
            ticker = past[key]["ticker"]
            prices = past_prices.cached_bars(key, paths.raw("alpaca", "past_members"), lambda: (_ for _ in ()).throw(
                RuntimeError(f"{key}: bars not on disk")))[0]
            index_path = paths.raw("edgar", "submissions") / f"CIK{past[key]['cik']}.submissions.json.gz"
            entry = edgar_raw.read_json(index_path) if index_path.is_file() else {}
            finnhub_path = paths.raw("finnhub", "past_members") / f"{past_prices.file_stem(key)}.json"
            finnhub = json.loads(finnhub_path.read_text(encoding="utf-8")) if finnhub_path.is_file() else {}
            sec_names = [entry.get("name") or "", past[key]["sec_title"], past[key]["log_name"]]
            if finnhub.get("sector") and identity.names_agree(finnhub.get("name") or "", sec_names):
                profile = (screener.classify_sector_bucket(finnhub["sector"]), finnhub["sector"], finnhub["name"])
            else:                                                   # Phase 0's fallback bucket, as the panel saved it
                profile = (saved_bucket, entry.get("sicDescription") or None,
                           entry.get("name") or past[key]["sec_title"] or past[key]["log_name"])
        else:
            ticker = key
            prices = price_history.get_history_df(key, PRICES_FROM, PRICES_TO)
            profile = sectors.profile_inputs([key], profile_rows).get(key)
        if prices is None or prices.empty:
            raise RuntimeError(f"{key}: no prices in the scratch database or on disk")
        return rebuild.NameData(key=key, ticker=ticker, pit=edgar_raw.pit_from_file(facts), prices=prices, profile=profile)

    def scored(names: dict[str, rebuild.NameData], wanted: dict[str, set]) -> dict:
        """{(key, date): the panel's columns} by Phase 0's own steps (build_return_panel.py, lines 155 to 183)."""
        lookback = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
        dates = sorted({d for days in wanted.values() for d in days})
        factor_for = {}
        for key, name in names.items():
            days = list(name.prices.index)
            closes = raw_and_split(key)
            raw = closes[0] if closes else None
            events = splits.split_events(*closes) if closes else []
            for p in wanted[key]:
                i = bisect_right(days, p)
                day = days[i - 1] if i and days[i - 1] >= p - lookback else None
                got = phase0_cap.correction(
                    name.pit.get("shares", []), p, events,
                    raw_close=float(raw[day]) if day and raw is not None and day in raw.index and raw[day] == raw[day] else None,
                    engine_close=float(name.prices["close"].iloc[i - 1]) if day else None) if day else None
                if got and abs(got["k"] - 1.0) >= SAME:
                    factor_for[(key, p)] = got["k"]
        engine_rows, _ = rebuild.score_dates(names, dates)
        corrected_rows, _ = rebuild.score_dates(
            names, dates, adjust=lambda key, as_of, m: phase0_cap.scale(m, factor_for.get((key, as_of), 1.0)))
        engine = rebuild.to_frame(engine_rows)
        corrected = rebuild.to_frame(corrected_rows)[["key", "date", "score", "f_valuation"]].rename(
            columns={"score": "score_corrected", "f_valuation": "f_valuation_corrected"})
        merged = engine.merge(corrected, on=["key", "date"], how="left")
        out = {}
        for row in merged.to_dict("records"):
            if row["date"] in wanted[row["key"]]:
                row["k"] = factor_for.get((row["key"], row["date"]), 1.0)
                out[(row["key"], row["date"])] = {c: row[c] for c in COMPARED}
        return out

    saved_rows = {}
    for index, frame in panels.items():
        for row in frame[frame["key"].isin(affected)].to_dict("records"):
            if row["date"] in affected[row["key"]]["dates"]:
                saved_rows[(row["key"], row["date"])] = row
    buckets = {key: next(r["sector_bucket"] for (k, _), r in saved_rows.items() if k == key) for key in affected}
    wanted = {key: item["dates"] for key, item in affected.items()}

    def same(a, b) -> bool:
        if a is None or (isinstance(a, float) and a != a):
            return b is None or (isinstance(b, float) and b != b)
        if isinstance(a, str) or isinstance(b, str):
            return a == b
        return b is not None and b == b and abs(float(a) - float(b)) <= 1e-9

    # 3. the check: from the number Phase 0 held, the saved rows must come out exactly
    as_held = scored({key: name_data(key, item["held"], buckets[key]) for key, item in affected.items()}, wanted)
    differ = [(key, str(day), column, saved_rows[(key, day)][column], got[column])
              for (key, day), got in sorted(as_held.items()) for column in COMPARED
              if not same(saved_rows[(key, day)][column], got[column])]
    print(f"affected: {len(affected)} names, {len(saved_rows)} name-dates | rows dropped by the lock: {dropped}")
    print(f"THE CHECK: scored from the number Phase 0 held, {len(as_held)} rows, {len(as_held) * len(COMPARED)} values; "
          f"that differ from the saved panel: {len(differ)}")
    if differ:
        for item in differ[:25]:
            print("   DIFFERS", item)
        print("STOP: this script does not compute what Phase 0 computed. Nothing further is measured.")
        return 2

    # 4. the same rows from the earlier company's filings
    as_corrected = scored({key: name_data(key, next(iter(item["earlier"])), buckets[key]) for key, item in affected.items()}, wanted)

    result = {"run": engine_pin.stamp(), "rows_dropped_by_the_lock": dropped,
              "affected_names": {key: {"held_by_phase0": item["held"], "earlier_company": next(iter(item["earlier"])),
                                       "name_dates": len(item["dates"])} for key, item in sorted(affected.items())},
              "the_check_values_that_differ_from_the_saved_panel": len(differ), "indexes": {}}
    ok = True
    for index, frame in panels.items():
        fixed = frame.copy()
        changed = {"rows": 0, "members_rows": 0, "gained_valuation": 0, "gained_growth": 0, "gained_profitability": 0,
                   "composite_changed": 0}
        for i, row in enumerate(fixed.to_dict("records")):
            got = as_corrected.get((row["key"], row["date"]))
            if got is None:
                continue
            changed["rows"] += 1
            changed["members_rows"] += bool(row["in_D"])
            for factor, column in (("valuation", "f_valuation_corrected"), ("growth", "f_growth"), ("profitability", "f_profitability")):
                changed[f"gained_{factor}"] += pd.isna(row[column]) and not pd.isna(got[column])
            changed["composite_changed"] += not same(row["score_corrected"], got["score_corrected"])
            for column in COMPARED:
                fixed.at[i, column] = got[column]
        saved_table, fixed_table = table(frame), table(fixed)
        reported = PHASE0_REPORTED[index]
        reproduces = (index != "sp500" or (saved_table["composite"]["mean_ic"] == reported["mean"]
                                           and saved_table["composite"]["t"] == reported["t"]))
        ok = ok and reproduces
        result["indexes"][index] = {
            "phase0_reported_baseline_composite": reported,
            "months": "all of Phase 0's" if index == "sp500" else "entered from 1 September 2021 (Phase 0's figure has one more month)",
            "saved_panel": saved_table, "with_corrected_numbers": fixed_table, "rows_changed": changed,
            "the_saved_panel_gives_phase0s_reported_figure": reproduces if index == "sp500" else "not checked: one month is locked"}
        print(f"\n{index} ({result['indexes'][index]['months']}): rows changed {changed}")
        for name in ("composite", *FACTORS):
            a, b = saved_table[name], fixed_table[name]
            print(f"   {name:13s} saved {a['mean_ic']:+.4f} (t {a['t']:.2f}, {a['months']} months) | corrected numbers "
                  f"{b['mean_ic']:+.4f} (t {b['t']:.2f}) | bar {a['t_bar']:.2f}")
        print(f"   name-dates in the baseline: saved {saved_table['name_dates']}, corrected {fixed_table['name_dates']} | "
              f"Phase 0 reported {reported['mean']:+.4f} (t {reported['t']:.2f})")
    result["the_saved_sp500_panel_reproduces_phase0"] = ok
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())
    if not ok:
        print("STOP: the saved S&P 500 panel does not give Phase 0's reported figure through this script.")
        return 2
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
