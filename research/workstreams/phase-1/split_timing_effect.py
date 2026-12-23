"""What the fixed split scaling does to the 2021-26 baseline (the owner, 5 Dec
2026: "Report the effect on Phase 0's numbers beside them, without
overwriting."). Written and committed before it is run.

Phase 0's market-cap correction applies a split a second time where the share
count was already restated for it (split_timing_count.py: 26 rows of the S&P
500 panel and 16 of the S&P 400 panel from September 2021). The lab's fixed
correction (research.lab.market_cap.phase0_correction_fixed) does not.

WHAT IT DOES, the same way as earlier_numbers_baseline_effect.py:
  1. Reads Phase 0's saved monthly panels. NOTHING IS WRITTEN BACK TO THEM.
     The S&P 400 panel's month entered on 2 August 2021 is dropped as the
     file is read (the lock).
  2. Finds the rows where the fixed correction's factor differs from the
     registered one's.
  3. THE CHECK: scores those rows with Phase 0's own function and the
     REGISTERED correction and compares every value with the saved row. Any
     difference: STOP, nothing further is measured.
  4. Scores them again with the FIXED correction. Nothing else changes.
  5. The baseline (WS00-F1) on the saved panel and on the panel with those
     rows replaced. The saved S&P 500 figure must come out as Phase 0
     reported it, +0.0274 (t 1.80), or the script stops.

No return dated before 1 September 2021 is read and no score is computed for
an earlier date. No Phase 0 file is changed and WS00-H2016 is not touched.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/split_timing_effect.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import earlier_numbers_baseline_effect as first  # noqa: E402  (starts on the scratch database; the shared pieces)

import json  # noqa: E402
from bisect import bisect_right  # noqa: E402
from datetime import timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from engine import price_history, screener  # noqa: E402
from research.lab import engine_pin, market_cap, paths, results  # noqa: E402
from research.lab0 import edgar_raw, guard, identity, manifest, past_prices, rebuild, sectors, splits  # noqa: E402
from research.lab0 import market_cap as phase0_cap  # noqa: E402

cover = first.cover
HERE = cover.HERE
OUT = HERE / "results" / "split_timing_effect.json"
COMPARED, SAME = first.COMPARED, first.SAME


def main() -> int:
    today, _ = cover.company_numbers()
    past = {row["key"]: row for row in cover.rows_of(HERE.parent / "ws-00" / "past_members.csv") if row["status"] == "ok"}
    profile_rows = manifest.read_rows(paths.must_exist(paths.raw("prod_snapshot", first.SNAPSHOT)), "api_cache.profile")
    counted = json.loads((HERE / "results" / "split_timing_count.json").read_text(encoding="utf-8"))
    keys = sorted({key for part in counted["a_phase0_panels_from_september_2021"].values() for key, _ in part["by_name"]})

    panels, dropped = {}, {}
    for index in cover.INDEXES:
        frame = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")))
        frame["date"], frame["entry"] = frame["date"].map(first.the_day), frame["entry"].map(first.the_day)
        dropped[index] = int((frame["entry"] < first.LOCK).sum())
        panels[index] = frame[frame["entry"] >= first.LOCK].reset_index(drop=True)

    saved_rows = {}
    for frame in panels.values():
        for row in frame[frame["key"].isin(keys)].to_dict("records"):
            saved_rows[(row["key"], row["date"])] = row
    wanted = {key: {day for (k, day) in saved_rows if k == key} for key in keys}

    def name_data(key: str) -> rebuild.NameData:
        cik = today[key]
        facts = paths.raw("edgar", "companyfacts") / f"CIK{cik}.json.gz"
        if not facts.is_file():
            facts = paths.must_exist(paths.raw("edgar_phase1", "companyfacts") / f"CIK{cik}.json.gz")
        bucket = next(r["sector_bucket"] for (k, _), r in saved_rows.items() if k == key)
        if key in past:
            prices = past_prices.cached_bars(key, paths.raw("alpaca", "past_members"), lambda: (_ for _ in ()).throw(
                RuntimeError(f"{key}: bars not on disk")))[0]
            index_path = paths.raw("edgar", "submissions") / f"CIK{past[key]['cik']}.submissions.json.gz"
            entry = edgar_raw.read_json(index_path) if index_path.is_file() else {}
            finnhub_path = paths.raw("finnhub", "past_members") / f"{past_prices.file_stem(key)}.json"
            finnhub = json.loads(finnhub_path.read_text(encoding="utf-8")) if finnhub_path.is_file() else {}
            if finnhub.get("sector") and identity.names_agree(finnhub.get("name") or "", [entry.get("name") or "", past[key]["sec_title"], past[key]["log_name"]]):
                profile = (screener.classify_sector_bucket(finnhub["sector"]), finnhub["sector"], finnhub["name"])
            else:
                profile = (bucket, entry.get("sicDescription") or None, entry.get("name") or past[key]["sec_title"] or past[key]["log_name"])
            ticker = past[key]["ticker"]
        else:
            ticker, prices = key, price_history.get_history_df(key, first.PRICES_FROM, first.PRICES_TO)
            profile = sectors.profile_inputs([key], profile_rows).get(key)
        return rebuild.NameData(key=key, ticker=ticker, pit=edgar_raw.pit_from_file(facts), prices=prices, profile=profile)

    names = {key: name_data(key) for key in keys}

    def scored(correction) -> tuple[dict, dict]:
        """({(key, date): the panel's columns}, {(key, date): k}) with `correction` in the place of Phase 0's."""
        lookback = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
        dates = sorted({d for days in wanted.values() for d in days})
        factor_for, every_k = {}, {}
        for key, name in names.items():
            days = list(name.prices.index)
            closes = first.raw_and_split(key)
            raw = closes[0] if closes else None
            events = splits.split_events(*closes) if closes else []
            for p in wanted[key]:
                i = bisect_right(days, p)
                day = days[i - 1] if i and days[i - 1] >= p - lookback else None
                got = correction(
                    name.pit.get("shares", []), p, events,
                    raw_close=float(raw[day]) if day and raw is not None and day in raw.index and raw[day] == raw[day] else None,
                    engine_close=float(name.prices["close"].iloc[i - 1]) if day else None) if day else None
                if got:
                    every_k[(key, p)] = got["k"]
                if got and abs(got["k"] - 1.0) >= SAME:
                    factor_for[(key, p)] = got["k"]
        engine_rows, _ = rebuild.score_dates(names, dates)
        corrected_rows, _ = rebuild.score_dates(
            names, dates, adjust=lambda key, as_of, m: phase0_cap.scale(m, factor_for.get((key, as_of), 1.0)))
        merged = rebuild.to_frame(engine_rows).merge(
            rebuild.to_frame(corrected_rows)[["key", "date", "score", "f_valuation"]].rename(
                columns={"score": "score_corrected", "f_valuation": "f_valuation_corrected"}), on=["key", "date"], how="left")
        out = {}
        for row in merged.to_dict("records"):
            if row["date"] in wanted[row["key"]]:
                row["k"] = factor_for.get((row["key"], row["date"]), 1.0)
                out[(row["key"], row["date"])] = {c: row[c] for c in COMPARED}
        return out, every_k

    def same(a, b) -> bool:
        if a is None or (isinstance(a, float) and a != a):
            return b is None or (isinstance(b, float) and b != b)
        if isinstance(a, str) or isinstance(b, str):
            return a == b
        return b is not None and b == b and abs(float(a) - float(b)) <= 1e-9

    registered, k_registered = scored(phase0_cap.correction)
    differ = [(key, str(day), column, saved_rows[(key, day)][column], got[column])
              for (key, day), got in sorted(registered.items()) for column in COMPARED
              if not same(saved_rows[(key, day)][column], got[column])]
    print(f"names: {keys} | rows scored: {len(registered)} | rows dropped by the lock: {dropped}")
    print(f"THE CHECK: with the registered correction, {len(registered) * len(COMPARED)} values; that differ from the saved panel: {len(differ)}")
    if differ:
        for item in differ[:20]:
            print("   DIFFERS", item)
        print("STOP: this script does not compute what Phase 0 computed. Nothing further is measured.")
        return 2

    fixed, k_fixed = scored(market_cap.phase0_correction_fixed)
    changed_rows = {pair for pair in fixed if any(not same(registered[pair][c], fixed[pair][c]) for c in COMPARED)}
    result = {"run": engine_pin.stamp(), "rows_dropped_by_the_lock": dropped, "names": keys,
              "the_check_values_that_differ_from_the_saved_panel": len(differ),
              "rows_whose_correction_factor_changes": sorted(
                  [{"key": key, "date": str(day), "k_registered": round(k_registered.get((key, day), 1.0), 4),
                    "k_fixed": round(k_fixed.get((key, day), 1.0), 4),
                    "valuation_registered": registered[(key, day)]["f_valuation_corrected"],
                    "valuation_fixed": fixed[(key, day)]["f_valuation_corrected"],
                    "score_registered": registered[(key, day)]["score_corrected"], "score_fixed": fixed[(key, day)]["score_corrected"]}
                   for key, day in changed_rows], key=lambda r: (r["key"], r["date"])),
              "indexes": {}}
    ok = True
    for index, frame in panels.items():
        replaced = frame.copy()
        n = members = 0
        for i, row in enumerate(replaced.to_dict("records")):
            pair = (row["key"], row["date"])
            if pair in changed_rows:
                n += 1
                members += bool(row["in_D"])
                for column in COMPARED:
                    replaced.at[i, column] = fixed[pair][column]
        saved_table, fixed_table = first.table(frame), first.table(replaced)
        reported = first.PHASE0_REPORTED[index]
        reproduces = index != "sp500" or (saved_table["composite"]["mean_ic"] == reported["mean"] and saved_table["composite"]["t"] == reported["t"])
        ok = ok and reproduces
        result["indexes"][index] = {"phase0_reported_baseline_composite": reported,
                                    "months": "all of Phase 0's" if index == "sp500" else "entered from 1 September 2021 (one month fewer than Phase 0's)",
                                    "rows_changed": n, "members_rows_changed": members, "saved_panel": saved_table,
                                    "with_the_fixed_split_scaling": fixed_table}
        print(f"\n{index}: rows changed {n} (members' {members})")
        for name in ("composite", *first.FACTORS):
            a, b = saved_table[name], fixed_table[name]
            print(f"   {name:13s} saved {a['mean_ic']:+.4f} (t {a['t']:.2f}, {a['months']} months) | fixed scaling {b['mean_ic']:+.4f} (t {b['t']:.2f})")
    result["the_saved_sp500_panel_reproduces_phase0"] = ok
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())
    if not ok:
        print("STOP: the saved S&P 500 panel does not give Phase 0's reported figure through this script.")
        return 2
    print(f"\nwrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
