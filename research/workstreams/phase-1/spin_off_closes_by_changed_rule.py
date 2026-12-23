"""The saved answers for Brighthouse and Dow, judged again by the rule for
bars before the listed day AS THE OWNER CHANGED IT on the night of 8 Dec 2026:
"Bars with no volume never count (the padded-bar rule). The limit for bars
with volume is 20 trading days. Dow and Brighthouse use the listed day's
close." (registry phase-1.yaml, decisions_added_8_dec_2026_night.) Written
and committed before it is run. NO CALL: every answer was saved on 7 and 8
Dec, and the whole run is inside research.lab.pull.no_network().

THE EVENTS, by the rule research.lab.spin_off_rules.a_new_listing (tested):
  MET   7 August 2017    Brighthouse (BHF), 1 for 11
  DD and DWDP, 2 April 2019   Dow (DOW), 1 for 3
and, judged again beside them to show that the changed rule leaves them as
they were: EBS, 1 August 2016 (Aptevo) and CUZ, 7 October 2016 (New Parkway).

THE FACTOR is the engine's own (research.lab.split_lists.spin_off_factor):
parent's close / (parent's close + rate x the company's close), closes as
traded on the listed day, the parent's from the lab's own file. An event that
fails the check has NO factor and is listed with why.

SEEN BEFORE THIS WAS WRITTEN (results/spin_off_closes_by_rule.json, 6:16pm):
Brighthouse's bars begin 15 trading days before its listed day, 14 of the 15
with volume; Dow has a bar on each of the 21 trading days its answer reaches
back, none with volume; the listed day's close would give factors 0.57% and
1.77% from the series' own.

SAID WITH IT: the saved answers reach back 30 calendar days. A bar with
volume further back than that is not in them.

NOTHING IS APPLIED TO ANY SERIES and no row of the table is changed here.
Closes on single days. No return, no score.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/spin_off_closes_by_changed_rule.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
from datetime import date  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import calendar, engine_pin, prices, results, split_lists  # noqa: E402
from research.lab import spin_off_rules as rules  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "spin_off_closes_by_changed_rule.json"
EARLIER = HERE / "results" / "spin_off_closes_by_rule.json"
FIXES = HERE / "split_list_fixes.csv"
FIRST_PULL, SECOND_PULL = "phase1_spin_off_closes", "phase1_spin_off_closes_by_rule"
# (parent's key, the day, the symbol, where its terms are)
NEWLY_COVERED = (("MET", "2017-08-07", "BHF", "spin_off_terms_as_is.csv"), ("DD", "2019-04-02", "DOW", "spin_off_terms_as_is.csv"),
                 ("DWDP", "2019-04-02", "DOW", "spin_off_terms_as_is.csv"))
SHOWN_AGAIN = (("EBS", "2016-08-01", "APVO", "spin_off_terms.csv"), ("CUZ", "2016-10-07", "PKY", "spin_off_terms_as_is.csv"))


def rows_of(name: str) -> list[dict]:
    with open(HERE / name, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def market_days() -> list[date]:
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))          # the market's trading DAYS only; no price is read
    days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    return calendar.covered(days, last_price_day=prices.last_price_day(prices.default_files()))


def judged(key: str, day: str, symbol: str, table: str, days: list, files, fixes: dict) -> dict:
    found = [row for row in rows_of(table) if row["key"] == key and row["day"] == day and row["new_symbol"] == symbol]
    if len(found) != 1 or not found[0]["rate_accession"] or not found[0]["symbol_accession"]:
        raise RuntimeError(f"{key} {day} {symbol}: not one cited row in {table}")
    rate, at = split_lists._ratio(found[0]["rate_per_share_after_the_day"]), date.fromisoformat(day)
    first = json.loads(paths.must_exist(paths.raw("alpaca", FIRST_PULL, f"{symbol}.json")).read_text(encoding="utf-8"))["rows"]
    second = json.loads(paths.must_exist(paths.raw("alpaca", SECOND_PULL, f"{symbol}.second.json")).read_text(encoding="utf-8"))["rows"]
    check = rules.a_new_listing(first, second, at, days)
    parent = {d: close for d, close, _ in prices.own_bars(key, files)}.get(at)
    factor = split_lists.spin_off_factor(parent, [(rate, check["close_on_the_day"])]) if check["passes"] and parent else None
    fix = fixes[(key, day)]
    listed = float(fix["list_factor"])
    compared = listed > 1.0                              # a listed factor under 1 was ruled a false one on 7 Dec: nothing to compare with
    return {"key": key, "day": day, "symbol": symbol, "rate": rate, "rate_in_the_filing": found[0]["rate"], "rate_accession": found[0]["rate_accession"],
            "symbol_accession": found[0]["symbol_accession"], "the_table_now": fix["price_series"], "parents_close_on_the_day": parent,
            "the_companys_bar_on_the_day": check["bar"], "the_check": {k: v for k, v in check.items() if k != "bar"},
            "the_engines_spin_off_factor": factor, "list_factor": listed,
            "the_engines_factor_times_the_list_factor": factor * listed if factor is not None and compared else None,
            "gap": rules.gap(factor, listed) if factor is not None and compared else None}


def main() -> int:
    days, files = market_days(), prices.default_files()
    with open(FIXES, encoding="utf-8", newline="") as handle:
        fixes = {(row["key"], row["day"]): row for row in csv.DictReader(handle)}
    earlier = {(row["key"], row["day"]): row.get("the_engines_spin_off_factor") for row in json.loads(EARLIER.read_text(encoding="utf-8"))["each"]}
    each = [judged(*event, days, files, fixes) for event in NEWLY_COVERED]
    again = []
    for event in SHOWN_AGAIN:
        row = judged(*event, days, files, fixes)
        row["the_engines_factor_by_the_rule_of_6_16pm"] = earlier.get((row["key"], row["day"]))
        row["unchanged"] = row["the_engines_spin_off_factor"] == row["the_engines_factor_by_the_rule_of_6_16pm"]
        again.append(row)
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring and registry phase-1.yaml (decisions_added_8_dec_2026_night), "
                                                               "both committed before the run",
                            "what_this_is": "saved answers judged again by the changed rule, with no call; nothing is applied to a series and no "
                                            "row of the table is changed",
                            "events": len(each), "with_a_factor": sum(row["the_engines_spin_off_factor"] is not None for row in each),
                            "no_factor": [(row["key"], row["day"], row["the_check"]["why_not"]) for row in each if row["the_engines_spin_off_factor"] is None],
                            "each": each, "shown_again_and_unchanged": again}, default=str)
    guard.assert_scratch(paths.scratch_db())
    for row in each + again:
        bar, early = row["the_companys_bar_on_the_day"], row["the_check"]["early"]
        note = (f"bars with volume before the day {early['bars_before_the_listed_day']} (furthest {early['trading_days_before_the_listed_day']} "
                f"trading days), with no volume {early['bars_with_no_volume_before_the_listed_day']}")
        if row["the_engines_spin_off_factor"] is None:
            print(f"   {row['key']:5s} {row['day']} {row['symbol']:5s} {note} | NO FACTOR: {row['the_check']['why_not']}")
            continue
        gap = f"gap {100 * row['gap']:.2f}%" if row["gap"] is not None else "no series' own factor to compare with"
        print(f"   {row['key']:5s} {row['day']} parent {row['parents_close_on_the_day']} | {row['symbol']} close {bar['close']} x {row['rate']:.4f} | {note} | "
              f"the engine's factor {row['the_engines_spin_off_factor']:.4f} | {gap}"
              + (f" | unchanged: {row['unchanged']}" if "unchanged" in row else ""))
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
