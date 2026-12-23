"""What the failure sensitivity check of WS00-H2016 reaches at each hold: 21,
63, 126 and 252 trading days. (the owner, 8 Dec 2026: "Yes: count from dates alone,
before the run, what the failure check reaches at 63, 126 and 252 days, as at
21.") Written and committed before it is run.

DAYS AND THE LOGS' TEXT ONLY. No close is read as a price, no return is
computed and no score is made for any month entered before 1 September 2021.
NOTHING IS CHANGED: no table, no ruling, no code.

THE CHECK IT COUNTS FOR (registry ws-00.yaml, WS00-H2016, secondary test g,
with failures_ruled and failures_ruled_afternoon_of_8_dec): the test is run
again with -30% and with -100% for a name that GOES inside the holding period
and whose going is a FAILURE. It runs at every hold the test reports.

THE MEMBER MONTHS COUNTED. Every row of the lab's two monthly membership
tables entered from January 2016 on whose hold ends BEFORE that index's stored
window starts (S&P 500: 1 September 2021; S&P 400: 28 July 2021). The test's
own first month is fixed by its gates, which have not been run: the count
starts at January 2016, which is the earliest it can be.

A MEMBER MONTH IS REACHED when both hold:

1. THE NAME IS GONE INSIDE THE HOLD, by the returns door's own rule
   (research.lab.returns.forward_return), followed here from days alone: the
   stretch that prices the entry day is the latest one that has started, and
   it must hold a bar within 10 days of the entry day; the hold runs on
   through every join shown to be the same shares that falls inside it; the
   name is gone when its last traded bar is before the last five trading days
   of the hold. A hold the door gives NO return (a first bar after the entry
   day, no bar near the entry day, a join that is not ruled or is ruled to
   carry no return) is not reached: there is no return to put a figure on top
   of. Those are counted apart.
   THE CHECK ON THIS READING: for every member month entered from 1 September
   2021 on, at all four holds, the days-only rule here is compared with the
   door's own answer (those returns are not locked). They must agree on every
   row; if they do not, STOP: nothing is counted.

2. ITS GOING IS A FAILURE, by the registered words:
   (a) BY THE LOG: a removal of the key from either index whose reason reads
       as "failed or delisted" (research.lab0.membership.exit_kind); or
   (b) AT A GAP: the stretch the hold ends on ends "gone" under the
       bankruptcy-gap rule (a gap of more than 30 days with no traded bar) or
       is ruled "gone" in the table of fixes (CIVI, by the owner's word of 8 Dec),
       AND no removal of the key reads as a takeover or a merger, AND none
       says the company was renamed ("renamed" or "changed its name").
   THE LEAD'S READING, said: "the log's reason for the name's removal" is
   read as ANY removal of the key in either log. Every reached name is listed
   with all its removals, so that the reading can be checked by eye.
   A stretch that ends "gone" because another company's bars follow is not a
   gap of the gap rule; such holds are counted apart under (1) only.

WHAT IS WRITTEN, for each index and hold: the member months counted; the
member months where the name is gone inside the hold, by how the going reads
(a failure by the log, a failure at a gap, shut out as a takeover or a
rename, gone with no failure reading); and EVERY REACHED MEMBER MONTH, listed.

TWO FIGURES ALREADY REGISTERED ARE CHECKED AND SAID:
  - at 21 trading days the registry says ONE name-month is reached: SCOR, S&P
    400, February 2017 (counted by hand on 4 Dec 2026);
  - for EXE, results/exe_gap_check.json counted 2 member months of the S&P
    400 at 126 trading days and 8 at 252 whose hold reaches the gap. That
    count did not ask whether the last traded bar is before the last five
    days of the hold, so it can be larger than what is reached here; any
    difference is listed month by month.
If the 21-day count is not the registered one, the result says so plainly.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/failure_check_reach.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import failures_exe_civi as logs  # noqa: E402  (starts on the scratch database; its log_rows reads the two change logs as logged)

import json  # noqa: E402
import os  # noqa: E402
import time  # noqa: E402
from bisect import bisect_left, bisect_right  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, locks, paths, prices, pull, results, returns, split_lists  # noqa: E402
from research.lab0 import guard, membership  # noqa: E402

os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"       # the source is named; only the lab's own price files are read

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "failure_check_reach.json"
INDEXES = ("sp500", "sp400")
STORED_WINDOW_STARTS = {"sp500": date(2021, 9, 1), "sp400": date(2021, 7, 28)}     # registry WS00-H2016, dates
FIRST_MONTH = "2016-01"
MAX_ENTRY_GAP_DAYS, GONE_AFTER = 10, 5                                             # the returns door's own defaults
REGISTERED_AT_21 = [("sp400", "SCOR", "2017-02")]


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def follow(stretches: list[dict], entry: date, hold: int, days: list[date]) -> dict:
    """What the returns door does with one hold, from days alone: {"state", "last_trade", "ends", "why"}.
    state: "gone" (a return to the last traded close, the name gone), "held" (a return, the name not gone),
    or "no return: <why>". It reads which days have a bar and how each stretch ends; no close."""
    i = bisect_left(days, entry)
    end = days[i + hold]
    ordered = sorted(stretches, key=lambda stretch: stretch["closes"].index[0])
    if not ordered:
        return {"state": "no return: no price series", "last_trade": None, "ends": None, "why": None}
    started = [k for k, stretch in enumerate(ordered) if stretch["closes"].index[0] <= entry]
    if not started:
        return {"state": "no return: its first bar is after the entry day", "last_trade": None, "ends": None, "why": None}
    k = started[-1]
    own = list(ordered[k]["closes"].index)
    if own[bisect_right(own, entry) - 1] < entry - timedelta(days=MAX_ENTRY_GAP_DAYS):
        return {"state": "no return: no close within 10 days of the entry day", "last_trade": own[-1], "ends": ordered[k]["ends"], "why": ordered[k].get("why")}
    while ordered[k]["ends"] == "joins the next" and k + 1 < len(ordered) and ordered[k + 1]["closes"].index[0] <= end:
        k += 1
    last_bar = ordered[k]["closes"].index[-1]
    reached = k
    while ordered[reached]["ends"] == "joins the next" and reached + 1 < len(ordered):
        reached += 1
    last_trade = ordered[reached]["closes"].index[-1]
    if last_bar < end and ordered[k]["ends"] in ("not ruled", "no return across"):
        return {"state": f"no return: the hold contains a join that is {ordered[k]['ends']}", "last_trade": last_bar, "ends": ordered[k]["ends"],
                "why": ordered[k].get("why")}
    final_days = days[bisect_right(days, entry):bisect_right(days, end)][-GONE_AFTER:]
    gone = bool(final_days) and last_trade < final_days[0]
    return {"state": "gone" if gone else "held", "last_trade": last_trade, "ends": ordered[k]["ends"], "why": ordered[k].get("why")}


def main() -> int:
    started_at = time.time()
    files = prices.default_files()
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))                 # the market's trading DAYS only
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    days = calendar.covered(all_days, last_price_day=prices.last_price_day(files))
    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}
    keys = sorted({key for table in members.values() for key in table["key"]})
    fixes = split_lists.read_fixes(files.fixes)
    ruled_gone = {key for key, found in fixes.items() if any(row["price_series"] == "gone" for row in found)}

    stretches, not_loaded = {}, {}
    for key in keys:
        try:
            stretches[key] = prices.stretches_for(key, files)
        except (ValueError, FileNotFoundError) as exc:
            not_loaded[key] = f"{type(exc).__name__}: {str(exc)[:140]}"
            stretches[key] = []
    print(f"keys {len(keys)}; not loaded {len(not_loaded)}; calendar {days[0]} to {days[-1]} | {round(time.time() - started_at, 1)} s", flush=True)

    # ---- the check on the days-only rule: against the door's own answer, on months that are not locked ----
    compared, differ = 0, []
    for index in INDEXES:
        table = members[index]
        open_rows = [(row.key, the_day(row.entry), row.month) for row in table.itertuples() if the_day(row.entry) >= locks.LOCK_DATE]
        for key, entry, month in open_rows:
            i = bisect_left(days, entry)
            for hold in returns.HORIZONS:
                if i + hold >= len(days):
                    continue
                mine = follow(stretches[key], entry, hold, days)
                door = returns.forward_return(stretches[key], entry, hold, days, universe=index, purpose="existing_score")
                theirs = ("gone" if door["gone"] else "held") if door["return_pct"] is not None else "no return"
                compared += 1
                if mine["state"].split(":")[0] != theirs or (theirs != "no return" and mine["last_trade"] != door["last_trade"]):
                    if not (theirs == "no return" and door["why"] == "a close of zero"):
                        differ.append({"index": index, "key": key, "month": month, "hold": hold, "days_only": mine["state"], "the_door": theirs,
                                       "the_doors_why": door["why"]})
    print(f"the days-only rule against the door, months entered from {locks.LOCK_DATE}: {compared} holds compared, {len(differ)} differ "
          f"| {round(time.time() - started_at, 1)} s", flush=True)
    if differ:
        results.write_new(OUT, {"run": engine_pin.stamp(), "STOPPED": "the days-only rule does not give the door's own answer; nothing is counted",
                                "compared": compared, "differ": differ[:200]}, default=str)
        print(f"STOP: {differ[:5]}")
        return 2

    # ---- the logs: every removal of every key, as logged ----
    removals: dict[str, list[dict]] = {}
    for row in logs.log_rows(frozenset(keys)):
        if row["side"] == "removed":
            removals.setdefault(row["key"], []).append({k: row[k] for k in ("index", "date", "logged_ticker", "reason", "exit_kind", "says_renamed")})
    failed_by_log = {key for key, found in removals.items() if any(r["exit_kind"] == membership.FAILED for r in found)}
    shut_out = {key for key, found in removals.items() if any(r["exit_kind"] == membership.TAKEN_OVER or r["says_renamed"] for r in found)}

    def reading(key: str, got: dict) -> str:
        at_a_gap = got["ends"] == "gone" and (str(got["why"] or "").startswith("a gap of") or key in ruled_gone)
        if key in failed_by_log:
            return "a failure by the log"
        if at_a_gap and key not in shut_out:
            return "a failure at a gap"
        if at_a_gap:
            return "at a gap, shut out: a removal reads as a takeover, a merger or a rename"
        return "gone, with no failure reading"

    out = {}
    for index in INDEXES:
        table = members[index]
        rows = [(row.key, the_day(row.entry), row.month) for row in table.itertuples() if row.month >= FIRST_MONTH]
        out[index] = {}
        for hold in returns.HORIZONS:
            counted, states, gone_by, reached = 0, Counter(), Counter(), []
            for key, entry, month in rows:
                i = bisect_left(days, entry)
                if i + hold >= len(days) or days[i + hold] >= STORED_WINDOW_STARTS[index]:
                    continue
                counted += 1
                got = follow(stretches[key], entry, hold, days)
                states[got["state"]] += 1
                if got["state"] != "gone":
                    continue
                how = reading(key, got)
                gone_by[how] += 1
                if how.startswith("a failure"):
                    reached.append({"key": key, "month": month, "entry": entry.isoformat(), "last_day_of_the_hold": days[i + hold].isoformat(),
                                    "last_traded_bar": got["last_trade"].isoformat(), "how": how, "the_stretch_ends": got["ends"],
                                    "why": got["why"]})
            names = sorted({item["key"] for item in reached})
            out[index][hold] = {"member_months_counted": counted, "by_what_the_door_does": dict(states),
                                "gone_inside_the_hold": sum(gone_by.values()), "gone_by_how_it_reads": dict(gone_by),
                                "reached": len(reached), "reached_names": names,
                                "reached_by_name": dict(Counter(item["key"] for item in reached)), "each_reached": reached}
            print(f"{index}, {hold} trading days: member months {counted} | gone inside the hold {sum(gone_by.values())} {dict(gone_by)} | "
                  f"REACHED {len(reached)}: {dict(Counter(item['key'] for item in reached))}", flush=True)

    at_21 = sorted((index, item["key"], item["month"]) for index in INDEXES for item in out[index][21]["each_reached"])
    exe = {f"sp400, {hold} trading days": [item["month"] for item in out["sp400"][hold]["each_reached"] if item["key"] in ("EXE", "CHK")]
           for hold in returns.HORIZONS}
    earlier = json.loads((HERE / "results" / "exe_gap_check.json").read_text(encoding="utf-8"))["each_key"]["EXE"]["member_months_whose_hold_reaches_the_gap"]
    reached_names = sorted({item["key"] for index in INDEXES for hold in returns.HORIZONS for item in out[index][hold]["each_reached"]})
    result = {
        "run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
        "what_this_is": "days and the logs' text only: what WS00-H2016's failure sensitivity check reaches at each hold; no return computed "
                        "for a month before 1 September 2021, nothing changed",
        "stored_window_starts": {index: day.isoformat() for index, day in STORED_WINDOW_STARTS.items()}, "first_month_counted": FIRST_MONTH,
        "the_days_only_rule_against_the_door": {"holds_compared": compared, "differ": 0},
        "keys": len(keys), "keys_the_lab_could_not_load": not_loaded,
        "keys_with_a_removal_that_reads_as_a_failure": sorted(failed_by_log), "keys_ruled_gone_in_the_table_of_fixes": sorted(ruled_gone),
        "by_index_and_hold": out,
        "at_21_trading_days": {"reached": at_21, "registered_on_4_dec": REGISTERED_AT_21, "the_same": at_21 == sorted(REGISTERED_AT_21)},
        "exe": {"reached_here": exe, "exe_gap_check_counted_as_reaching_the_gap": {where: [item["month"] for item in found] for where, found in earlier.items()}},
        "the_removals_of_every_reached_name": {key: removals.get(key, []) for key in reached_names},
        "seconds": round(time.time() - started_at, 1),
    }
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"at 21 trading days: {at_21} | the registered count {REGISTERED_AT_21} | the same: {result['at_21_trading_days']['the_same']}")
    print(f"EXE reached here {exe} | exe_gap_check: {result['exe']['exe_gap_check_counted_as_reaching_the_gap']}")
    print(f"wrote {OUT.name} | {result['seconds']} s")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
