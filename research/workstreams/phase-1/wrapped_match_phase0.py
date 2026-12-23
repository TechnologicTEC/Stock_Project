"""Do the wrapped factors give Phase 0's saved panels, point for point? (Plan
task 2.14: "wrapped factors equal lab0/rebuild point for point"; the build
plan's step 2, with the owner's change of 7 Dec 2026: "Step 2's point-for-point
check runs on Phase 0's own inputs (its split lists and fixes), as the
corrections-together check did. The corrected inputs are a second, named
run; its differences must be exactly the 318 and 233 rows already
measured.") Written and committed before it is run.

WHAT IS CHECKED. Every row of Phase 0's two monthly panels
(research/data/panels/phase0/panel_M_<index>.parquet) entered on or after 1
September 2021 is scored again through the lab: the loader
(research.lab.loader.Phase0) hands over each name month by month, cut off at
the day the month is scored on, and research.lab.features.existing.score_names
scores it with the engine's own functions.

RUN 1, "PHASE 0'S OWN INPUTS". The prices Phase 0 scored on (the scratch
database's bars for a current name; its saved bars for a past member), the
company number Phase 0 held with the facts file Phase 0 had, Phase 0's own
split list as it stands, the sector profile built as Phase 0 built it, and the
registered market-cap correction (research.lab0.market_cap.correction). Nine
values a row are compared with the saved row: the status, the two composite
scores, the correction factor k, and the five factor columns (valuation as
the engine has it and corrected, growth, profitability, momentum). Two values
are the same when both are blank, or both are the same text, or they differ
by no more than 1e-9.
  PASS: no value differs on any row of either panel, and every saved row was
  scored. ANYTHING ELSE: STOP. Run 2 is not made.

RUN 2, "CORRECTED INPUTS". The same rows with the three corrections recorded
under WS00-H2016: the corrected company numbers with the filings carried on
where ruled; the split-list fix on Phase 0's own lists; the fixed split
scaling. Its differences from the saved panel must be EXACTLY what the
corrections-together check measured (results/corrections_together_effect
.json), read as all of:
  - 318 rows of the S&P 500 panel and 233 of the S&P 400 panel differ, no
    more and no fewer;
  - the tally of differing (name, month) pairs by name is that file's;
  - the baseline (WS00-F1) on the panels with those rows replaced is that
    file's: S&P 500 +0.0268 (t 1.78) on 60 months, S&P 400 +0.0207 (t 1.53)
    on 59.
  ANYTHING ELSE: STOP.

THE LOCK. The S&P 400 panel's month entered on 2 August 2021 is dropped as
the file is read. No score is computed for a date before September 2021 and
no return dated before then is read. The returns used for the baseline are
the saved ones. NOTHING IS WRITTEN BACK to a Phase 0 file. WS00-H2016 is not
touched.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/wrapped_match_phase0.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import earlier_numbers_baseline_effect as first  # noqa: E402  (starts on the scratch database; Phase 0's shared pieces)

import json  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402

import pandas as pd  # noqa: E402

from engine import price_history, screener, universe  # noqa: E402
from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, loader, paths, prices, results, split_lists  # noqa: E402
from research.lab.features import existing  # noqa: E402
from research.lab0 import edgar_raw, guard, identity, manifest, past_prices, sectors  # noqa: E402

cover = first.cover
HERE = cover.HERE
OUT = HERE / "results" / "wrapped_match_phase0.json"
MEASURED = HERE / "results" / "corrections_together_effect.json"
COMPARED = first.COMPARED
EXPECTED_ROWS = {"sp500": 318, "sp400": 233}
EXPECTED_BASELINE = {"sp500": {"mean_ic": 0.0268, "t": 1.78, "months": 60}, "sp400": {"mean_ic": 0.0207, "t": 1.53, "months": 59}}


def same(a, b) -> bool:
    if a is None or (isinstance(a, float) and a != a):
        return b is None or (isinstance(b, float) and b != b)
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return b is not None and b == b and abs(float(a) - float(b)) <= 1e-9


def main() -> int:
    started = time.time()
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    carried = numbers.read_carried_on(HERE / "carried_on.csv")
    fixes = split_lists.read_fixes(prices.default_fixes())
    past = {row["key"]: row for row in cover.rows_of(HERE.parent / "ws-00" / "past_members.csv") if row["status"] == "ok"}
    profile_rows = manifest.read_rows(paths.must_exist(paths.raw("prod_snapshot", first.SNAPSHOT)), "api_cache.profile")
    submissions = paths.raw("edgar", "submissions")

    def filing_index(cik: str) -> dict:
        path = submissions / f"CIK{cik}.submissions.json.gz"
        return edgar_raw.read_json(path) if path.is_file() else {}

    # Phase 0's sector for a past member with no usable Finnhub profile: the bucket most common among
    # today's names with the same SEC industry code (ws-00/survivorship_stage34.past_specs).
    todays = sorted(set(universe.tickers("sp500")) | set(universe.tickers("sp400")))
    live = edgar_raw.ticker_map(json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8")))
    todays_profiles = sectors.profile_inputs(todays, profile_rows)
    known = [(str(filing_index(live[t]).get("sic") or ""), todays_profiles[t][0]) for t in todays if t in live and t in todays_profiles]
    known = [(sic, bucket) for sic, bucket in known if sic]
    profiles: dict[str, tuple | None] = {}

    def profile_of(key: str, _cik) -> tuple | None:
        if key not in profiles:
            if key in past:
                row = past[key]
                entry = filing_index(row["cik"])
                finnhub_path = paths.raw("finnhub", "past_members") / f"{past_prices.file_stem(key)}.json"
                finnhub = json.loads(finnhub_path.read_text(encoding="utf-8")) if finnhub_path.is_file() else {}
                sec_names = [entry.get("name") or "", row["sec_title"], row["log_name"]]
                if finnhub.get("sector") and identity.names_agree(finnhub.get("name") or "", sec_names):
                    profiles[key] = (screener.classify_sector_bucket(finnhub["sector"]), finnhub["sector"], finnhub["name"])
                else:
                    bucket, _ = sectors.bucket_for_sic(entry.get("sic"), known)
                    profiles[key] = (bucket or screener.DEFAULT_SECTOR_BUCKET, entry.get("sicDescription") or None,
                                     entry.get("name") or row["sec_title"] or row["log_name"])
            else:
                profiles[key] = todays_profiles.get(key) or sectors.profile_inputs([key], profile_rows).get(key)
        return profiles[key]

    def bars_of(key: str):
        if key in past:
            return past_prices.cached_bars(key, paths.raw("alpaca", "past_members"), lambda: (_ for _ in ()).throw(
                RuntimeError(f"{key}: bars not on disk")))[0]
        return price_history.get_history_df(key, first.PRICES_FROM, first.PRICES_TO)

    def facts_of(folders):
        def read(cik: str) -> dict | None:
            for folder in folders:
                path = paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz"
                if path.is_file():
                    return edgar_raw.read_json(path)
            return None
        return read

    def ticker_of(key: str) -> str:
        return past[key]["ticker"] if key in past else key

    panels, dropped = {}, {}
    for index in cover.INDEXES:
        frame = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")))
        frame["date"], frame["entry"] = frame["date"].map(first.the_day), frame["entry"].map(first.the_day)
        dropped[index] = int((frame["entry"] < first.LOCK).sum())
        panels[index] = frame[frame["entry"] >= first.LOCK].reset_index(drop=True)      # the lock: nothing earlier is kept
    wanted: dict = {}                                                                   # as-of day -> (entry, keys)
    for frame in panels.values():
        for day, entry, key in zip(frame["date"], frame["entry"], frame["key"]):
            slot = wanted.setdefault(day, [entry, set()])
            if slot[0] != entry:
                print(f"STOP: the two panels enter the month scored on {day} on different days")
                return 2
            slot[1].add(key)
    print(f"rows: {({index: len(frame) for index, frame in panels.items()})} | dropped by the lock: {dropped} | months {len(wanted)} | "
          f"names {len({key for _, keys in wanted.values() for key in keys})}", flush=True)

    def run(corrected: bool) -> tuple[dict, list]:
        """{(key, as-of day): the nine values} through the loader and the wrapped scoring, and the keys left out."""
        source = loader.Phase0(corrected=corrected, today=today, earlier=earlier, carried=carried, fixes=fixes,
                               facts_of=facts_of(("edgar", "edgar_phase1") if corrected else ("edgar",)), bars_of=bars_of,
                               raw_and_split_of=first.raw_and_split, profile_of=profile_of, ticker_of=ticker_of)
        out, left_out = {}, []
        for n, day in enumerate(sorted(wanted), start=1):
            entry, keys = wanted[day]
            handed = {key: source.name(key, day, entry) for key in sorted(keys)}
            table = existing.score_names(handed, day, market_cap="phase0 fixed" if corrected else "phase0", left_out=left_out)
            for row in table.to_dict("records"):
                out[(row["key"], day)] = {column: row[column] for column in COMPARED}
            if n % 10 == 0 or n == len(wanted):
                print(f"   {'corrected inputs' if corrected else 'Phase 0 inputs'}: {n} of {len(wanted)} months, "
                      f"{(time.time() - started) / 60:.1f} min", flush=True)
        return out, sorted(set(left_out))

    def against_saved(scored: dict) -> tuple[dict, dict, dict]:
        """({index: the differing rows}, {index: saved rows with no scored row}, {index: values that differ})."""
        rows, missing, values = {}, {}, {}
        for index, frame in panels.items():
            rows[index], missing[index], values[index] = [], [], 0
            for saved in frame.to_dict("records"):
                pair = (saved["key"], saved["date"])
                if pair not in scored:
                    missing[index].append(pair)
                    continue
                differing = [column for column in COMPARED if not same(saved[column], scored[pair][column])]
                if differing:
                    rows[index].append((pair, differing))
                    values[index] += len(differing)
        return rows, missing, values

    result = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
              "rows": {index: int(len(frame)) for index, frame in panels.items()}, "rows_dropped_by_the_lock": dropped,
              "values_compared_a_row": list(COMPARED)}

    plain, left_out = run(corrected=False)
    rows, missing, values = against_saved(plain)
    one_passes = not any(rows.values()) and not any(missing.values())
    result["run_1_phase0_inputs"] = {
        "rows_scored": len(plain), "names_left_out_for_want_of_a_profile": left_out,
        "rows_that_differ": {index: len(found) for index, found in rows.items()}, "values_that_differ": values,
        "saved_rows_not_scored": {index: len(found) for index, found in missing.items()},
        "first_differences": {index: [{"key": pair[0], "date": str(pair[1]), "columns": columns,
                                       "saved": {c: panels[index][(panels[index]["key"] == pair[0]) & (panels[index]["date"] == pair[1])].iloc[0][c] for c in columns},
                                       "scored": {c: plain[pair][c] for c in columns}} for pair, columns in found[:40]]
                              for index, found in rows.items()},
        "first_saved_rows_not_scored": {index: [(key, str(day)) for key, day in found[:40]] for index, found in missing.items()},
        "by_name": Counter(pair[0] for found in rows.values() for pair, _ in found).most_common(60),
        "passes": one_passes}
    print(f"RUN 1, PHASE 0'S OWN INPUTS: rows that differ {result['run_1_phase0_inputs']['rows_that_differ']}, values "
          f"{values}, saved rows not scored {result['run_1_phase0_inputs']['saved_rows_not_scored']} -> "
          f"{'PASSES' if one_passes else 'DOES NOT PASS'}", flush=True)
    if not one_passes:
        result["run_2_corrected_inputs"] = "not made: run 1 did not pass"
        result["passes"] = False
        results.write_new(OUT, result, default=str)
        guard.assert_scratch(paths.scratch_db())
        for index, found in rows.items():
            for pair, columns in found[:15]:
                print(f"   DIFFERS {index} {pair[0]} {pair[1]} {columns}")
        print("STOP: the wrapped factors do not give Phase 0's saved rows from Phase 0's own inputs.")
        return 2

    together, left_out_2 = run(corrected=True)
    rows, missing, values = against_saved(together)
    measured = json.loads(MEASURED.read_text(encoding="utf-8"))
    tally = Counter(pair[0] for pair in {pair for found in rows.values() for pair, _ in found})
    tally_matches = dict(tally) == {key: n for key, n in measured["rows_that_change_by_name"]}
    counts = {index: len(found) for index, found in rows.items()}
    baseline, baseline_matches = {}, True
    for index, frame in panels.items():
        replaced = frame.copy()
        changed = {pair for pair, _ in rows[index]}
        for i, row in enumerate(replaced.to_dict("records")):
            pair = (row["key"], row["date"])
            if pair in changed:
                for column in COMPARED:
                    replaced.at[i, column] = together[pair][column]
        table = first.table(replaced)
        baseline[index] = table
        want = EXPECTED_BASELINE[index]
        baseline_matches = baseline_matches and all(table["composite"][part] == want[part] for part in want)
    two_passes = counts == EXPECTED_ROWS and tally_matches and baseline_matches and not any(missing.values())
    result["run_2_corrected_inputs"] = {
        "rows_scored": len(together), "names_left_out_for_want_of_a_profile": left_out_2,
        "rows_that_differ_from_the_saved_panel": counts, "expected": EXPECTED_ROWS, "values_that_differ": values,
        "saved_rows_not_scored": {index: len(found) for index, found in missing.items()},
        "by_name": tally.most_common(), "the_tally_by_name_is_the_one_measured": tally_matches,
        "names_only_here": sorted(set(tally) - {key for key, _ in measured["rows_that_change_by_name"]}),
        "names_only_in_the_measurement": sorted({key for key, _ in measured["rows_that_change_by_name"]} - set(tally)),
        "baseline_with_the_rows_replaced": baseline, "expected_baseline_composite": EXPECTED_BASELINE,
        "the_baseline_is_the_one_measured": baseline_matches, "passes": two_passes}
    result["passes"] = one_passes and two_passes
    result["minutes"] = round((time.time() - started) / 60, 1)
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"RUN 2, CORRECTED INPUTS: rows that differ from the saved panel {counts} (expected {EXPECTED_ROWS}) | the tally by name is the "
          f"one measured: {tally_matches} | baseline " + "; ".join(
              f"{index} {baseline[index]['composite']['mean_ic']:+.4f} (t {baseline[index]['composite']['t']:.2f}, "
              f"{baseline[index]['composite']['months']} months)" for index in baseline)
          + f" -> {'PASSES' if two_passes else 'DOES NOT PASS'}")
    print(f"wrote {OUT.name} | {result['minutes']} min")
    return 0 if result["passes"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
