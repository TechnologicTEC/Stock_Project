"""Index members on every month of the shared calendar, back to January 2016
(plan task 2.6; WS00-H2016 gate 1 and its added_4_dec_2026 (c)).

For each index and each month: rebuild the members as of the month's
information date (the trading day before its entry day) from the public change
log, count companies against the registered gate (within 5 of 500, within 12 of
400), and name every log row that does not fit.

Reads the saved Wikipedia pages, the project's list files and the market's
trading DAYS only. No price, score or return is read, for any date.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/membership_2016.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
from datetime import date  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin  # noqa: E402
from research.lab import membership as lab_membership  # noqa: E402
from research.lab0 import manifest, membership  # noqa: E402

HERE = Path(__file__).resolve().parent
WS00 = HERE.parent / "ws-00"
ENGINE_DATA = HERE.parents[2] / "engine" / "data"
OUT = HERE / "results" / "membership_2016.json"

WIKI_DATE = "2026-12-02"
LIST_DATE = date(2026, 11, 17)            # last refresh of both list files (Phase 0, membership_stage1.py)
TARGET, TOLERANCE = lab_membership.TARGET, lab_membership.TOLERANCE   # registry WS00-U0; WS00-H2016 gate (1)
ALIAS_FILES = [WS00 / "aliases.csv", HERE / "aliases_2016_2021.csv"]
EXTRA_FILES = [WS00 / "extra_changes.csv", HERE / "extra_changes_2016_2021.csv"]
PAGE = {"sp500": "sp500_changes.wikitext", "sp400": "sp400.wikitext"}


def project_list(index: str) -> set[str]:
    path = ENGINE_DATA / f"{index}.txt"
    return {line.strip().upper() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")}


def dash(ticker: str | None) -> str | None:
    return ticker.replace(".", "-") if ticker else None


def trading_days() -> list[date]:
    path = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))
    return sorted(date.fromisoformat(json.loads(line)["date"])
                  for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def main() -> int:
    wiki = paths.must_exist(paths.raw("wikipedia", WIKI_DATE))
    if problems := manifest.verify(wiki):
        print("wikipedia files changed since they were recorded:", problems)
        return 1
    grid = [m for m in calendar.month_grid(trading_days())]
    out = {"run": engine_pin.stamp(), "months": [grid[0].label, grid[-1].label],
           "membership_dated": "each month's information date (the trading day before its entry day)"}

    kept_logs: dict = {}
    logged: dict[str, dict] = {}          # key -> the tickers and names the logs used for it
    early: dict[str, dict] = {}           # key -> {index: [first month, last month]} before 2021-09
    for index in TARGET:
        changes, unread = membership.parse_changes((wiki / PAGE[index]).read_text(encoding="utf-8"), with_unread=True)
        as_logged = [membership.Change(c.date, dash(c.added), c.added_name, dash(c.removed), c.removed_name, c.reason)
                     for c in changes] + lab_membership.read_extra_changes(EXTRA_FILES, index)
        changes, unused = membership.canonicalise(as_logged, lab_membership.read_aliases(ALIAS_FILES, index), with_unused=True)
        for before, after in zip(as_logged, changes):
            for key, ticker, name, side in ((after.added, before.added, before.added_name, "added"),
                                            (after.removed, before.removed, before.removed_name, "removed")):
                if key:
                    entry = logged.setdefault(key, {"tickers": set(), "names": set(), "rows": []})
                    entry["tickers"].add(ticker)
                    entry["names"].add(name or "")
                    entry["rows"].append({"index": index, "date": before.date.isoformat(), "side": side,
                                          "ticker": ticker, "reason": before.reason,
                                          "exit_kind": membership.exit_kind(after) if side == "removed" else None})
        log = [c for c in changes if c.date <= LIST_DATE]
        kept_logs[index] = log
        today = project_list(index)

        per_month, problem_rows = [], {}
        member_rows = []
        for month in grid:
            then, problems = membership.members_on(month.as_of, today, log)
            companies = lab_membership.company_count(then)
            for line in problems:
                problem_rows.setdefault(line, []).append(month.label)
            member_rows += [{"month": month.label, "as_of": month.as_of, "entry": month.entry,
                             "universe": index, "key": key} for key in sorted(then)]
            if month.label < "2021-09":
                for key in then:
                    span = early.setdefault(key, {}).setdefault(index, [month.label, month.label])
                    span[1] = month.label
            per_month.append({"month": month.label, "as_of": month.as_of.isoformat(), "tickers": len(then),
                              "companies": companies, "deviation": companies - TARGET[index],
                              "within_tolerance": lab_membership.within_gate(index, companies),
                              "n_problems": len(problems)})
        panel = paths.panels("phase1")
        panel.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(member_rows).to_parquet(panel / f"membership_monthly_{index}.parquet", index=False)
        before = [m for m in per_month if m["month"] < "2021-09"]        # the 2016-2021 test's months
        saved = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"membership_{index}.parquet")))
        differing = []
        for day, rows in saved.groupby("date"):
            day = day if isinstance(day, date) else day.date()
            now, _ = membership.members_on(day, today, log)
            was = set(rows.loc[rows["in_universe"], "key"])
            if now != was:
                differing.append({"date": day.isoformat(), "only_now": sorted(now - was), "only_phase0": sorted(was - now)})
        phase0_check = {"dates": int(saved["date"].nunique()), "dates_that_differ": len(differing), "differences": differing[:20]}
        failing = [m["month"] for m in before if not m["within_tolerance"]]
        by_year = {}
        for m in per_month:
            year = by_year.setdefault(m["month"][:4], {"min": m["deviation"], "max": m["deviation"]})
            year["min"], year["max"] = min(year["min"], m["deviation"]), max(year["max"], m["deviation"])
        out[index] = {
            "todays_list": len(today),
            "log": {"rows_read": len(changes), "rows_unread": len(unread),
                    "first": min(c.date for c in changes).isoformat(),
                    "unused_aliases": [a.ticker for a in unused]},
            "tolerance": TOLERANCE[index],
            "same_members_as_phase0_on_its_dates": phase0_check,
            "months_before_2021_09": len(before),
            "months_outside_tolerance_before_2021_09": failing,
            "share_outside": len(failing) / len(before),
            "gate_1_reliable": lab_membership.reliable(n_failing=len(failing), n_months=len(before)),
            "deviation_by_year": by_year,
            "january_2016": per_month[0],
            "unresolved_rows": {line: {"n_months": len(months), "first": months[0], "last": months[-1]}
                                for line, months in sorted(problem_rows.items())},
            "per_month": per_month,
        }
        print(f"\n=== {index}: {len(grid)} months {grid[0].label} to {grid[-1].label}; log from "
              f"{out[index]['log']['first']}, {len(changes)} rows read, {len(unread)} unread ===")
        print(f"January 2016 (as of {per_month[0]['as_of']}): {per_month[0]['companies']} companies, "
              f"deviation {per_month[0]['deviation']:+d} (gate: within {TOLERANCE[index]})")
        print("deviation by year:", {y: (v["min"], v["max"]) for y, v in by_year.items()})
        print(f"months before 2021-09 outside the gate: {len(failing)} of {len(before)}")
        print(f"unresolved rows: {len(problem_rows)}")
        print(f"Phase 0's saved membership, on its own {phase0_check['dates']} dates: {phase0_check['dates_that_differ']} dates differ")
        for line, months in sorted(problem_rows.items()):
            print(f"  {line}   [{len(months)} months]")
        if unused:
            print("aliases that matched no row:", [a.ticker for a in unused])

    moves = lab_membership.moves_dated_differently(kept_logs, grid)
    straddling = [row for row in moves if row["months_between"]]
    out["moves_the_two_logs_date_differently"] = {
        "n": len(moves), "n_with_a_month_between": len(straddling),
        "name_months_affected": sum(len(row["months_between"]) for row in straddling),
        "rows": moves}
    print(f"\nmoves between the indexes that the two logs date differently: {len(moves)}; "
          f"with a month's information date between the two dates: {len(straddling)}")
    for row in straddling:
        print(f"  {row['key']:6s} {row['move']}: S&P 500 log {row['sp500_date']}, S&P 400 log {row['sp400_date']}; "
              f"{row['on_those_months']} on {row['months_between']}")

    # Who was a member before September 2021, and which of them Phase 0 never met.
    with open(WS00 / "past_members.csv", encoding="utf-8", newline="") as handle:
        phase0_past = {row["key"] for row in csv.DictReader(handle)}
    todays = project_list("sp500") | project_list("sp400")
    new_names = []
    for key in sorted(early):
        if key in todays or key in phase0_past:
            continue
        entry = logged.get(key, {"tickers": set(), "names": set(), "rows": []})
        exits = [row for row in entry["rows"] if row["side"] == "removed"]
        last_exit = max(exits, key=lambda row: row["date"]) if exits else None
        new_names.append({
            "key": key, "logged_tickers": sorted(t for t in entry["tickers"] if t),
            "logged_names": sorted(n for n in entry["names"] if n),
            "member_months_before_2021_09": early[key],
            "last_removal": last_exit and {k: last_exit[k] for k in ("index", "date", "ticker", "reason", "exit_kind")},
        })
    by_kind, by_year = {}, {}
    for row in new_names:
        kind = (row["last_removal"] or {}).get("exit_kind") or "other, or the log gives no reason that names it"
        by_kind[kind] = by_kind.get(kind, 0) + 1
        year = (row["last_removal"] or {}).get("date", "none")[:4]
        by_year[year] = by_year.get(year, 0) + 1
    out["names_before_2021_09"] = {
        "distinct_members": len(early),
        "in_todays_lists": sum(key in todays for key in early),
        "phase0_past_members": sum(key in phase0_past and key not in todays for key in early),
        "new_to_the_lab": len(new_names),
        "new_by_index": {index: sum(index in row["member_months_before_2021_09"] for row in new_names)
                         for index in TARGET},
        "new_by_how_they_left": dict(sorted(by_kind.items())),
        "new_by_year_they_left": dict(sorted(by_year.items())),
        "new_with_no_removal_row": [row["key"] for row in new_names if not row["last_removal"]],
        "known_names": sorted(key for key in early if key in todays or key in phase0_past),
        "new_names": new_names,
    }
    info = out["names_before_2021_09"]
    print(f"\nmembers of either index on some month before 2021-09: {info['distinct_members']} names; "
          f"{info['in_todays_lists']} are on today's lists, {info['phase0_past_members']} are Phase 0's past "
          f"members, {info['new_to_the_lab']} are new to the lab {info['new_by_index']}")
    print("  new names, by how they left:", info["new_by_how_they_left"])
    print("  new names, by the year they left:", info["new_by_year_they_left"])
    print("  new names with no removal row:", info["new_with_no_removal_row"])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
