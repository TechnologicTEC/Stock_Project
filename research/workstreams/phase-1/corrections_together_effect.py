"""Every registered correction TOGETHER on the 2021-26 baseline (the owner, 7 Dec
2026: "measure every registered correction together (corrected company
numbers, fixed split scaling, the split-list fix) on the 2021-26 baseline,
and report beside Phase 0's numbers without overwriting them. WS00-H2016
must list every correction it uses before it runs."). Written and committed
before it is run.

THE CORRECTIONS, each recorded under WS00-H2016 (registry ws-00.yaml):
  1. CORRECTED COMPANY NUMBERS (company_numbers_corrected): a month belongs
     to the company the key was then (research.lab.company_numbers
     .number_for), and an earlier company's filings are carried across a
     change of number where that is ruled (filings_for, facts_together: 13
     of 31 changes).
  2. FIXED SPLIT SCALING (split_scaling_fixed): a split a count already
     stands on is not applied again (research.lab.market_cap
     .phase0_correction_fixed).
  3. THE SPLIT-LIST FIX (split_lists_corrected): a factor that is not a
     split of the company's shares scales no share count
     (research.lab.split_lists.for_share_counts on Phase 0's own lists,
     which begin in November 2020). Its other half, the price series,
     touches no return and no momentum month from September 2021 on a
     factor under 1 (results/split_list_touch.json), so it is not in this
     measurement.

WHAT IT DOES, the same way as the two measurements of 5 Dec:
  a. Reads Phase 0's saved monthly panels. NOTHING IS WRITTEN BACK. The S&P
     400 panel's month entered on 2 August 2021 is dropped as the file is
     read (the lock).
  b. Finds the rows any correction could change: rows whose month's filings
     are another company's or carry an earlier company's; rows of the names
     the split-timing count found; rows of the names with a split-list fix.
  c. THE CHECK: scores those rows Phase 0's way (the number Phase 0 held,
     the registered correction, Phase 0's own lists) and compares every
     value with the saved row. Any difference: STOP.
  d. Scores them again with all three corrections.
  e. The baseline (WS00-F1) on the saved panel and with those rows
     replaced. The saved S&P 500 figure must come out as Phase 0 reported
     it, +0.0274 (t 1.80), or the script stops.

No return dated before 1 September 2021 is read and no score is computed for
an earlier date. No Phase 0 file is changed. WS00-H2016 is not touched.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/corrections_together_effect.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import earlier_numbers_baseline_effect as first  # noqa: E402  (starts on the scratch database; the shared pieces)

import json  # noqa: E402
from bisect import bisect_right  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from engine import price_history, screener  # noqa: E402
from engine.data_sources import edgar_fundamentals  # noqa: E402
from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, market_cap, paths, prices, results, split_lists  # noqa: E402
from research.lab0 import edgar_raw, guard, identity, manifest, past_prices, rebuild, sectors, splits  # noqa: E402
from research.lab0 import market_cap as phase0_cap  # noqa: E402

cover = first.cover
HERE = cover.HERE
OUT = HERE / "results" / "corrections_together_effect.json"
COMPARED, SAME = first.COMPARED, first.SAME


def same(a, b) -> bool:
    if a is None or (isinstance(a, float) and a != a):
        return b is None or (isinstance(b, float) and b != b)
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return b is not None and b == b and abs(float(a) - float(b)) <= 1e-9


def main() -> int:
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    carried = numbers.read_carried_on(HERE / "carried_on.csv")
    fixes = split_lists.read_fixes(prices.default_fixes())
    past = {row["key"]: row for row in cover.rows_of(HERE.parent / "ws-00" / "past_members.csv") if row["status"] == "ok"}
    profile_rows = manifest.read_rows(paths.must_exist(paths.raw("prod_snapshot", first.SNAPSHOT)), "api_cache.profile")
    timing = json.loads((HERE / "results" / "split_timing_count.json").read_text(encoding="utf-8"))
    timing_keys = {key for part in timing["a_phase0_panels_from_september_2021"].values() for key, _ in part["by_name"]}

    panels, dropped = {}, {}
    for index in cover.INDEXES:
        frame = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")))
        frame["date"], frame["entry"] = frame["date"].map(first.the_day), frame["entry"].map(first.the_day)
        dropped[index] = int((frame["entry"] < first.LOCK).sum())
        panels[index] = frame[frame["entry"] >= first.LOCK].reset_index(drop=True)

    # b. the rows any correction could change, and whose filings stand for each
    parts_of: dict[tuple, tuple] = {}
    why: dict[str, set] = {}
    saved_rows: dict[tuple, dict] = {}
    for frame in panels.values():
        for row in frame.to_dict("records"):
            key, day = row["key"], row["date"]
            held = today.get(key)
            if held is None:
                continue
            parts = tuple(numbers.filings_for(key, day, row["entry"], today, earlier, carried))
            reasons = set()
            if parts and parts != ((held, None),):
                reasons.add("company numbers" if parts[0][0] != held else "filings carried on")
            if key in timing_keys:
                reasons.add("split timing")
            if key in fixes:
                reasons.add("split lists")
            if reasons:
                parts_of[(key, day)] = parts or ((held, None),)
                why.setdefault(key, set()).update(reasons)
                saved_rows[(key, day)] = row
    keys = sorted(why)
    buckets = {key: next(r["sector_bucket"] for (k, _), r in saved_rows.items() if k == key) for key in keys}

    def facts_of(cik: str) -> dict:
        path = paths.raw("edgar", "companyfacts") / f"CIK{cik}.json.gz"
        if not path.is_file():
            path = paths.must_exist(paths.raw("edgar_phase1", "companyfacts") / f"CIK{cik}.json.gz")
        return edgar_raw.read_json(path)

    def pit_of(parts: tuple) -> dict:
        together = numbers.facts_together([(facts_of(cik), upto) for cik, upto in parts])
        return edgar_fundamentals._to_usd(edgar_fundamentals.pit_series_from_facts(together))

    inputs: dict[str, tuple] = {}

    def prices_and_profile(key: str) -> tuple:
        """(ticker, prices, profile) as Phase 0 had them (earlier_numbers_baseline_effect.py, name_data)."""
        if key not in inputs:
            if key in past:
                ticker = past[key]["ticker"]
                bars = past_prices.cached_bars(key, paths.raw("alpaca", "past_members"), lambda: (_ for _ in ()).throw(
                    RuntimeError(f"{key}: bars not on disk")))[0]
                index_path = paths.raw("edgar", "submissions") / f"CIK{past[key]['cik']}.submissions.json.gz"
                entry = edgar_raw.read_json(index_path) if index_path.is_file() else {}
                finnhub_path = paths.raw("finnhub", "past_members") / f"{past_prices.file_stem(key)}.json"
                finnhub = json.loads(finnhub_path.read_text(encoding="utf-8")) if finnhub_path.is_file() else {}
                sec_names = [entry.get("name") or "", past[key]["sec_title"], past[key]["log_name"]]
                if finnhub.get("sector") and identity.names_agree(finnhub.get("name") or "", sec_names):
                    profile = (screener.classify_sector_bucket(finnhub["sector"]), finnhub["sector"], finnhub["name"])
                else:
                    profile = (buckets[key], entry.get("sicDescription") or None,
                               entry.get("name") or past[key]["sec_title"] or past[key]["log_name"])
            else:
                ticker, bars = key, price_history.get_history_df(key, first.PRICES_FROM, first.PRICES_TO)
                profile = sectors.profile_inputs([key], profile_rows).get(key)
            if bars is None or bars.empty:
                raise RuntimeError(f"{key}: no prices in the scratch database or on disk")
            inputs[key] = (ticker, bars, profile)
        return inputs[key]

    lookback = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)

    def scored(corrected: bool) -> dict:
        """{(key, date): the panel's columns}: Phase 0's way, or with every correction."""
        out = {}
        groups: dict[tuple, list] = {}
        for (key, day), parts in parts_of.items():
            groups.setdefault((key, parts if corrected else ((today[key], None),)), []).append(day)
        for (key, parts), days_wanted in sorted(groups.items(), key=lambda item: (item[0][0], str(item[0][1]))):
            ticker, bars, profile = prices_and_profile(key)
            name = rebuild.NameData(key=key, ticker=ticker, pit=pit_of(parts), prices=bars, profile=profile)
            closes = first.raw_and_split(key)
            raw = closes[0] if closes else None
            events = splits.split_events(*closes) if closes else []
            if corrected and closes:
                events = split_lists.for_share_counts(events, fixes.get(key, []), list_begins=min(closes[0].index))
            correction = market_cap.phase0_correction_fixed if corrected else phase0_cap.correction
            bar_days = list(bars.index)
            factor_for = {}
            for p in days_wanted:
                i = bisect_right(bar_days, p)
                day = bar_days[i - 1] if i and bar_days[i - 1] >= p - lookback else None
                got = correction(
                    name.pit.get("shares", []), p, events,
                    raw_close=float(raw[day]) if day and raw is not None and day in raw.index and raw[day] == raw[day] else None,
                    engine_close=float(bars["close"].iloc[i - 1]) if day else None) if day else None
                if got and abs(got["k"] - 1.0) >= SAME:
                    factor_for[p] = got["k"]
            dates = sorted(days_wanted)
            engine_rows, _ = rebuild.score_dates({key: name}, dates)
            corrected_rows, _ = rebuild.score_dates(
                {key: name}, dates, adjust=lambda _key, as_of, m: phase0_cap.scale(m, factor_for.get(as_of, 1.0)))
            merged = rebuild.to_frame(engine_rows).merge(
                rebuild.to_frame(corrected_rows)[["key", "date", "score", "f_valuation"]].rename(
                    columns={"score": "score_corrected", "f_valuation": "f_valuation_corrected"}), on=["key", "date"], how="left")
            for row in merged.to_dict("records"):
                row["k"] = factor_for.get(row["date"], 1.0)
                out[(key, row["date"])] = {c: row[c] for c in COMPARED}
        return out

    as_phase0 = scored(corrected=False)
    differ = [(key, str(day), column, saved_rows[(key, day)][column], got[column])
              for (key, day), got in sorted(as_phase0.items()) for column in COMPARED
              if not same(saved_rows[(key, day)][column], got[column])]
    print(f"names: {len(keys)} | rows scored: {len(as_phase0)} | rows dropped by the lock: {dropped} | by reason: "
          f"{dict(Counter(reason for found in why.values() for reason in found))}")
    print(f"THE CHECK: scored Phase 0's way, {len(as_phase0) * len(COMPARED)} values; that differ from the saved panel: {len(differ)}")
    if differ:
        for item in differ[:25]:
            print("   DIFFERS", item)
        print("STOP: this script does not compute what Phase 0 computed. Nothing further is measured.")
        guard.assert_scratch(paths.scratch_db())
        return 2

    together = scored(corrected=True)
    changed = {pair for pair in together if any(not same(as_phase0[pair][c], together[pair][c]) for c in COMPARED)}
    result = {"run": engine_pin.stamp(), "rows_dropped_by_the_lock": dropped,
              "corrections": ["corrected company numbers, with the filings carried on where ruled", "fixed split scaling",
                              "the split-list fix (share-count scaling) on Phase 0's own lists"],
              "names_looked_at": {key: sorted(found) for key, found in sorted(why.items())},
              "rows_scored": len(as_phase0), "the_check_values_that_differ_from_the_saved_panel": len(differ),
              "rows_that_change": len(changed), "rows_that_change_by_name": Counter(key for key, _ in changed).most_common(),
              "indexes": {}}
    ok = True
    for index, frame in panels.items():
        replaced = frame.copy()
        tally = Counter()
        for i, row in enumerate(replaced.to_dict("records")):
            pair = (row["key"], row["date"])
            if pair in changed:
                tally["rows"] += 1
                tally["members_rows"] += bool(row["in_D"])
                tally["composite_changed"] += not same(row["score_corrected"], together[pair]["score_corrected"])
                for factor, column in (("valuation", "f_valuation_corrected"), ("growth", "f_growth"), ("profitability", "f_profitability")):
                    tally[f"gained_{factor}"] += pd.isna(row[column]) and not pd.isna(together[pair][column])
                for column in COMPARED:
                    replaced.at[i, column] = together[pair][column]
        saved_table, new_table = first.table(frame), first.table(replaced)
        reported = first.PHASE0_REPORTED[index]
        reproduces = index != "sp500" or (saved_table["composite"]["mean_ic"] == reported["mean"] and saved_table["composite"]["t"] == reported["t"])
        ok = ok and reproduces
        result["indexes"][index] = {"phase0_reported_baseline_composite": reported,
                                    "months": "all of Phase 0's" if index == "sp500" else "entered from 1 September 2021 (one month fewer than Phase 0's)",
                                    "rows_changed": dict(tally), "saved_panel": saved_table, "with_every_correction": new_table}
        print(f"\n{index}: rows changed {dict(tally)}")
        for name in ("composite", *first.FACTORS):
            a, b = saved_table[name], new_table[name]
            print(f"   {name:13s} saved {a['mean_ic']:+.4f} (t {a['t']:.2f}, {a['months']} months) | every correction {b['mean_ic']:+.4f} (t {b['t']:.2f}) | bar {a['t_bar']:.2f}")
        print(f"   name-dates in the baseline: saved {saved_table['name_dates']}, corrected {new_table['name_dates']} | Phase 0 reported "
              f"{reported['mean']:+.4f} (t {reported['t']:.2f})")
    result["the_saved_sp500_panel_reproduces_phase0"] = ok
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())
    if not ok:
        print("STOP: the saved S&P 500 panel does not give Phase 0's reported figure through this script.")
        return 2
    print(f"\nrows that change, by name: {result['rows_that_change_by_name'][:30]}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
