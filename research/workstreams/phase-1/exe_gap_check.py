"""Does the lab read a return or a momentum across EXE's gap? (the owner, 8 Dec
2026: "In the lab, apply the CIVI rule: no return across the gap, the later
bars a separate stretch. Confirm the lab's own series reads no return or
momentum across it (prices only).") Written and committed before it is run.

DAYS ONLY. No return is computed (every hold that reaches the gap is entered
before 1 September 2021 and is locked) and no close is compared. What is
read: the days of the lab's stretches for the keys EXE and CHK (one SEC
company number, the same bars), the two monthly membership tables, and the
market's trading days (AAPL's traded days in the lab's first pull).

SEEN BEFORE THIS WAS WRITTEN, and said: each key's bars are two stretches, 4
January 2016 to 26 June 2020 and 10 February 2021 on; the first ends "gone",
by the gap rule (229 days with no traded bar). EXE's member months of the S&P
400 stop at February 2020 and begin again in September 2023. And the
company's current report filed 9 February 2021 (0000895126-21-000033) was
read: its plan became effective that day and its equity interests of before
that day "were cancelled, released and extinguished without any
distribution".

WHAT IS SHOWN, for each key:
  1. THE STRETCHES as the lab has them: first day, last day, how each ends.
     CONFIRMED when there are exactly two, the first ending on 26 June 2020
     with an end that lets no return cross ("gone" or "no return across"),
     the second beginning on 10 February 2021.
  2. NO MOMENTUM ACROSS IT. For every scoring day of the lab's monthly
     calendar from 10 February 2021 on (every month, member or not), the
     first bar the lab's loader hands the engine
     (research.lab.loader.segment_closes). CONFIRMED when none is dated
     before 10 February 2021. And for the scoring days inside the gap: how
     many there are, and the newest bar handed on them (it is the last
     traded bar, months old: the engine's own look-back then decides).
  3. NO RETURN ACROSS IT. For every month of the calendar and each horizon
     (21, 63, 126, 252 trading days), the holds that reach the gap: entered
     on or before 26 June 2020 and ending after it, or entered inside the
     gap. By the returns door's own rule (the stretch that prices the entry
     day, run on only through joins shown to be the same shares), the last
     bar such a hold can reach. CONFIRMED when that bar is 26 June 2020 for
     every one of them: none reaches a bar after the gap.
     Counted beside it: how many of those holds are a member month of the
     key, by index and horizon, each listed.

WHAT IS NOT SETTLED, AND IS SAID WITH THE RESULT. The lab's gap rule (the owner,
4 Dec 2026) ends the first stretch "gone": a hold that reaches the gap gets
the return TO ITS LAST TRADED CLOSE, the registered rule for a delisted name
(WS00-U4). CIVI's row ends "no return across": such a hold gets NO return.
Neither reads a return across the gap. They differ only on the member months
listed in 3, and the lab cannot give EXE the second today without a change
to the gap rule's code (research.lab.series.own_stretches: "a gap of more
than 30 days is a gap whatever a link says"). NOTHING IS CHANGED BY THIS
SCRIPT. The member months are counted so that he can say which he means.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/exe_gap_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import loader, paths, prices, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

from bisect import bisect_left  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import engine_pin, returns  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "exe_gap_check.json"
KEYS = ("EXE", "CHK")
INDEXES = ("sp500", "sp400")
LAST_BEFORE, FIRST_AFTER = date(2020, 6, 26), date(2021, 2, 10)
NO_CROSSING = ("gone", "no return across")


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def chain_end(stretches: list[dict], entry: date, last: date) -> date | None:
    """The last bar a hold from `entry` to `last` can reach, by the returns door's own rule: the stretch
    that prices the entry day (the latest one that has started), run on through every join shown to be the
    same shares that falls inside the hold. None where the name has no bar by the entry day."""
    ordered = sorted(stretches, key=lambda stretch: stretch["closes"].index[0])
    started = [k for k, stretch in enumerate(ordered) if stretch["closes"].index[0] <= entry]
    if not started:
        return None
    k = started[-1]
    while ordered[k]["ends"] == "joins the next" and k + 1 < len(ordered) and ordered[k + 1]["closes"].index[0] <= last:
        k += 1
    return ordered[k]["closes"].index[-1]


def main() -> int:
    files = prices.default_files()
    members = pd.concat([pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES])
    calendar = sorted({(the_day(row.as_of), the_day(row.entry), row.month) for row in members.itertuples()})
    member_of = {(row.key, row.month): row.universe for row in members.itertuples() if row.key in KEYS}
    trading_days = [day for day, _, _ in prices.own_bars("AAPL", files)]

    each, confirmed = {}, True
    for key in KEYS:
        stretches = prices.stretches_for(key, files, adjusted="split")
        said = [{"first": s["closes"].index[0].isoformat(), "last": s["closes"].index[-1].isoformat(), "ends": s["ends"], "why": s["why"]}
                for s in stretches]
        one = (len(stretches) == 2 and stretches[0]["closes"].index[-1] == LAST_BEFORE and stretches[0]["ends"] in NO_CROSSING
               and stretches[1]["closes"].index[0] == FIRST_AFTER)

        after = [(as_of, loader.segment_closes(stretches, as_of)[0]) for as_of, _, _ in calendar if as_of >= FIRST_AFTER]
        early = [as_of.isoformat() for as_of, closes in after if len(closes) and closes.index[0] < FIRST_AFTER]
        inside = [(as_of, loader.segment_closes(stretches, as_of)[0]) for as_of, _, _ in calendar if LAST_BEFORE < as_of < FIRST_AFTER]
        two = not early and all(len(closes) for _, closes in after)

        holds, reach_past = Counter(), []
        member_holds = {}
        for as_of, entry, month in calendar:
            i = bisect_left(trading_days, entry)
            if i >= len(trading_days) or trading_days[i] != entry:
                continue
            for horizon in returns.HORIZONS:
                if i + horizon >= len(trading_days):
                    continue
                last = trading_days[i + horizon]
                if not ((entry <= LAST_BEFORE < last) or (LAST_BEFORE < entry < FIRST_AFTER)):
                    continue
                kind = "entered_before_the_gap" if entry <= LAST_BEFORE else "entered_inside_the_gap"
                holds[f"{horizon}: {kind}"] += 1
                end = chain_end(stretches, entry, last)
                if end != LAST_BEFORE:
                    reach_past.append({"month": month, "entry": entry.isoformat(), "horizon": horizon, "reaches": str(end)})
                if (key, month) in member_of:
                    member_holds.setdefault(f"{member_of[(key, month)]}, {horizon} trading days", []).append(
                        {"month": month, "entry": entry.isoformat(), "last_day_of_the_hold": last.isoformat(), "kind": kind})
        three = not reach_past
        each[key] = {
            "1_the_stretches": said, "1_confirmed": one,
            "2_scoring_days_from_10_february_2021": len(after), "2_of_them_handed_a_bar_from_before_it": early,
            "2_scoring_days_inside_the_gap": len(inside),
            "2_newest_bar_handed_inside_the_gap": sorted({closes.index[-1].isoformat() for _, closes in inside if len(closes)}),
            "2_confirmed": two,
            "3_holds_that_reach_the_gap_by_horizon": dict(sorted(holds.items())), "3_of_them_reaching_a_bar_after_the_gap": reach_past,
            "3_confirmed": three,
            "member_months_whose_hold_reaches_the_gap": {where: found for where, found in sorted(member_holds.items())},
            "member_months_whose_hold_reaches_the_gap_counts": {where: len(found) for where, found in sorted(member_holds.items())}}
        confirmed = confirmed and one and two and three
        print(f"{key}: 1. stretches {[(s['first'], s['last'], s['ends']) for s in said]} -> {one}", flush=True)
        print(f"{key}: 2. scoring days from {FIRST_AFTER}: {len(after)}, handed a bar from before it: {len(early)} | scoring days inside the gap: "
              f"{len(inside)}, newest bar handed then: {each[key]['2_newest_bar_handed_inside_the_gap']} -> {two}", flush=True)
        print(f"{key}: 3. holds that reach the gap {dict(sorted(holds.items()))} | reaching a bar after the gap: {len(reach_past)} -> {three}", flush=True)
        print(f"{key}:    member months whose hold reaches the gap: {each[key]['member_months_whose_hold_reaches_the_gap_counts']}", flush=True)

    results.write_new(OUT, {
        "run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
        "what_this_is": "days only: whether the lab reads a return or a momentum across EXE's gap; no return computed, nothing changed",
        "the_gap": {"last_traded_bar_before": LAST_BEFORE.isoformat(), "first_traded_bar_after": FIRST_AFTER.isoformat()},
        "each_key": each, "confirmed_no_return_and_no_momentum_across_the_gap": confirmed,
        "not_settled": "the first stretch ends 'gone' (a hold that reaches the gap gets the return to its last traded close, the registered "
                       "rule for a delisted name), not 'no return across' as CIVI's does (no return at all); they differ only on the member "
                       "months listed"}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"CONFIRMED, no return and no momentum across the gap: {confirmed} | wrote {OUT.name}")
    return 0 if confirmed else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
