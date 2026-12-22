"""The delta check, part 2 (the code changed since the audit, read for
regressions), item 2: is there an argument by which the returns door hands a
new feature a return that reaches into the lockbox? Written before it is
run. Found by reading research/lab/returns.py (forward_return) and
research/lab/calendar.py (crosses_into); this measures it. MADE-UP DAYS AND
MADE-UP CLOSES ONLY: no price file, no return of a real name, no registry
file but the lock's own reading of the real one. No call.

THE MADE-UP WORLD. The market's days: every weekday from 2 January 2015 to
31 December 2025 (the lab's own table of market days starts in 1993, long
before its price files, which start on 4 January 2016). One made-up name
whose closes rise by one cent a bar from 100.00, so that a return says which
two bars it was made from. Its bars start on 4 January 2016, as the lab's
files do; in case C they start on 2 January 2015.

THE CASES, each asked of research.lab.returns.forward_return under the
purpose "new_feature" (and the first again under "existing_score", beside):
  A. A HOLD OF A NEGATIVE NUMBER OF DAYS that reaches back before the name's
     first bar. Entered 1 June 2023 (a validation month). What was read: the
     door looks the exit close up as the last bar on or before the hold's
     last day; where no bar is on or before it, the lookup gives the name's
     LAST bar. The boundary rule is asked about the hold's last day, which
     is in the past.
  B. The control for A: the same entry, a hold of minus 21 days, which ends
     on a day the name has a bar for.
  C. AN ENTRY BEFORE THE FIRST MONTH (December 2015), a hold that ends in
     September 2024. What was read: a month before 2016-01 belongs to no
     split, so the boundary rule has no next split to ask about. (The lab's
     own price files hold no bar before 4 January 2016, so with them the
     door answers "its first bar is after the entry day".)
  D. The control: entered 1 May 2024, 252 days, which the door refuses since
     14 Dec 2026 (crosses into the lockbox).
  E. The control: entered 3 June 2024, 21 days: the lockbox, refused.

WHAT IS WRITTEN for each case: refused (with the door's words) or the return
handed out, the two bars a return of that size is made from on this made-up
name, and whether the later bar is from June 2024 on.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit2/part2_door_probe.py
"""
from __future__ import annotations

import subprocess
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, ".")

import pandas as pd  # noqa: E402

from research.lab import locks, paths, pull, results, returns  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "part2_door_probe.json"
DAYS = list(pd.bdate_range("2015-01-02", "2025-12-31").date)
LOCKBOX_FROM = date(2024, 6, 1)


def made_up(first_bar: date) -> list:
    """One made-up name: a close of 100.00 on its first bar, one cent more each bar."""
    bars = [day for day in DAYS if day >= first_bar]
    closes = pd.Series([100.0 + 0.01 * n for n in range(len(bars))], index=bars)
    return [{"closes": closes, "ends": "end of the bars", "link": None}]


def plain(text: str) -> str:
    """The door's words without the two names no file under the workstreams may hold."""
    return text.replace(locks.FREEZE_RECORD.name, "(the freeze's file)").replace(locks.FREEZE_ID, "(the freeze's entry)")[:300]


def ask(name: list, entry: date, hold: int, purpose: str) -> dict:
    closes = name[0]["closes"]
    at = DAYS.index(entry) + hold
    out = {"entry": entry.isoformat(), "hold_in_trading_days": hold, "purpose": purpose,
           "the_holds_last_day_by_the_calendar": DAYS[at].isoformat() if 0 <= at < len(DAYS) else None,
           "the_names_first_bar": closes.index[0].isoformat(), "the_names_last_bar": closes.index[-1].isoformat()}
    try:
        got = returns.forward_return(name, entry, hold, DAYS, universe="sp500", purpose=purpose)
    except locks.Locked as refused:
        return {**out, "refused": True, "the_doors_words": plain(str(refused))}
    out.update({"refused": False, "return_pct": got["return_pct"], "why": got["why"], "last_trade": str(got["last_trade"])})
    if got["return_pct"] is not None and entry in closes.index:
        # which bar gives this return from the entry's close, on a name that rises one cent a bar
        wanted = float(closes[entry]) * (1.0 + got["return_pct"] / 100.0)
        near = min(closes.index, key=lambda day: abs(float(closes[day]) - wanted))
        out.update({"the_entrys_close": float(closes[entry]), "the_exit_close_this_return_is_made_from": float(closes[near]),
                    "the_bar_that_close_is": near.isoformat(), "that_bar_is_in_the_lockbox_months": near >= LOCKBOX_FROM,
                    "it_is_the_names_last_bar": near == closes.index[-1]})
    return out


def main() -> int:
    from_2016, from_2015 = made_up(date(2016, 1, 4)), made_up(date(2015, 1, 2))
    entry = date(2023, 6, 1)
    back_before_the_first_bar = DAYS.index(date(2015, 6, 1)) - DAYS.index(entry)             # a negative number of days
    to_september_2024 = DAYS.index(date(2024, 9, 3)) - DAYS.index(date(2015, 12, 1))
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    out = {"what_this_is": "research.lab.returns.forward_return asked for five returns of one made-up name on made-up days, under the purpose "
                           "new_feature: whether each is refused, and which two bars a return handed out was made from",
           "rule": "this script's docstring, written before the run", "working_copy_commit": commit,
           "run_at_nz": datetime.now(ZoneInfo("Pacific/Auckland")).strftime("%Y-%m-%d %H:%M:%S"),
           "the_made_up_days": [DAYS[0].isoformat(), DAYS[-1].isoformat(), len(DAYS)],
           "the_2016_2021_lock_reads_recorded": locks.h2016_recorded(), "a_freeze_is_recorded": locks.recorded_freeze() is not None,
           "cases": {
               "A. a negative hold that reaches back before the first bar": ask(from_2016, entry, back_before_the_first_bar, "new_feature"),
               "A, beside: the same under existing_score": ask(from_2016, entry, back_before_the_first_bar, "existing_score"),
               "B. control: a hold of minus 21 days": ask(from_2016, entry, -21, "new_feature"),
               "C. an entry before the first month, a hold that ends in September 2024": ask(from_2015, date(2015, 12, 1), to_september_2024, "new_feature"),
               "C, beside: the same entry on bars that start on 4 January 2016": ask(from_2016, date(2015, 12, 1), to_september_2024, "new_feature"),
               "D. control: entered 1 May 2024, 252 days": ask(from_2016, date(2024, 5, 1), 252, "new_feature"),
               "E. control: entered 3 June 2024, 21 days": ask(from_2016, date(2024, 6, 3), 21, "new_feature")}}
    out["handed_a_new_feature_a_return_made_from_a_lockbox_bar"] = sorted(
        name for name, one in out["cases"].items() if one["purpose"] == "new_feature" and not one["refused"] and one.get("that_bar_is_in_the_lockbox_months"))
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for name, one in out["cases"].items():
        print(f"   {name}: " + (f"REFUSED: {one['the_doors_words'][:110]}" if one["refused"] else
                                f"return {one['return_pct']}, why {one['why']!r}, made from the bar {one.get('the_bar_that_close_is')} "
                                f"(in the lockbox months: {one.get('that_bar_is_in_the_lockbox_months')})"), flush=True)
    print(f"   handed a new feature a return made from a lockbox bar: {out['handed_a_new_feature_a_return_made_from_a_lockbox_bar']} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
