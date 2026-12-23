"""What the fix of the dividends listed twice does to the 2021-26 baseline, and
what DELL's move to the engine's factor does to it. (the owner, 8 Dec 2026, that
night: "then run the level check again and measure the 2021-26 baseline
beside Phase 0's numbers"; and "Measure DELL's effect on the 2021-26
baseline.") Written and committed before it is run.

THE BASELINE is WS00-F1's, from Phase 0's saved monthly panels as the earlier
measurements read them (earlier_numbers_baseline_effect.table: the
four-factor composite on true members, the corrected market cap, total
return, 21 trading days). The S&P 400 month entered on 2 August 2021 is
dropped as the file is read: the lock. ONLY ROWS ENTERED FROM 1 SEPTEMBER
2021 EXIST HERE. The table of the saved panel must be the one on file
(results/corrections_together_effect.json), or nothing is measured.

THE DIVIDEND FIX. For every true member's row whose hold of 21 trading days
contains an ex-day of its key that the table dividends_listed_twice.csv rules
"take out once" (the entry day before the ex-day, the ex-day on or before the
hold's last day, by the lab's calendar), the 21-day return is read from the
lab's returns door twice, WITHOUT the table and WITH it (purpose
"existing_score"). The row's saved return is then replaced by the door's
return with the fix, as the cuts' measurement of 7 Dec replaced a return. The
saved return, the door's two returns and the figure the fix divides by are
kept for every such row. A row whose saved return is more than 0.05 points
from the door's return without the fix is LISTED (the two come from two
pulls of the adjusted series).

DELL. The row of the table of fixes for 2 November 2021 took the engine's
factor that night. Counted in the panels themselves: the rows of the key
DELL, those whose 21-day hold contains the day, and those scored within the
engine's momentum look-back after it. The count from days
(results/as_is_moves_count_night.json) says none: DELL was in neither index
until September 2024. If there is a row, its return is read from the door on
the table as it stands and on the table with DELL's row left "as is".

GIVEN, side by side: the saved panel (Phase 0's own numbers) and the saved
panel with the fix. NOT GIVEN: the panel with every correction and cut (7
Dec: +0.0268 and +0.0207); its rows are not saved, and the fix changes only
the returns listed here.

Returns are read only for months entered from 1 September 2021. No call: the
whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/dividend_fix_baseline_effect.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import earlier_numbers_baseline_effect as first  # noqa: E402  (starts on the scratch database; the baseline's own table)

import dataclasses  # noqa: E402
import json  # noqa: E402
import tempfile  # noqa: E402
from bisect import bisect_left  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from engine import screener  # noqa: E402
from research.lab import calendar, double_dividends, engine_pin, paths, prices, pull, results, returns  # noqa: E402
from research.lab0 import guard  # noqa: E402

cover = first.cover
HERE = cover.HERE
OUT = HERE / "results" / "dividend_fix_baseline_effect.json"
ON_FILE = HERE / "results" / "corrections_together_effect.json"
HOLD = 21
LISTED_BEYOND = 0.05
DELL_DAY = date(2021, 11, 2)


def main() -> int:
    files = prices.default_files()
    without = dataclasses.replace(files, dividends_twice=None)
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    days = calendar.covered(all_days, last_price_day=prices.last_price_day(files))

    panels = {}
    for index in cover.INDEXES:
        frame = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")))
        frame["date"], frame["entry"] = frame["date"].map(first.the_day), frame["entry"].map(first.the_day)
        panels[index] = frame[frame["entry"] >= first.LOCK].reset_index(drop=True)          # the lock: nothing earlier is kept
    on_file = json.loads(ON_FILE.read_text(encoding="utf-8"))
    saved_tables = {index: first.table(panels[index]) for index in cover.INDEXES}
    if any(saved_tables[index] != on_file["indexes"][index]["saved_panel"] for index in cover.INDEXES):
        print("STOP: the table of the saved panel is not the one on file. Nothing is measured.")
        return 2

    fixed = {key: [row for row in rows if row["fix"]] for key, rows in double_dividends.read_table(files.dividends_twice).items()}
    stretches: dict[tuple, list] = {}

    def door(key: str, use) -> list:
        if (key, use) not in stretches:
            stretches[(key, use)] = prices.stretches_for(key, use)
        return stretches[(key, use)]

    rows_out, replaced, not_on_the_calendar = [], {}, 0
    for index, frame in panels.items():
        changed = frame.copy()
        for i, row in enumerate(frame.to_dict("records")):
            key, entry = row["key"], row["entry"]
            if not row["in_D"] or not fixed.get(key):
                continue
            at = bisect_left(days, entry)
            if at + HOLD >= len(days) or days[at] != entry:
                not_on_the_calendar += 1
                continue
            inside = [fix for fix in fixed[key] if entry < fix["day"] <= days[at + HOLD]]
            if not inside:
                continue
            before = returns.forward_return(door(key, without), entry, HOLD, days, universe=index, purpose="existing_score")
            after = returns.forward_return(door(key, files), entry, HOLD, days, universe=index, purpose="existing_score")
            saved = None if pd.isna(row["fwd_21d_total"]) else float(row["fwd_21d_total"])
            item = {"index": index, "key": key, "scored_on": row["date"].isoformat(), "entry": entry.isoformat(),
                    "ex_days_in_the_hold": [fix["day"].isoformat() for fix in inside], "scored": row["status"] == first.rebuild.SCORED,
                    "saved_return_pct": saved, "door_return_without_the_fix_pct": before["return_pct"], "door_return_with_the_fix_pct": after["return_pct"],
                    "the_fix_divides_one_plus_the_return_by": (1.0 + before["return_pct"] / 100.0) / (1.0 + after["return_pct"] / 100.0)
                    if before["return_pct"] is not None and after["return_pct"] is not None else None}
            item["saved_and_door_differ_by_more_than_0_05_points"] = bool(
                saved is None or before["return_pct"] is None or abs(saved - before["return_pct"]) > LISTED_BEYOND)
            rows_out.append(item)
            if after["return_pct"] is not None:
                changed.at[i, "fwd_21d_total"] = after["return_pct"]
        replaced[index] = changed

    # DELL: is there a row of the baseline that reads across 2 November 2021?
    look_back = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
    dell = {"rows_of_the_key": 0, "true_member_rows": 0, "holds_that_contain_the_day": [], "scored_within_the_momentum_look_back_after_the_day": []}
    for index, frame in panels.items():
        mine = frame[frame["key"] == "DELL"]
        dell["rows_of_the_key"] += int(len(mine))
        dell["true_member_rows"] += int(mine["in_D"].sum())
        for row in mine.to_dict("records"):
            at = bisect_left(days, row["entry"])
            if at + HOLD < len(days) and days[at] == row["entry"] and row["entry"] < DELL_DAY <= days[at + HOLD]:
                dell["holds_that_contain_the_day"].append((index, row["entry"].isoformat(), bool(row["in_D"])))
            if DELL_DAY <= row["date"] < DELL_DAY + look_back:
                dell["scored_within_the_momentum_look_back_after_the_day"].append((index, row["date"].isoformat(), bool(row["in_D"])))
    dell["first_row"] = min((row["date"].isoformat() for frame in panels.values() for row in frame[frame["key"] == "DELL"].to_dict("records")), default=None)
    dell["the_baseline_reads_across_the_day"] = bool(dell["holds_that_contain_the_day"] or dell["scored_within_the_momentum_look_back_after_the_day"])
    if dell["the_baseline_reads_across_the_day"]:
        with tempfile.TemporaryDirectory() as folder:
            as_is = Path(folder) / "split_list_fixes.csv"
            text = files.fixes.read_text(encoding="utf-8")
            line = next(line for line in text.splitlines() if line.startswith("DELL,2021-11-02,"))
            as_is.write_text(text.replace(line, "DELL,2021-11-02,1.9729,none,as is,spin-off (VMware)"), encoding="utf-8", newline="\n")
            old = dataclasses.replace(files, fixes=as_is)
            dell["returns"] = [{"index": index, "entry": entry,
                                "with_the_row_as_is": returns.forward_return(prices.stretches_for("DELL", old), date.fromisoformat(entry), HOLD, days,
                                                                             universe=index, purpose="existing_score")["return_pct"],
                                "with_the_engines_factor": returns.forward_return(prices.stretches_for("DELL", files), date.fromisoformat(entry), HOLD,
                                                                                  days, universe=index, purpose="existing_score")["return_pct"]}
                               for index, entry, _ in dell["holds_that_contain_the_day"]]

    tables = {index: {"saved_panel": saved_tables[index], "saved_panel_with_the_dividend_fix": first.table(replaced[index])} for index in cover.INDEXES}
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "the 2021-26 baseline from Phase 0's saved panels, with the returns the dividend fix changes replaced; reported beside "
                           "Phase 0's numbers and not in their place",
           "the_saved_tables_are_the_ones_on_file": True, "rows_entered_on_a_day_off_the_labs_calendar": not_on_the_calendar,
           "true_member_rows_whose_hold_contains_a_fixed_ex_day": {index: sum(row["index"] == index for row in rows_out) for index in cover.INDEXES},
           "of_them_scored_and_so_in_the_baseline": {index: sum(row["index"] == index and row["scored"] for row in rows_out) for index in cover.INDEXES},
           "listed_saved_and_door_differ": [(row["index"], row["key"], row["entry"]) for row in rows_out if row["saved_and_door_differ_by_more_than_0_05_points"]],
           "dell_2_november_2021": dell, "phase0_reported": first.PHASE0_REPORTED, "tables": tables, "each": rows_out}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for row in rows_out:
        print(f"   {row['index']} {row['key']:5s} entered {row['entry']} ex {row['ex_days_in_the_hold']} | saved {row['saved_return_pct']} | the door "
              f"without {row['door_return_without_the_fix_pct']:.4f} with {row['door_return_with_the_fix_pct']:.4f} | scored {row['scored']}"
              + (" | LISTED: saved and door differ" if row["saved_and_door_differ_by_more_than_0_05_points"] else ""))
    print(f"DELL: {json.dumps({k: v for k, v in dell.items()}, default=str)}")
    for index in cover.INDEXES:
        for name, table in tables[index].items():
            c = table["composite"]
            print(f"   {index} {name:36s} composite {c['mean_ic']:+.4f} (t {c['t']:.2f}, {c['months']} months, bar {c['t_bar']:.2f}) | "
                  + " | ".join(f"{factor} {table[factor]['mean_ic']:+.4f} (t {table[factor]['t']:.2f})" for factor in first.FACTORS)
                  + f" | name-dates {table['name_dates']}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
