"""SPY's series as a run is handed it, checked, and the result written to a
NEW file. The owner, 12 Dec 2026, session 4: "take the two out by a ruled table
that cites the record, as members' days are"; "20 March 2026: a known limit,
named in the result"; "The check: add that every full calendar year from 2016
to 2025 has four ex-dates, one in each of March, June, September and
December. Any new result goes in a new file: pull_spy.json is not written
over." Written and committed before it is run.

WHAT IT READS, each held to a hash, and nothing else:
  the three pulled series and Alpaca's list of SPY's dividends
        the files results/pull_spy.json names (SPY is not pulled again)
  the table of rulings, spy_series_rulings.csv (research.lab.spy.read_rulings)
  the fund's own record, State Street's file, by the hash its manifest names
  results/spy_record_check.json: the 41 held against the record
  the market's trading days: the dates of the Yahoo file the lab's calendar
        is made from. No price of it is read.

BEFORE THE CHECK, THE TABLE IS HELD TO THE RECORDS (`not_the_records`). A
dividend to take out must be a distribution the record states on that day,
at the amount the record prints, that the comparison found not listed; and
the comparison must have let the work carry on. A known limit must be a day
the pull's own check failed on, at the step the pull measured, whose listed
amount agrees with the record. Anything else stops the script: nothing is
checked and nothing is written.

THE CHECK: research.lab.spy.check_handed, whose rule is that module's
docstring: parts (a) to (d) on the series with the ruled dividends taken out;
a ruled known limit named, not failed; part (e), four ex-dates in every full
year from 2016 to 2025.

THE RESULT: results/spy_series.json, through the results door. It holds the
hash of every file read, the check, the known limit by name, and whether it
passes. A run is handed SPY's closes only from this result, and only if it
passed (research.lab.spy.from_result). results/pull_spy.json stays as it
came.

It refuses an unclean working copy and writes its commit. It makes no call
(it runs inside pull.no_network). Price LEVELS only: no return is computed.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/spy_series_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

import json  # noqa: E402
from datetime import date  # noqa: E402

from research.lab import paths, pull, results, spy, spy_record, working_copy  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = spy.SERIES_RESULT
COMPARED = HERE / "results" / "spy_record_check.json"
MANIFEST = HERE.parents[1] / "data" / "raw" / "statestreet" / "MANIFEST.json"      # the copy in git
RECORD_FILE = "spdr-etf-historical-distributions.xlsx"
_SAME = 1e-9


def not_the_records(rulings: list[dict], record: list[dict], compared: dict, pulled: dict) -> list[str]:
    """What is wrong with the table of rulings, row by row (the docstring). Empty when every row is what the record,
    the comparison and the pull hold."""
    wrong = []
    if compared["what_follows"]["carry_on"] is not True:
        wrong.append("the comparison of the list against the record did not let the work carry on")
    by_day = {row["ex_date"]: row for row in record}
    not_listed = {row["ex_date"] for row in compared["held"]["not_listed"]}
    agrees = {row["ex_date"] for row in compared["held"]["listed"] if row["reads"] == spy_record.AGREES}
    failed = {row["ex_date"]: row for row in pulled["check"]["c_every_listed_dividend_is_taken_out_once"]["not_once"]}
    for row in rulings:
        day = row["ex_date"].isoformat()
        held = by_day.get(row["ex_date"])
        if held is None:
            wrong.append(f"{day}: the record holds no distribution on that day")
            continue
        if float(held["amount_as_printed"]) != row["amount"]:
            wrong.append(f"{day}: the amount {row['amount']} is not the record's ({held['amount_as_printed']})")
        if row["ruling"] == spy.TAKE_OUT and day not in not_listed:
            wrong.append(f"{day}: ruled to be taken out, and the comparison did not find it not listed")
        if row["ruling"] == spy.KNOWN_LIMIT:
            if day not in failed:
                wrong.append(f"{day}: ruled a known limit, and the pull's check did not fail on that day")
            elif abs(failed[day]["the_step"] / row["the_series_step"] - 1.0) > _SAME:
                wrong.append(f"{day}: the step {row['the_series_step']} is not the step the pull measured ({failed[day]['the_step']})")
            if day not in agrees:
                wrong.append(f"{day}: ruled a known limit, and its listed amount does not agree with the record")
    return wrong


def main(argv: list[str]) -> int:
    from research.lab import engine_pin
    from research.lab0 import guard

    with pull.no_network():
        guard.use_scratch(paths.scratch_db())
        commit = working_copy.require_clean(REPO)
        pulled = json.loads(spy.RESULT.read_text(encoding="utf-8"))
        files = {}
        for name in (*spy.SERIES, "dividends"):
            path = paths.must_exist(spy.dividends_file() if name == "dividends" else spy.file(name))
            found = spy.file_hash(path)
            if found != pulled["files"][name]["sha256"]:
                print(f"STOP: {path.name} ({name}) is not the file the pull's result names. Nothing is checked.")
                return 2
            files[name] = {"file": path.name, "sha256": found}
        rulings = spy.read_rulings(spy.RULINGS)
        entry = {held["file"]: held for held in json.loads(MANIFEST.read_text(encoding="utf-8"))["files"]}[RECORD_FILE]
        record = spy_record.read(paths.raw("statestreet", RECORD_FILE), sha256=entry["sha256"])
        compared = json.loads(COMPARED.read_text(encoding="utf-8"))
        wrong = not_the_records(rulings, record, compared, pulled)
        if wrong:
            print("STOP: the table of rulings is not what the records hold. Nothing is checked and nothing is written.")
            for line in wrong:
                print(f"   {line}")
            return 2

        listed = [row for row in json.loads(spy.dividends_file().read_text(encoding="utf-8"))["rows"] if row.get("symbol") == spy.SYMBOL]
        market = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price of it is read
        trading_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in market.read_text(encoding="utf-8").splitlines() if line.strip())
        raw, split, came = spy.read(spy.file("raw")), spy.read(spy.file("split")), spy.read(spy.file("all"))
        checked = spy.check_handed(raw, split, came, listed, rulings, trading_days)
        out = {"run": {**engine_pin.stamp(), "commit": commit},
               "rule": "this script's docstring and research.lab.spy's, committed before the run",
               "what_this_is": "the check on SPY's series as a run is handed it; results/pull_spy.json is the pull's own result and stays as it came",
               "files": files, "the_pulls_result": {"file": spy.RESULT.name, "passes": pulled["passes"]},
               "rulings": {"table": spy.RULINGS.name, "sha256": spy.table_hash(spy.RULINGS), "rows": len(rulings),
                           "the_hash_is_of": "the table's lines, whatever ends them (research.lab.spy.table_hash)",
                           "take_out_once": [row["ex_date"].isoformat() for row in rulings if row["ruling"] == spy.TAKE_OUT],
                           "known_limits": [row["ex_date"].isoformat() for row in rulings if row["ruling"] == spy.KNOWN_LIMIT]},
               "the_record": {"file": RECORD_FILE, "address": entry["url"], "downloaded_at_utc": entry["downloaded_at_utc"], "sha256": entry["sha256"]},
               "the_comparison": {"file": COMPARED.name, "listed_rows": compared["held"]["listed_rows"], "agree": compared["held"]["agree"],
                                  "differ": len(compared["held"]["differ"]), "not_listed": [row["ex_date"] for row in compared["held"]["not_listed"]]},
               "bars": len(raw), "first": min(raw).isoformat(), "last": max(raw).isoformat(), "check": checked, "passes": checked["passes"]}
        results.write_new(OUT, out, default=str)       # the result is written BEFORE a line of it is printed
        guard.assert_scratch(paths.scratch_db())

    part = checked["c_every_listed_dividend_is_taken_out_once"]
    print(f"bars: {len(raw)}, {min(raw)} to {max(raw)} | listed {part['listed']} and {part['added_by_ruling']} by ruling: "
          f"{part['listed_in_the_span']} in the span, {part['read_once']} read as once")
    for row in checked["taken_out_by_ruling"]:
        print(f"   taken out {row['ex_date']}: {row['amount']} on a close of {row['close_before']}; {row['closes_changed']} closes before it "
              f"divided by {row['closes_before_divided_by']:.8f}")
    for row in part["known_limits"]:
        print(f"   known limit {row['ex_date']}: listed {row['listed']}, the series takes out {row['the_series_takes_out']:.4f}, "
              f"gap {row['gap_in_dollars']:.4f} ({row['gap_as_a_share_of_the_price']:.6%} of the price)")
    for name in spy.PARTS:
        print(f"   {name}: {'passes' if checked[name]['passes'] else 'DOES NOT PASS'}")
    print(f"   PASSES: {checked['passes']} | wrote {OUT.name}")
    return 0 if checked["passes"] else 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
