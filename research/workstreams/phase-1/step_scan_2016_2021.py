"""THE STEP SCAN OF JANUARY 2016 TO AUGUST 2021. PRICE LEVELS ONLY: NO RETURN.
(the owner, 8 Dec 2026: "Also run the same step scan on January 2016 to August
2021, price levels only (the adjusted close against the as-traded close, no
return): list every step of 10% or more with nothing in the lists.") Written
and committed before it is run.

WHY. On the 2021-26 months the returns built from the lab's lists of events
differ from the fully adjusted series on 403 rows, and on 25 of them the
adjusted series steps by 10% or more on a day where the lists hold nothing
(results/event_returns_sort.json). WS00-H2016 runs on January 2016 to August
2021, where no return may be computed yet. This looks for the same thing
there without one.

WHAT IS SCANNED. Every key that is a member of either index in a month
entered from January 2016 to August 2021 (the lab's membership), on every
traded day d of its own bars from 4 January 2016 to 31 August 2021, inside
one stretch of its fully adjusted series.

THE RULE IS THE SORT'S OWN (event_returns_sort.day_readings), day by day:
  THE ADJUSTED SERIES' STEP  (adjusted[d] / traded[d]) / (adjusted[d-1] /
                             traded[d-1])
  THE LISTED STEP            what the lab's lists multiply a stake by on d: a
                             split's factor, 1 / (1 - D / P) for a dividend,
                             one over the factor for a spin-off
with the sort's own allowance for rounding. THIS IS A RATIO OF PRICE LEVELS:
adjusted[d] / traded[d] is two closes of the same day. No close is divided by
an earlier close of the same series, the returns door is not opened, and no
return, score or IC is computed.

WHAT IS LISTED: every day where THE SERIES STEPS BY 10% OR MORE AND NOTHING
IS LISTED, with the step, the closes as traded and adjusted on the two days,
whether the key was a member of each index in that calendar month, and
anything the lists hold under the key within 7 days either side (a day that
is merely out by one is not the same as nothing).

COUNTED BESIDE IT, no reading taken: the days where the series steps with
nothing listed by under 1% and by 1% to 10%; the days where both step and the
two sizes differ by 10% or more; the keys with no bars to scan, each named.
A dividend is matched by the key's symbol (ws-00/past_members.csv), as in the
sort; that is said beside every count.

NOTHING IS FIXED AND NO CAUSE IS CLAIMED. No call of any kind: the whole run
is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/step_scan_2016_2021.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_returns_sort as sort  # noqa: E402  (starts on the scratch database through the check; day_readings is the rule)

import csv  # noqa: E402
import json  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import engine_pin, event_returns, paths, prices, pull, results, split_lists  # noqa: E402
from research.lab0 import guard  # noqa: E402

check = sort.check
HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "step_scan_2016_2021.json"
FIRST_DAY, LAST_DAY = date(2016, 1, 4), date(2021, 8, 31)
FIRST_MONTH, LAST_MONTH = "2016-01", "2021-08"
BIG = 0.10
NEAR = timedelta(days=7)
NOTHING_LISTED = "THE SERIES STEPS, NOTHING LISTED"
BOTH = "BOTH STEP, BY DIFFERENT SIZES"


def main() -> int:
    files = prices.default_files()
    fixes = split_lists.read_fixes(files.fixes)
    engine_factors = prices.spin_off_factors(files.spin_off_factors)
    saved = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", check.DIVIDENDS)).read_text(encoding="utf-8"))
    dividends = event_returns.dividends_by_symbol(saved["rows"])
    with open(HERE.parent / "ws-00" / "past_members.csv", encoding="utf-8", newline="") as handle:
        ticker_of = {row["key"]: row["ticker"] for row in csv.DictReader(handle)}

    member_months: dict[str, dict[str, set]] = {}
    for index in ("sp500", "sp400"):
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        table = table[(table["month"] >= FIRST_MONTH) & (table["month"] <= LAST_MONTH)]
        for key, month in zip(table["key"], table["month"]):
            member_months.setdefault(key, {"sp500": set(), "sp400": set()})[index].add(month)
    keys = sorted(member_months)
    print(f"keys that are members in a month entered {FIRST_MONTH} to {LAST_MONTH}: {len(keys)}", flush=True)

    sizes, both_big, no_bars, listed_big = Counter(), [], [], []
    scanned = {"keys": 0, "stretches": 0, "days": 0}
    for key in keys:
        try:
            stretches = prices.stretches_for(key, files)
            raw = pd.Series({day: close for day, close, _ in prices.own_bars(key, files)})
        except Exception as exc:  # noqa: BLE001 - named in the result
            no_bars.append({"key": key, "why": f"{type(exc).__name__}: {str(exc)[:120]}"})
            continue
        spin = event_returns.spin_off_factors(fixes.get(key, []), engine=engine_factors.get(key, {}))
        symbol = ticker_of.get(key, key)
        got = {"raw": raw, "splits": prices.share_splits(key, files), "spin_offs": spin["factors"], "alpacas_own": set(spin["from_alpacas_own_series"]),
               "dividends": dividends.get(symbol, [])}
        listed_days = ([(day, "a split") for day, _ in got["splits"]] + [(day, "a spin-off") for day, _ in dict(got["spin_offs"]).items()]
                       + [(day, "a dividend") for day, _ in got["dividends"]])
        any_days = False
        for stretch in stretches:
            days = [day for day in stretch["closes"].index if FIRST_DAY <= day <= LAST_DAY and day in raw.index]
            if len(days) < 2:
                continue
            any_days = True
            scanned["stretches"] += 1
            scanned["days"] += len(days) - 1
            before_of = dict(zip(days[1:], days))
            for reading in sort.day_readings(got, stretch, days[0], days[-1]):
                day = date.fromisoformat(reading["day"])
                series_step, listed_step = reading["the_series_step"], reading["the_listed_step"]
                if reading["reads"].startswith(NOTHING_LISTED):
                    size = sort.size_of(series_step)
                    sizes[size] += 1
                    if abs(series_step - 1.0) >= BIG:
                        before = before_of[day]
                        listed_big.append({
                            "key": key, "day": reading["day"], "the_series_step": series_step, "one_over_it": round(1.0 / series_step, 6),
                            "the_day_before": before.isoformat(),
                            "close_as_traded": [float(raw[before]), float(raw[day])],
                            "close_adjusted": [float(stretch["closes"][before]), float(stretch["closes"][day])],
                            "member_that_month": {index: f"{day:%Y-%m}" in months for index, months in member_months[key].items()},
                            "the_lists_hold_within_7_days": sorted({f"{what} on {found}" for found, what in listed_days if abs(found - day) <= NEAR}),
                            "dividends_listed_under_the_symbol": len(got["dividends"]), "symbol": symbol})
                elif reading["reads"].startswith(BOTH) and abs(series_step / listed_step - 1.0) >= BIG:
                    both_big.append({"key": key, "day": reading["day"], "the_series_step": series_step, "the_listed_step": listed_step,
                                     "listed": reading["listed"]})
        if any_days:
            scanned["keys"] += 1
        else:
            no_bars.append({"key": key, "why": "no stretch with two traded days in the span"})

    listed_big.sort(key=lambda row: (row["day"], row["key"]))
    in_a_member_month = [row for row in listed_big if any(row["member_that_month"].values())]
    result = {
        "run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
        "what_this_is": "a scan of price levels (the adjusted close against the close as traded), day by day; no return, score or IC is "
                        "computed; nothing is fixed and no cause is claimed",
        "span": [FIRST_DAY.isoformat(), LAST_DAY.isoformat()], "member_months": [FIRST_MONTH, LAST_MONTH],
        "keys_that_are_members_in_the_span": len(keys), "scanned": scanned,
        "the_series_steps_nothing_listed_days_by_size": dict(sizes),
        "steps_of_10pct_or_more_with_nothing_listed": {"days": len(listed_big), "keys": len({row["key"] for row in listed_big}),
                                                       "in_a_month_the_key_was_a_member": len(in_a_member_month),
                                                       "keys_in_a_member_month": len({row["key"] for row in in_a_member_month}),
                                                       "each": listed_big},
        "both_step_and_the_sizes_differ_by_10pct_or_more": {"days": len(both_big), "each": both_big},
        "keys_with_no_bars_to_scan": {"keys": len(no_bars), "each": no_bars},
        "said_with_it": "a dividend is matched by the key's symbol (ws-00/past_members.csv), as in the sort",
    }
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"scanned {scanned} | keys with no bars to scan: {len(no_bars)}")
    print(f"the series steps with nothing listed, days by size: {dict(sizes)}")
    print(f"STEPS OF 10% OR MORE WITH NOTHING LISTED: {len(listed_big)} days, {result['steps_of_10pct_or_more_with_nothing_listed']['keys']} keys; "
          f"in a month the key was a member: {len(in_a_member_month)} days")
    for row in listed_big:
        member = "+".join(index for index, held in row["member_that_month"].items() if held) or "not a member that month"
        print(f"   {row['key']:6s} {row['day']} step {row['the_series_step']:.4f} | traded {row['close_as_traded']} adjusted {row['close_adjusted']} | "
              f"{member} | near: {row['the_lists_hold_within_7_days']}")
    print(f"both step and the sizes differ by 10% or more: {len(both_big)} days {[(row['key'], row['day']) for row in both_big]}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
