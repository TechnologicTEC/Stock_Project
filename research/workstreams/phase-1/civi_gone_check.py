"""CIVI given the gap rule's ending: does any member month move? (the owner, 8 Dec
2026: "CIVI: give it the gap rule's ending ("gone"), for the same reason as
EXE. Record it; no member month moves.") Written and committed before it is
run, with the table's row already changed.

DAYS AND PRICE LEVELS ONLY. No return is computed: every hold the ruling
decides is entered before 1 September 2021 and is locked. Nothing is changed
here.

WHY IT IS COUNTED AGAIN. "No member month moves" was counted on 8 Dec with
the row still "no return across" (results/failures_exe_civi.json, made at
commit 8bb0f84). A ruling that changes a table puts a figure measured on it
out of date, so the count is made again on the table as changed.

WHAT IS COUNTED, for the key CIVI:
  a. Its stretches on the table as it is now, and on a copy of the table in
     a temporary folder with the row put back to "no return across". PASS:
     the two have the same days and the same closes, and differ only in how
     the stretch before 1 May 2017 ends ("gone" now) and in its reason.
  b. For every month of the lab's calendar and each horizon (21, 63, 126,
     252 trading days): the holds whose answer the ruling changes. Those are
     the holds priced by the stretch before the day that end after its last
     bar: "no return" before, the return to the last traded close now.
     Counted, and of them the MEMBER MONTHS of the key in either index,
     each listed. PASS: none is a member month.
  c. The key's member months, and how many of them are priced by the stretch
     before the day at all. PASS: none.
  d. For each member month, the closes the loader hands the engine on the
     scoring day (research.lab.loader.segment_closes), on both tables.
     PASS: the same closes in every member month. Said beside it: how the
     stretch before the segment ends, on each table.
If any PASS does not hold: STOP, exit 2, and it is brought to the owner.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/civi_gone_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, prices, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import dataclasses  # noqa: E402
import tempfile  # noqa: E402
from bisect import bisect_left  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import engine_pin, loader, returns  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "civi_gone_check.json"
KEY = "CIVI"
DAY = date(2017, 5, 1)
INDEXES = ("sp500", "sp400")
NOW, BEFORE = ",gone,", ",no return across,"


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def said(stretches: list[dict]) -> list[dict]:
    return [{"first": s["closes"].index[0].isoformat(), "last": s["closes"].index[-1].isoformat(), "bars": int(len(s["closes"])),
             "ends": s["ends"], "why": s["why"]} for s in stretches]


def main() -> int:
    files = prices.default_files()
    members = pd.concat([pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES])
    calendar = sorted({(the_day(row.as_of), the_day(row.entry), row.month) for row in members.itertuples()})
    member_months = sorted((row.universe, row.month, the_day(row.as_of), the_day(row.entry)) for row in members.itertuples() if row.key == KEY)
    trading_days = [day for day, _, _ in prices.own_bars("AAPL", files)]

    # a. the stretches on the table as it is, and with the row put back
    text = Path(files.fixes).read_text(encoding="utf-8")
    row = [line for line in text.splitlines() if line.startswith(f"{KEY},{DAY.isoformat()},")]
    if len(row) != 1 or NOW not in row[0]:
        raise SystemExit(f"STOP: the table of fixes does not hold one row for {KEY} on {DAY} that ends 'gone': {row}")
    now = prices.stretches_for(KEY, files)
    with tempfile.TemporaryDirectory() as folder:
        old_table = Path(folder) / "split_list_fixes.csv"
        old_table.write_text(text.replace(row[0], row[0].replace(NOW, BEFORE)), encoding="utf-8")
        old_files = dataclasses.replace(files, fixes=old_table)
        before = prices.stretches_for(KEY, old_files)
        same_days = [list(a["closes"].index) == list(b["closes"].index) for a, b in zip(now, before)]
        largest = max((float((a["closes"] - b["closes"]).abs().max()) for a, b in zip(now, before)), default=None)
        part_a = {"now": said(now), "with_the_row_put_back": said(before), "the_same_number_of_stretches": len(now) == len(before),
                  "the_same_days_in_each": all(same_days), "largest_difference_in_a_close": largest,
                  "how_each_ends": {"now": [s["ends"] for s in now], "with_the_row_put_back": [s["ends"] for s in before]}}
        a_passes = (len(now) == len(before) == 2 and all(same_days) and largest == 0.0
                    and [s["ends"] for s in now] == ["gone", "end of the bars"]
                    and [s["ends"] for s in before] == ["no return across", "end of the bars"]
                    and now[0]["closes"].index[-1] < DAY <= now[1]["closes"].index[0])

        # d. what the loader hands the engine in each member month, on both tables (inside the folder's life)
        segments = []
        for universe, month, as_of, _ in member_months:
            closes_now, how_now = loader.segment_closes(now, as_of)
            closes_before, how_before = loader.segment_closes(before, as_of)
            segments.append({"index": universe, "month": month, "as_of": as_of.isoformat(), "bars": int(len(closes_now)),
                             "the_same_closes": bool(closes_now.equals(closes_before)),
                             "cut_before": {"now": how_now["cut_before"], "with_the_row_put_back": how_before["cut_before"]}})
    part_d = {"member_months": len(segments), "with_the_same_closes": sum(s["the_same_closes"] for s in segments),
              "how_the_stretch_before_the_segment_ends": {
                  "now": sorted({str(s["cut_before"]["now"]) for s in segments}),
                  "with_the_row_put_back": sorted({str(s["cut_before"]["with_the_row_put_back"]) for s in segments})},
              "first_bar_handed_is_on_or_after_the_day": all(loader.segment_closes(now, as_of)[0].index[0] >= DAY for _, _, as_of, _ in member_months)}
    d_passes = bool(segments) and part_d["with_the_same_closes"] == len(segments)

    # b. the holds whose answer the ruling changes, from days
    first = now[0]
    last_bar = first["closes"].index[-1]
    member_of = {(universe, month) for universe, month, _, _ in member_months}
    counts, moved = {}, []
    for _, entry, month in calendar:
        i = bisect_left(trading_days, entry)
        if i >= len(trading_days) or trading_days[i] != entry or not first["closes"].index[0] <= entry <= last_bar:
            continue
        for horizon in returns.HORIZONS:
            if i + horizon < len(trading_days) and last_bar < trading_days[i + horizon]:
                counts[horizon] = counts.get(horizon, 0) + 1
                moved += [{"index": index, "month": month, "horizon": horizon} for index in INDEXES if (index, month) in member_of]
    part_b = {"last_traded_bar_before_the_day": last_bar.isoformat(), "holds_whose_answer_changes_by_horizon": dict(sorted(counts.items())),
              "member_months_among_them": moved}
    b_passes = not moved

    # c. the member months, and how many are priced by the stretch before the day
    priced_by_the_first = [month for _, month, _, entry in member_months if entry <= last_bar]
    part_c = {"member_months": {index: {"n": len(found), "first": found[0] if found else None, "last": found[-1] if found else None}
                                for index in INDEXES for found in [[m for u, m, _, _ in member_months if u == index]]},
              "priced_by_the_stretch_before_the_day": priced_by_the_first}
    c_passes = not priced_by_the_first

    passes = {"a_the_same_bars_and_only_the_ending_differs": a_passes, "b_no_member_month_among_the_holds_that_change": b_passes,
              "c_no_member_month_is_priced_by_the_stretch_before_the_day": c_passes, "d_the_loader_hands_the_same_closes": d_passes}
    print(f"a. now {[(s['first'], s['last'], s['ends']) for s in part_a['now']]}", flush=True)
    print(f"a. with the row put back {[(s['first'], s['last'], s['ends']) for s in part_a['with_the_row_put_back']]} | largest difference in a "
          f"close {largest} -> {a_passes}", flush=True)
    print(f"b. holds whose answer changes, by horizon {part_b['holds_whose_answer_changes_by_horizon']} | member months among them "
          f"{moved or 'none'} -> {b_passes}", flush=True)
    print(f"c. member months {part_c['member_months']} | priced by the stretch before the day {priced_by_the_first or 'none'} -> {c_passes}", flush=True)
    print(f"d. member months {part_d['member_months']}, the same closes handed in {part_d['with_the_same_closes']} | the stretch before the "
          f"segment ends {part_d['how_the_stretch_before_the_segment_ends']} -> {d_passes}", flush=True)
    results.write_new(OUT, {
        "run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
        "what_this_is": "days and price levels only for CIVI; no return computed, nothing changed",
        "a_the_stretches": part_a, "b_the_holds_whose_answer_changes": part_b, "c_the_member_months": part_c,
        "d_what_the_loader_hands_the_engine": {**part_d, "each": segments}, "passes": passes, "every_pass_holds": all(passes.values())},
        default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"wrote {OUT.name} | every pass holds: {all(passes.values())}")
    return 0 if all(passes.values()) else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
