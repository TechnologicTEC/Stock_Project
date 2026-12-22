"""A key that is a member of BOTH indexes in the same month: counted from the
lab's membership tables, with what the lab's own files say about each. NO
PRICE, NO RETURN, NO SCORE, NO CALL. Written and committed before it is run.

WHY. A company is in the S&P 500 or in the S&P 400, never in both. The lab's
membership is rebuilt one index at a time from today's list and that index's
change log, keyed by ticker. So where one key is a member of both indexes in
one month, either the two logs date one company's move a little apart, or
the key stands for TWO COMPANIES: a ticker one company used and another
uses now. A price series, a company number and a score are looked up by the
key alone, so in the second case one of the two is read as the other.

FOUND WHILE SORTING THE DATA CHECK'S DIFFERENCES OF 2016-2021 (10 Dec 2026):
the keys COR and DOC differ in both indexes, in the same months, by the same
amounts. Seen before this was written, from the two membership tables alone:
4 keys are members of both indexes in some month (COR 52 months, DOC 46,
OKTA 1, XEC 1). Nothing else was read.

WHAT IS WRITTEN FOR EACH SUCH KEY, from saved files:
  - the months it is in both, and its months in each index;
  - every row of each index's change log that adds or removes the key, as
    logged: the day, the ticker and THE NAME THE LOG GIVES, and the reason;
  - which SEC company number SEC's dated ticker lists carry under the key's
    ticker, copy by copy, over the months it is in both that are covered by
    a dated list (from January 2021), with the name on the list;
  - the number the lab reads for the key today (SEC's current ticker file)
    and that company's name there;
  - whether each logged name shares a distinctive word with the lab's
    company's name (research.lab0.identity.names_agree: "a check for a human
    to act on, not proof either way");
  - how many of its member months, an index, are in WS00-H2016's window (the
    months that pass the gates), in the discovery months (entered January
    2016 to October 2021), in validation (November 2021 to May 2024) and in
    the lockbox (from June 2024); and its rows in Phase 0's monthly panels.

WHAT IT DOES NOT SAY. Which company a key "really" is in an index is not
ruled here: the log's name and SEC's list are set side by side for a person
to read. NOTHING IS FIXED and no table is changed. WS00-H2016's result
stands as recorded, with the data it ran on.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/one_key_two_indexes.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import failures_exe_civi as logs  # noqa: E402  (starts on the scratch database; the two change logs as logged)

import json  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import edgar_raw, guard, identity  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "one_key_two_indexes.json"
GATES = HERE / "results" / "ws00_h2016_gates.json"
INDEXES = ("sp500", "sp400")
DATED_LISTS_FROM = date(2021, 1, 3)              # SEC's first dated ticker list (registry ws-00.yaml, identity_cuts, a)
DISCOVERY_TO, VALIDATION_TO = "2021-10", "2024-05"


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def main() -> int:
    tables = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}
    both = tables["sp500"].merge(tables["sp400"], on=["month", "key"], suffixes=("_500", "_400"))
    keys = sorted(set(both["key"]))
    print(f"member months: {len(tables['sp500'])} (S&P 500) and {len(tables['sp400'])} (S&P 400), {tables['sp500']['month'].nunique()} months | "
          f"key-months in both indexes at once: {len(both)}, in {len(keys)} keys")
    gates = json.loads(GATES.read_text(encoding="utf-8"))["indexes"]
    passing = {index: set(gates[index]["gates"]["passing"]) for index in INDEXES}
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))
    listing = json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8"))
    today = dict(edgar_raw.ticker_map(listing))
    todays_name = {str(entry["ticker"]).upper().replace(".", "-"): entry.get("title") for entry in listing.values()}
    rows_logged = logs.log_rows(tuple(keys))
    panels = {index: pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet"))) for index in INDEXES}

    each = []
    for key in keys:
        shared = sorted(both[both["key"] == key]["month"])
        days = {month: the_day(entry) for month, entry in zip(tables["sp400"]["month"], tables["sp400"]["entry"])}
        covered = [month for month in shared if days[month] >= DATED_LISTS_FROM]
        sec = None
        if covered:
            found = identity.cik_at(key, days[covered[0]], days[covered[-1]], history, slack_days=0)
            sec = {"from": days[covered[0]].isoformat(), "to": days[covered[-1]].isoformat(), "copies_looked_at": found["copies_in_span"],
                   "numbers_under_the_ticker": {cik: {"copies": n, "name_on_the_list": found["titles"].get(cik)} for cik, n in found["ciks"].items()}}
        labs_number, labs_name = today.get(key), todays_name.get(key)
        by_index = {}
        for index in INDEXES:
            months = sorted(tables[index][tables[index]["key"] == key]["month"])
            logged = [row for row in rows_logged if row["key"] == key and row["index"] == index]
            panel = panels[index][panels[index]["key"] == key]
            by_index[index] = {
                "member_months": len(months), "first": months[0], "last": months[-1],
                "in_the_window_of_ws00_h2016": sum(month in passing[index] for month in months),
                "discovery": sum(month <= DISCOVERY_TO for month in months),
                "validation": sum(DISCOVERY_TO < month <= VALIDATION_TO for month in months),
                "lockbox": sum(calendar.split_of_month(month) == "lockbox" for month in months),
                "the_change_log": [{k: row[k] for k in ("date", "side", "logged_ticker", "logged_name", "reason")} for row in logged],
                "logged_names_agree_with_the_labs_company": {row["logged_name"]: identity.names_agree(row["logged_name"] or "", [labs_name or ""])
                                                             for row in logged if row["logged_name"]},
                "rows_in_phase_0s_monthly_panel": int(len(panel)),
            }
        each.append({"key": key, "months_in_both": len(shared), "first": shared[0], "last": shared[-1],
                     "the_labs_number_for_the_key_today": labs_number, "its_name_in_secs_current_file": labs_name,
                     "secs_dated_lists_over_the_months_in_both": sec, "by_index": by_index})
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "a count from the membership tables and what saved files say beside it; nothing is ruled, nothing is "
                                            "fixed; no price, no return, no score",
                            "key_months_in_both_indexes": int(len(both)), "keys": keys, "each": each}, default=str)
    guard.assert_scratch(paths.scratch_db())
    for item in each:
        print(f"\n{item['key']}: in both for {item['months_in_both']} months, {item['first']} to {item['last']} | the lab reads it as "
              f"{item['the_labs_number_for_the_key_today']} ({item['its_name_in_secs_current_file']})")
        sec = item["secs_dated_lists_over_the_months_in_both"]
        if sec:
            for cik, found in sec["numbers_under_the_ticker"].items():
                print(f"   SEC's dated lists, {sec['from']} to {sec['to']} ({sec['copies_looked_at']} copies): {cik} {found['name_on_the_list']} on {found['copies']}")
        else:
            print("   SEC's dated lists: no month in both is covered by one")
        for index in INDEXES:
            mine = item["by_index"][index]
            print(f"   {index}: {mine['member_months']} member months, {mine['first']} to {mine['last']} | in WS00-H2016's window "
                  f"{mine['in_the_window_of_ws00_h2016']} | discovery {mine['discovery']}, validation {mine['validation']}, lockbox {mine['lockbox']} | "
                  f"rows in Phase 0's panel {mine['rows_in_phase_0s_monthly_panel']}")
            for row in mine["the_change_log"]:
                agrees = mine["logged_names_agree_with_the_labs_company"].get(row["logged_name"])
                print(f"      {row['date']} {row['side']:7s} {row['logged_ticker']} | {row['logged_name']} | names agree with the lab's company: {agrees} | "
                      f"{(row['reason'] or '')[:110]}")
    print(f"\nwrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
