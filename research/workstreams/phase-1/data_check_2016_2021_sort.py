"""The differences the data check of WS00-H2016 found, SORTED INTO KINDS.
READING ONLY. NOTHING IS FIXED. (the owner, 10 Dec 2026, after the result: "look
into them, as data quality for Phase 2 (its discovery months are 2016 to
October 2021), not to revisit the test. Record first, before reading
anything: nothing found changes WS00-H2016's result; it stands as recorded,
with the data it ran on. Then sort the differences into kinds, reading only,
GEN first.") Written and committed before it is run.

THIS IS NOT THE TEST AND NOT A PART OF IT. It does not import the run script
(ws00_h2016_run.py) and calls no stage of it. It computes NO IC, NO t and NO
score, and joins no return to a score. WS00-H2016's result stands as
recorded, whatever is found here (registry ws-00.yaml,
after_the_result_of_ws00_h2016_10_dec_2026).

WHAT IS SORTED. The member holds at 21 trading days, on the months that pass
the gates (results/ws00_h2016_gates.json), whose total return from the fully
adjusted series (the returns door) differs from the return built from the
closes as traded and the lab's lists of events
(research.lab.event_returns): 656 of 33,917 for the S&P 500, in 38 names, and
481 of 26,283 for the S&P 400, in 37 names (results/ws00_h2016.json,
data_check_returns_from_events).

THEY ARE FOUND AGAIN HERE, by the data check's own rule, on the same files:
the same when the two differ by no more than what rounding two closes to half
a cent allows plus 0.01 of a point; a hold whose entry day and exit day are
not in one stretch is not compared. If what is found is not the result
file's, value for value (the holds compared, each count, what is not
compared and why, the names that differ, each name's rows, largest gap,
first month and kinds, and the holds that compare Alpaca with itself), STOP:
nothing is sorted and nothing is written. The comparison is
research.lab.h2016.same_but_for, with no tolerance.

HOW A HOLD IS SORTED: BY DAY, MECHANICALLY, by the rule of
event_returns_sort.py (8 Dec 2026; its day_readings is used as it is). NO
CAUSE IS CLAIMED AND NO COMPANY IS NAMED BEYOND ITS KEY. A kind is a label
for sorting, not a finding. For each traded day d of the hold after the
entry day:
  THE SERIES' STEP    (adjusted[d] / traded[d]) / (adjusted[d-1] /
                      traded[d-1]), on the closes the returns door hands
                      out: the fully adjusted closes WITH the lab's
                      corrections in them
  THE LISTED STEP     what the lab's lists multiply a holder's stake by on
                      day d: a split's factor, 1 / (1 - D / P) for a
                      dividend, one over the factor for a spin-off
and the day reads "agree", "THE SERIES STEPS, NOTHING LISTED (by under 1%,
by 1% to 10%, by 10% or more)", "LISTED, THE SERIES DOES NOT STEP (what is
listed)" or "BOTH STEP, BY DIFFERENT SIZES (what is listed)". A hold's kind
is the set of what its days read, leaving "agree" out; a hold with no such
day is "NO ONE DAY: the gap is spread over the hold".

WHAT IS WRITTEN BESIDE EACH DAY THAT DOES NOT AGREE, for the materiality rule
(the owner, 8 Dec 2026; the size is read from price levels, never from a return):
how far the two steps are apart, in percent of the listed step
(100 * |series step / listed step - 1|), and how many differing member holds
contain the day. Which of the two is right is NOT said here: that needs a
filing.

GEN FIRST. The key GEN is put first in what is written and printed, and is
read first.

THE LOCK. The returns door is asked for the purpose "existing_score". It
hands out a return entered before 1 September 2021 only because WS00-H2016
has a recorded result (research.lab.locks); with none it would refuse.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/data_check_2016_2021_sort.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_returns_check as check  # noqa: E402  (starts on the scratch database; the trading days and the allowance on top)
import event_returns_sort as by_day  # noqa: E402  (the rule a hold is sorted by: day_readings)

import csv  # noqa: E402
import json  # noqa: E402
from bisect import bisect_left  # noqa: E402
from collections import Counter  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, double_dividends, engine_pin, event_returns, h2016, locks, paths, prices, pull, results, returns, split_lists  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "data_check_2016_2021_sort.json"
RESULT = HERE / "results" / "ws00_h2016.json"
GATES = HERE / "results" / "ws00_h2016_gates.json"
INDEXES = ("sp500", "sp400")
PURPOSE = "existing_score"       # NOT "h2016": the test has run, and the door refuses that purpose now
FIRST_MONTH = "2016-01"
FIRST = "GEN"
A_POINT = 1.0                    # percentage points: "off by a point or more"
COMPARED_WITH_THE_RESULT = ("compared", "counts", "not_compared", "names_that_differ", "holds_that_compare_alpaca_with_itself",
                            "differences_by_name")


def rows_of(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> int:
    if not locks.h2016_recorded():
        print("STOP: WS00-H2016 has no recorded result. This script reads returns of 2016-2021 and is run only after it.")
        return 2
    files = prices.default_files()
    days = calendar.covered(check.trading_days(), last_price_day=prices.last_price_day(files))
    no_return = frozenset(prices.default_no_return_months())
    past = {row["key"]: row for row in rows_of(HERE.parent / "ws-00" / "past_members.csv") if row["status"] == "ok"}
    new = {row["key"]: row for row in rows_of(HERE / "new_members.csv")}
    ticker_of = h2016.ticker_of(past, new)
    fixes = split_lists.read_fixes(files.fixes)
    engine_factors = prices.spin_off_factors(files.spin_off_factors)
    no_list = prices.read_no_list(files.no_list)
    saved = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", check.DIVIDENDS)).read_text(encoding="utf-8"))
    dividends = event_returns.dividends_by_symbol(saved["rows"], counted_once=double_dividends.counted_once(double_dividends.read_table(files.dividends_twice)))
    gates = json.loads(GATES.read_text(encoding="utf-8"))["indexes"]
    theirs = json.loads(RESULT.read_text(encoding="utf-8"))["indexes"]

    stretches_of: dict[str, list] = {}

    def load_total(key: str) -> list:
        if key not in stretches_of:
            try:
                stretches_of[key] = prices.stretches_for(key, files, adjusted="all")
            except (ValueError, FileNotFoundError):
                stretches_of[key] = []
        return stretches_of[key]

    loaded: dict[str, dict | None] = {}

    def name(key: str):
        if key not in loaded:
            stretches = load_total(key)
            if not stretches:
                loaded[key] = None
            else:
                spin = event_returns.spin_off_factors(fixes.get(key, []), engine=engine_factors.get(key, {}), no_list=no_list.get(key, []))
                symbol = ticker_of(key)
                loaded[key] = {"stretches": stretches, "raw": pd.Series({day: close for day, close, _ in prices.own_bars(key, files)}),
                               "splits": prices.share_splits(key, files), "spin_offs": spin["factors"],
                               "alpacas_own": spin["from_alpacas_own_series"], "dividends": dividends.get(symbol, []),
                               "dividend_symbol": symbol, "dividends_listed_under_the_symbol": len(dividends.get(symbol, []))}
        return loaded[key]

    rows, found, same = [], {}, {}
    for index in INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        months = [calendar.Month(label, check.the_day(as_of), check.the_day(entry))
                  for label, as_of, entry in sorted({(row.month, row.as_of, row.entry) for row in table.itertuples()})]
        members = {label: sorted(found_rows["key"]) for label, found_rows in table.groupby("month", sort=True)}
        passing = set(gates[index]["gates"]["passing"])
        counted = h2016.months_that_count([month for month in months if month.label >= FIRST_MONTH], days, h2016.STEP, h2016.STORED_WINDOW_STARTS[index])
        counted = [month for month in counted if month.label in passing]
        frame = pd.DataFrame([{"month": month.label, "entry": month.entry, "universe": index, "key": key}
                              for month in counted for key in h2016.companies_of(members[month.label])], columns=["month", "entry", "universe", "key"])
        got_returns = returns.for_members(frame, load_total, days, h2016.STEP, purpose=PURPOSE, no_return=no_return)

        counts, not_compared, differing, alpaca_with_itself = Counter(), Counter(), {}, []
        for month, entry, key, ret in zip(frame["month"], frame["entry"], frame["key"], pd.to_numeric(got_returns["return_pct"], errors="coerce")):
            if ret != ret:
                continue
            ret = float(ret)
            got = name(key)
            if got is None:
                not_compared["no price series"] += 1
                continue
            exit_day = days[bisect_left(days, entry) + h2016.STEP]
            stretch = next((s for s in got["stretches"] if entry in s["closes"].index), None)
            if stretch is None or exit_day not in stretch["closes"].index:
                not_compared["no own bar on the entry day or the exit day in one stretch"] += 1
                continue
            try:
                built = event_returns.total_return(got["raw"], entry, exit_day, dividends=got["dividends"], splits=got["splits"], spin_offs=got["spin_offs"])
            except ValueError as exc:
                not_compared["an event on a day with no bar: " + str(exc)[:50]] += 1
                continue
            if built is None:
                not_compared["no return from events"] += 1
                continue
            in_hold = [what for what, events in (("dividend", got["dividends"]), ("split", got["splits"]), ("spin-off", got["spin_offs"]))
                       if any(entry < day <= exit_day for day, _ in events)]
            kind = "an event in the hold" if in_hold else "no event in the hold"
            if any(entry < day <= exit_day for day in got["alpacas_own"]):
                alpaca_with_itself.append(f"{key} {month}")
            a, b = float(stretch["closes"][entry]), float(stretch["closes"][exit_day])
            allowed = (0.005 / a + 0.005 / b) * (1 + abs(ret) / 100.0) * 100.0 + check.ON_TOP
            gap = abs(built - ret)
            if gap <= allowed:
                counts[f"the same to rounding, {kind}"] += 1
                continue
            counts[f"a difference, {kind}"] += 1
            item = differing.setdefault(key, {"rows": 0, "largest": 0.0, "first_month": month, "kinds": Counter()})
            item["rows"] += 1
            item["largest"] = round(max(item["largest"], gap), 4)
            item["kinds"][", ".join(in_hold) or "no event"] += 1
            readings = by_day.day_readings(got, stretch, entry, exit_day)
            for reading in readings:
                reading["apart_pct_of_the_listed_step"] = round(abs(reading["the_series_step"] / reading["the_listed_step"] - 1.0) * 100.0, 4)
            rows.append({"index": index, "key": key, "month": month, "entry": entry.isoformat(), "exit": exit_day.isoformat(),
                         "the_door": round(ret, 4), "from_events": round(built, 4), "gap": round(gap, 4), "allowed": round(allowed, 4),
                         "events_in_the_hold": ", ".join(in_hold) or "no event",
                         "kind": " + ".join(sorted({reading["reads"] for reading in readings})) or "NO ONE DAY: the gap is spread over the hold",
                         "days": readings})
        for item in differing.values():
            item["kinds"] = dict(item["kinds"])
        found[index] = {"compared": int(sum(counts.values())), "counts": dict(counts), "not_compared": dict(not_compared),
                        "names_that_differ": len(differing),
                        "holds_that_compare_alpaca_with_itself": {"rows": len(alpaca_with_itself), "which": alpaca_with_itself},
                        "differences_by_name": differing}
        its = theirs[index]["data_check_returns_from_events"]
        its = {part: ({k: v for k, v in its[part].items() if k != "what"} if part == "holds_that_compare_alpaca_with_itself" else its[part])
               for part in COMPARED_WITH_THE_RESULT}
        same[index] = h2016.same_but_for(json.loads(json.dumps(found[index])), its, ())
        print(f"{index}: {len(counted)} months, {len(frame)} member holds asked for | compared {found[index]['compared']}, "
              f"differing {sum(item['rows'] for item in differing.values())} in {len(differing)} names | against the result file: "
              f"{same[index]['values_compared']} values, {len(same[index]['differences'])} differences", flush=True)
    if not all(same[index]["the_same"] for index in INDEXES):
        for index in INDEXES:
            for line in same[index]["differences"][:20]:
                print(f"   {index}: {line}")
        print("STOP: what is found is not the result file's. Nothing is sorted and nothing is written.")
        return 2

    by_name: dict[tuple, dict] = {}
    for row in rows:
        item = by_name.setdefault((row["index"], row["key"]), {"index": row["index"], "key": row["key"], "rows": 0, "largest": 0.0, "kinds": Counter(),
                                                               "first_month": row["month"], "last_month": row["month"], "days": {}})
        item["rows"] += 1
        item["largest"] = max(item["largest"], row["gap"])
        item["kinds"][row["kind"]] += 1
        item["last_month"] = max(item["last_month"], row["month"])
        for reading in row["days"]:
            day = item["days"].setdefault(reading["day"], {**{k: reading[k] for k in ("reads", "the_series_step", "the_listed_step", "listed",
                                                                                     "dividend_a_share", "apart_pct_of_the_listed_step")},
                                                           "differing_member_holds_that_contain_it": 0})
            day["differing_member_holds_that_contain_it"] += 1
    names = []
    for (index, key), item in by_name.items():
        got = loaded[key]
        names.append({**item, "kinds": dict(item["kinds"]), "distinct_days": len(item["days"]), "days": dict(sorted(item["days"].items())),
                      "largest_day_apart_pct": max((day["apart_pct_of_the_listed_step"] for day in item["days"].values()), default=None),
                      "dividends_matched_by_the_symbol": got["dividend_symbol"], "dividends_listed_under_that_symbol": got["dividends_listed_under_the_symbol"]})
    names.sort(key=lambda item: (item["key"] != FIRST, -item["largest"]))
    big = [item for item in names if item["largest"] >= A_POINT]
    small = [item for item in names if item["largest"] < A_POINT]

    def tally(group: list[dict]) -> dict:
        kinds = Counter()
        for item in group:
            for kind, count in item["kinds"].items():
                kinds[kind] += count
        return dict(kinds.most_common())

    by_kind_names: dict[str, list] = {}
    for item in names:
        main_kind = max(item["kinds"], key=item["kinds"].get)
        by_kind_names.setdefault(main_kind, []).append(f"{item['key']} ({item['index']}, {item['rows']} rows, largest {item['largest']})")
    result = {
        "run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
        "what_this_is": "the holds the data check of WS00-H2016 found to differ, sorted into kinds by day, mechanically; a kind is a label for "
                        "sorting, not a finding; nothing is fixed; not the test and not a part of it: WS00-H2016's result stands as recorded",
        "purpose_asked_of_the_returns_door": PURPOSE,
        "found_again": {index: {"the_same_as_the_result_file": same[index]["the_same"], "values_compared": same[index]["values_compared"],
                                "compared": found[index]["compared"], "counts": found[index]["counts"], "not_compared": found[index]["not_compared"],
                                "names_that_differ": found[index]["names_that_differ"]} for index in INDEXES},
        "rows": len(rows), "names": len(names),
        "rows_by_kind": dict(Counter(row["kind"] for row in rows).most_common()),
        "rows_by_kind_by_index": {index: dict(Counter(row["kind"] for row in rows if row["index"] == index).most_common()) for index in INDEXES},
        "first": [item for item in names if item["key"] == FIRST],
        "names_off_by_a_point_or_more": {"names": len(big), "rows": sum(item["rows"] for item in big), "rows_by_kind": tally(big), "each": big},
        "smaller_names": {"names": len(small), "rows": sum(item["rows"] for item in small), "rows_by_kind": tally(small), "each": small},
        "names_by_their_main_kind": by_kind_names, "each_row": sorted(rows, key=lambda row: (row["key"] != FIRST, row["index"], row["key"], row["month"])),
    }
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"rows {len(rows)} | names {len(names)} (a key in both indexes counts twice): {len(big)} off by a point or more "
          f"({result['names_off_by_a_point_or_more']['rows']} rows), {len(small)} smaller ({result['smaller_names']['rows']} rows)")
    for kind, count in result["rows_by_kind"].items():
        print(f"   {count:4d} rows  {kind}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
