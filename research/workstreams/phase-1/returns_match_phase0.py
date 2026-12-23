"""Does the lab's returns door give Phase 0's total returns on Phase 0's dates?
(plan task 2.13: "Matches lab0/returns on Phase 0's dates".)

Phase 0 saved, for every name and month of its monthly grid, the total return
over 21, 63, 126 and 252 trading days (research/data/panels/phase0/
panel_M_<index>.parquet, built by ws-00/build_return_panel.py from Phase 0's
own price pull). Here every one of those rows is asked of the lab's door
(research.lab.returns.forward_return) on the lab's own price files
(research.lab.prices), and the two numbers are compared.

NO RETURN DATED BEFORE 1 SEPTEMBER 2021 IS COMPUTED. Phase 0's S&P 400 grid has
one month entered on 2 August 2021. Its rows are counted and left out: the
door is asked with the purpose "existing_score", which the lock refuses for
that day, and this script does not ask.

THE RULE, written before the comparison was run:
  - Two returns are THE SAME when they differ by no more than 0.01 percentage
    points. The two price pulls are separate answers made two days apart, so
    the last decimal of an adjusted close can differ.
  - A PLAIN name is one whose bars the lab did not rule on: no row in
    series_rulings.csv, no row in price_pieces.csv, and one stretch (no gap
    of more than 30 days). For a plain name the lab reads the same kind of
    file Phase 0 read, so its returns must be the same.
  - PASS: for plain names, every pair of returns is the same, and wherever one
    side has a return the other has one too.
  - Names that are not plain are expected to differ where a ruling, a piece or
    the gap rule changed their bars. They are counted and listed by name with
    the reason; they do not decide the result.
  - If it does not pass: STOP and bring the owner what differs.

THE FIRST RUN DID NOT PASS (4 Dec 2026, 9:10pm NZ; kept as
results/returns_match_phase0_run1.json). The owner's rulings on what it found,
made before this second run and applied here:
  1. The 238 names with no price file were pulled (pull_prices_2016.py
     --later).
  2. THE WIDER TOLERANCE. A name may differ by up to 0.1 percentage points,
     instead of 0.01, ONLY where both hold: Alpaca's own corporate actions
     show a cash dividend that went ex between Phase 0's pull and the lab's
     pull of that name (results/dividends_between_pulls.json), and the two
     pulls' adjusted closes of the last shared day are not equal (the series
     did move to another base). Any other name is held to 0.01. A name whose
     base moved with NO such dividend is listed by name.
  3. The calendar ends at the last complete month the price files cover,
     worked out from the files (research.lab.calendar.covered).
  The pass rule is otherwise unchanged. If it fails again: STOP.

THE SECOND RUN DID NOT PASS EITHER (9:38pm NZ; kept as
results/returns_match_phase0_run2.json): six rows of two low-priced names
(ONB, MLI) were over the 0.1. THE RULE FOR THIS THIRD RUN is the owner's and is in
the registry, written before the run: research/registry/phase-1.yaml, P1-C1,
`rule_for_run_3`. In short: point 2 above is replaced. A name with a confirmed
dividend between the pulls and a moved base is judged on its SERIES, not its
returns: the constant between the two pulls must be the factor its dividend
implies (within 0.0005; results/closes_before_ex_dates.json), and every shared
day's adjusted close must be that constant times Phase 0's within 1.5 cents
(research.lab.series.on_another_base). If anything fails: STOP.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/returns_match_phase0.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from datetime import date  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, locks, prices, returns, series  # noqa: E402
from research.lab0 import past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "returns_match_phase0.json"
DIVIDENDS = HERE / "results" / "dividends_between_pulls.json"
FACTORS = HERE / "results" / "closes_before_ex_dates.json"
SAME = 0.01                      # percentage points
FACTOR_WITHIN = 0.0005           # registry phase-1.yaml, P1-C1, rule for run 3 (a)
CLOSE_WITHIN = 0.015             # the same rule, (b): 1.5 cents
PURPOSE = "existing_score"


def two_pulls(key: str) -> tuple[dict, dict] | None:
    """({day: the lab's fully adjusted close}, {day: Phase 0's}) for one name,
    or None when one of the two files is not there."""
    stem = past_prices.file_stem(key)
    old_path, new_path = paths.raw("alpaca", "all_adjusted") / f"{stem}.json", paths.raw("alpaca", "phase1_2016", "all") / f"{stem}.json"
    if not old_path.is_file() or not new_path.is_file():
        return None
    old = {row[0]: row[1] for row in json.loads(old_path.read_text(encoding="utf-8"))["rows"]}
    new = {row[0]: row[1] for row in json.loads(new_path.read_text(encoding="utf-8"))["rows"]}
    return new, old


def base_moved(new: dict, old: dict) -> bool | None:
    """True when the two pulls' fully adjusted closes of the last day they
    share are not equal: the series sits on another base in the two pulls.
    None when they share no day. One day, two files."""
    shared = set(old) & set(new)
    if not shared:
        return None
    day = max(shared)
    return old[day] != new[day]


def trading_days() -> list[date]:
    path = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))
    return sorted(date.fromisoformat(json.loads(line)["date"])
                  for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def main() -> int:
    files = prices.default_files()
    market = trading_days()
    last_price_day = prices.last_price_day(files)
    days = calendar.covered(market, last_price_day=last_price_day)
    with_dividend = set(json.loads(DIVIDENDS.read_text(encoding="utf-8"))["names"])
    implied = {key: got["implied_factor"]
               for key, got in json.loads(FACTORS.read_text(encoding="utf-8"))["by_name"].items()}
    tolerance: dict[str, float] = {}
    on_series: dict[str, dict] = {}      # name -> its series check, and its largest return difference over all rows
    moved_without: list[str] = []
    ruled ={row["key"] for row in prices._rows(files.rulings)} | {row["key"] for row in prices._rows(files.pieces)}
    names: dict[str, list] = {}
    load_errors: dict[str, str] = {}

    def stretches(key: str) -> list:
        if key not in names:
            try:
                names[key] = prices.stretches_for(key, files)
            except (ValueError, FileNotFoundError) as exc:
                load_errors[key] = f"{type(exc).__name__}: {str(exc)[:160]}"
                names[key] = []
        return names[key]

    out = {"run": engine_pin.stamp(),
           "rule": {"registered": "research/registry/phase-1.yaml, P1-C1, rule_for_run_3",
                    "same_within_percentage_points": SAME,
                    "series_check_for_a_confirmed_dividend_and_a_moved_base": {
                        "constant_within_of_the_dividends_factor": FACTOR_WITHIN, "every_shared_day_within": CLOSE_WITHIN},
                    "purpose": PURPOSE},
           "market_days": [market[0].isoformat(), market[-1].isoformat()],
           "last_day_the_price_files_cover": last_price_day.isoformat(),
           "calendar": [days[0].isoformat(), days[-1].isoformat()], "by_index": {}}
    passed = True
    for index in ("sp500", "sp400"):
        panel = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")))
        locked = panel["entry"] < locks.LOCK_DATE
        report = {"rows": int(len(panel)), "rows_left_out_by_the_lock": int(locked.sum()),
                  "months_left_out_by_the_lock": sorted({d.isoformat() for d in panel.loc[locked, "entry"]}),
                  "by_horizon": {}}
        panel = panel[~locked]
        why_not_plain = {}
        for key in sorted(set(panel["key"])):
            got = stretches(key)
            if key in load_errors:
                why_not_plain[key] = "the lab could not load it: " + load_errors[key]
            elif not got:
                why_not_plain[key] = "no price file in the lab"
            elif key in ruled:
                why_not_plain[key] = "a ruling or pieces"
            elif len(got) > 1:
                why_not_plain[key] = f"{len(got)} stretches (a gap of more than 30 days)"
        for key in sorted(set(panel["key"]) - set(why_not_plain) - set(tolerance)):
            pulls = two_pulls(key)
            moved = base_moved(*pulls) if pulls else None
            tolerance[key] = SAME
            if moved and key in with_dividend:
                # Rule (2): judged on the series, not on its returns.
                check = series.on_another_base(pulls[0], pulls[1], expected_factor=implied[key],
                                               factor_tolerance=FACTOR_WITHIN, close_tolerance=CLOSE_WITHIN)
                on_series[key] = {**{k: (round(v, 6) if isinstance(v, float) else v) for k, v in check.items()},
                                  "largest_return_difference": 0.0}
                if check["passes"]:
                    tolerance[key] = float("inf")       # its return differences are reported, not judged
                else:
                    passed = False                      # and its rows stay held to 0.01, so they are listed too
            elif moved:
                moved_without.append(key)
        report["names"] = int(panel["key"].nunique())
        report["names_not_plain"] = len(why_not_plain)
        for horizon in returns.HORIZONS:
            counts = {"plain": {"both_none": 0, "same": 0, "differ": 0, "only_phase0": 0, "only_lab": 0},
                      "not_plain": {"both_none": 0, "same": 0, "differ": 0, "only_phase0": 0, "only_lab": 0}}
            worst, differing, only_wider = 0.0, {}, 0
            for key, entry, old in zip(panel["key"], panel["entry"], panel[f"fwd_{horizon}d_total"]):
                got = returns.forward_return(stretches(key), entry, horizon, days, universe=index, purpose=PURPOSE)
                new = got["return_pct"]
                old = None if pd.isna(old) else float(old)
                kind = "not_plain" if key in why_not_plain else "plain"
                if old is None and new is None:
                    what = "both_none"
                elif old is None:
                    what = "only_lab"
                elif new is None:
                    what = "only_phase0"
                elif abs(new - old) <= tolerance.get(key, SAME):
                    what = "same"
                    if abs(new - old) > SAME:
                        only_wider += 1
                else:
                    what = "differ"
                if key in on_series and old is not None and new is not None:
                    on_series[key]["largest_return_difference"] = round(
                        max(on_series[key]["largest_return_difference"], abs(new - old)), 4)
                counts[kind][what] += 1
                if what in ("differ", "only_phase0", "only_lab"):
                    entry_ = differing.setdefault(key, {"plain": kind == "plain", "why_not_plain": why_not_plain.get(key),
                                                        "differ": 0, "only_phase0": 0, "only_lab": 0,
                                                        "largest_difference": 0.0, "first_entry": entry.isoformat(),
                                                        "lab_says": got["why"]})
                    entry_[what] += 1
                    if what == "differ":
                        entry_["largest_difference"] = round(max(entry_["largest_difference"], abs(new - old)), 4)
                        if kind == "plain":
                            worst = max(worst, abs(new - old))
            plain_ok = not (counts["plain"]["differ"] or counts["plain"]["only_phase0"] or counts["plain"]["only_lab"])
            passed = passed and plain_ok
            report["by_horizon"][str(horizon)] = {
                "counts": counts, "plain_names_pass": plain_ok, "largest_difference_plain": round(worst, 4),
                "rows_over_0_01_of_names_judged_on_their_series": only_wider,
                "names_that_differ": dict(sorted(differing.items()))}
            print(f"{index} {horizon:3d}d | plain: {counts['plain']} | not plain: {counts['not_plain']} | "
                  f"plain names pass: {plain_ok}", flush=True)
        report["why_not_plain"] = why_not_plain
        out["by_index"][index] = report
        print(f"{index}: {report['rows']} rows, {report['rows_left_out_by_the_lock']} left out by the lock "
              f"{report['months_left_out_by_the_lock']}; {report['names']} names, {report['names_not_plain']} not plain")
    out["load_errors"] = load_errors
    out["names_judged_on_their_series"] = dict(sorted(on_series.items()))
    out["names_whose_series_check_failed"] = sorted(key for key, got in on_series.items() if not got["passes"])
    out["names_whose_base_moved_with_no_confirmed_dividend"] = sorted(moved_without)
    out["passes"] = passed
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    for index, report in out["by_index"].items():
        for horizon, got in report["by_horizon"].items():
            plain = {k: v for k, v in got["names_that_differ"].items() if v["plain"]}
            other = {k: v for k, v in got["names_that_differ"].items() if not v["plain"]}
            if plain:
                print(f"\n{index} {horizon}d PLAIN names that differ ({len(plain)}):")
                for key, v in sorted(plain.items(), key=lambda item: -item[1]["largest_difference"])[:25]:
                    print(f"   {key:16s} differ {v['differ']} (largest {v['largest_difference']}), only Phase 0 "
                          f"{v['only_phase0']}, only lab {v['only_lab']}; first {v['first_entry']}; lab says {v['lab_says']!r}")
            if other:
                print(f"{index} {horizon}d names not plain that differ ({len(other)}): "
                      + "; ".join(f"{k} [{v['why_not_plain']}] differ {v['differ']}, only Phase 0 {v['only_phase0']}, "
                                  f"only lab {v['only_lab']}" for k, v in sorted(other.items())))
    print(f"\ncalendar: the market's days run to {market[-1]}, the price files to {last_price_day}, so the calendar ends {days[-1]}")
    print(f"names judged on their series ({len(on_series)}; a confirmed dividend between the pulls and a moved base):")
    for key, got in sorted(on_series.items()):
        print(f"   {key:6s} constant {got['constant']:.6f}, the dividend's factor {got['expected_factor']:.6f} "
              f"(within {FACTOR_WITHIN}: {got['constant_matches']}) | {got['shared_days']} shared days, largest gap "
              f"{got['largest_gap'] * 100:.2f} cents on {got['day_of_largest_gap']}, days over {CLOSE_WITHIN * 100:.1f} cents: "
              f"{got['days_over']} | passes: {got['passes']} | largest return difference {got['largest_return_difference']}")
    print(f"names whose base moved with NO confirmed dividend ({len(moved_without)}), held to {SAME}: {sorted(moved_without)}")
    print(f"load errors: {load_errors}")
    print(f"THE LAB'S RETURNS MATCH PHASE 0'S FOR PLAIN NAMES: {passed}")
    print(f"wrote {OUT}")
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
