"""EXE and CIVI as failures: what the change log says of EXE's removals, and
how many of CIVI's member months would move from "no return" to "gone".
(the owner, 8 Dec 2026: "EXE: 'gone', the gap rule as it stands; no code change.
A failure is not a pass ... EXE counts in WS00-H2016's failure sensitivity
check (-30% and -100%). CIVI is also a failure: if its holds get no return
today, say how many would move to 'gone' and bring it to me; do not change it
yet.") Written and committed before it is run.

DAYS AND THE LOG'S TEXT ONLY. No return is computed (every hold this is about
is entered before 1 September 2021 and is locked) and no close is compared.
NOTHING IS CHANGED: no table, no ruling, no code.

SEEN BEFORE THIS WAS WRITTEN, and said: the table of fixes rules CIVI's day,
1 May 2017, "no return across" (a reorganisation in bankruptcy); its ruling's
note says "Not a member within a month of the day"; Phase 0's list of past
members gives CIVI's S&P 400 span as October 2023 to January 2026; and the
membership result of 4 Dec says of CHK's last removal (S&P 500, 19 March
2018) "Market capitalization changes." No count below has been made before.

PART 1. EXE, FROM THE LOG'S TEXT. The sensitivity check's registered words
(WS00-H2016, secondary test g): a series that ends at a gap counts as a
failure "only where the log's reason for the name's removal does NOT read as
a takeover or merger ... and does not say the company was renamed". So: every
row of the two change logs that adds or removes the keys EXE or CHK (one SEC
company number, the same bars), with the log's own reason, how
research.lab0.membership.exit_kind reads it, and whether it holds "renamed"
or "changed its name". SAID WITH IT: whether the registered exclusion would
shut the name out. His word of today is that EXE counts.

PART 2. CIVI, FROM DAYS. For the key CIVI:
  a. its stretches as the lab has them (first day, last day, how each ends);
  b. its member months in each index, first and last;
  c. for every month of the lab's calendar and each horizon (21, 63, 126, 252
     trading days), the holds that get NO RETURN today because of the day:
     the stretch that prices the entry ends "no return across" and the hold
     ends after that stretch's last bar (the returns door's own rule,
     research.lab.returns.forward_return). Counted, and of them the MEMBER
     MONTHS of the key, by index and horizon, each listed.
  Those member months are what would move to "gone" (the return to the last
  traded close before the day) if CIVI were given the gap rule's ending.
  The same is shown for every other key of the membership tables that the
  table of fixes rules "no return across", by name, as counts only, so that
  the list he has ruled on (a pass, a merger's ratio, a failure) is in one
  place. Nothing is ruled here.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/failures_exe_civi.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, prices, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import re  # noqa: E402
from bisect import bisect_left  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import engine_pin, returns, split_lists  # noqa: E402
from research.lab import membership as lab_membership  # noqa: E402
from research.lab0 import manifest, membership  # noqa: E402

HERE = Path(__file__).resolve().parent
WS00 = HERE.parent / "ws-00"
OUT = HERE / "results" / "failures_exe_civi.json"
WIKI_DATE = "2026-12-02"
PAGE = {"sp500": "sp500_changes.wikitext", "sp400": "sp400.wikitext"}
ALIAS_FILES = [WS00 / "aliases.csv", HERE / "aliases_2016_2021.csv"]
EXTRA_FILES = [WS00 / "extra_changes.csv", HERE / "extra_changes_2016_2021.csv"]
INDEXES = ("sp500", "sp400")
EXE_KEYS = ("EXE", "CHK")
RENAMED = re.compile(r"renamed|changed its name", re.I)        # the registered words of the rename exclusion


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def dash(ticker: str | None) -> str | None:
    return ticker.replace(".", "-") if ticker else None


def log_rows(keys: tuple) -> list[dict]:
    """Every row of the two logs that adds or removes one of `keys`, as logged, with how exit_kind reads a removal."""
    wiki = paths.must_exist(paths.raw("wikipedia", WIKI_DATE))
    if problems := manifest.verify(wiki):
        raise SystemExit(f"STOP: the saved pages changed since they were recorded: {problems}")
    out = []
    for index in INDEXES:
        changes = membership.parse_changes((wiki / PAGE[index]).read_text(encoding="utf-8"))
        as_logged = [membership.Change(c.date, dash(c.added), c.added_name, dash(c.removed), c.removed_name, c.reason)
                     for c in changes] + lab_membership.read_extra_changes(EXTRA_FILES, index)
        canonical = membership.canonicalise(as_logged, lab_membership.read_aliases(ALIAS_FILES, index))
        for before, after in zip(as_logged, canonical):
            for key, ticker, name, side in ((after.added, before.added, before.added_name, "added"),
                                            (after.removed, before.removed, before.removed_name, "removed")):
                if key in keys:
                    kind = membership.exit_kind(after) if side == "removed" else None
                    out.append({"key": key, "index": index, "date": before.date.isoformat(), "side": side, "logged_ticker": ticker,
                                "logged_name": name, "reason": before.reason, "exit_kind": kind,
                                "says_renamed": bool(RENAMED.search(before.reason or "")) if side == "removed" else None})
    return sorted(out, key=lambda row: (row["date"], row["index"], row["side"]))


def no_return_holds(stretches: list[dict], calendar: list, trading_days: list[date], member_of: dict, key: str) -> dict:
    """The holds of one key that get no return today because a stretch ends "no return across" inside them."""
    ordered = sorted(stretches, key=lambda stretch: stretch["closes"].index[0])
    counts, members = {}, {}
    for _, entry, month in calendar:
        i = bisect_left(trading_days, entry)
        if i >= len(trading_days) or trading_days[i] != entry:
            continue
        started = [k for k, stretch in enumerate(ordered) if stretch["closes"].index[0] <= entry]
        if not started:
            continue
        stretch = ordered[started[-1]]
        if stretch["ends"] != "no return across":
            continue
        last_bar = stretch["closes"].index[-1]
        for horizon in returns.HORIZONS:
            if i + horizon >= len(trading_days):
                continue
            end = trading_days[i + horizon]
            if last_bar < end:
                counts[horizon] = counts.get(horizon, 0) + 1
                for index in INDEXES:
                    if (key, index, month) in member_of:
                        members.setdefault(f"{index}, {horizon} trading days", []).append(
                            {"month": month, "entry": entry.isoformat(), "last_day_of_the_hold": end.isoformat(),
                             "last_bar_before_the_day": last_bar.isoformat()})
    return {"holds_with_no_return_by_horizon": dict(sorted(counts.items())),
            "member_months_among_them": dict(sorted(members.items())),
            "member_months_among_them_counts": {where: len(found) for where, found in sorted(members.items())}}


def main() -> int:
    files = prices.default_files()
    members = pd.concat([pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES])
    calendar = sorted({(the_day(row.as_of), the_day(row.entry), row.month) for row in members.itertuples()})
    member_of = {(row.key, row.universe, row.month) for row in members.itertuples()}
    keys_in_tables = set(members["key"])
    trading_days = [day for day, _, _ in prices.own_bars("AAPL", files)]

    # ---- PART 1: EXE, from the log's text ---------------------------------------------------------------
    rows = log_rows(EXE_KEYS)
    removals = [row for row in rows if row["side"] == "removed"]
    shut_out = [row for row in removals if row["exit_kind"] == membership.TAKEN_OVER or row["says_renamed"]]
    part_1 = {"rows_of_the_two_logs": rows, "removals": len(removals),
              "removals_the_registered_exclusion_would_shut_out": [f"{row['key']} {row['index']} {row['date']}" for row in shut_out],
              "the_registered_exclusion_shuts_the_name_out": bool(shut_out)}
    for row in rows:
        print(f"PART 1. {row['key']} {row['index']} {row['date']} {row['side']:7s} logged as {row['logged_ticker']} | reason: {row['reason']!r} | "
              f"exit_kind {row['exit_kind']} | says renamed {row['says_renamed']}", flush=True)
    print(f"PART 1. removals {len(removals)}; the registered exclusion (a takeover, a merger or a rename) would shut out: "
          f"{part_1['removals_the_registered_exclusion_would_shut_out'] or 'none'}", flush=True)

    # ---- PART 2: CIVI, and every other key ruled "no return across", from days ---------------------------------
    fixes = split_lists.read_fixes(files.fixes)
    ruled = sorted(key for key, found in fixes.items() if any(row["price_series"] == "no return across" for row in found))
    part_2 = {}
    for key in ["CIVI"] + [key for key in ruled if key != "CIVI"]:
        if key not in keys_in_tables:
            part_2[key] = {"in_the_membership_tables": False}
            print(f"PART 2. {key}: not a key of the membership tables", flush=True)
            continue
        stretches = prices.stretches_for(key, files)
        said = [{"first": s["closes"].index[0].isoformat(), "last": s["closes"].index[-1].isoformat(), "ends": s["ends"], "why": s["why"]}
                for s in stretches]
        months = {index: sorted(month for k, universe, month in member_of if k == key and universe == index) for index in INDEXES}
        got = no_return_holds(stretches, calendar, trading_days, member_of, key)
        part_2[key] = {"in_the_membership_tables": True, "ruled_in_the_table_of_fixes": [
                           {"day": row["day"].isoformat(), "why": row["why"]} for row in fixes.get(key, []) if row["price_series"] == "no return across"],
                       "stretches": said,
                       "member_months": {index: {"n": len(found), "first": found[0] if found else None, "last": found[-1] if found else None}
                                         for index, found in months.items()}, **got}
        print(f"PART 2. {key}: stretches {[(s['first'], s['last'], s['ends']) for s in said]}", flush=True)
        print(f"PART 2. {key}: member months {part_2[key]['member_months']}", flush=True)
        print(f"PART 2. {key}: holds with no return today because of the day, by horizon {got['holds_with_no_return_by_horizon']} | member "
              f"months among them {got['member_months_among_them_counts'] or 'none'}", flush=True)

    results.write_new(OUT, {
        "run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
        "what_this_is": "the log's text for EXE's removals, and days only for CIVI; no return computed, nothing changed",
        "part_1_exe_from_the_logs_text": part_1, "part_2_no_return_across_from_days": part_2}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
