"""A dividend Alpaca lists at an amount different from the filing: what the
series carries on the day, what one dividend of the FILED amount would take
out, and what putting the filed amount in would touch. (the owner, 12 Dec 2026:
"MAC: a general rule, recorded first: where Alpaca lists a dividend at an
amount different from the filing, and the filing is cited, the filed amount
is used. MAC's 21 April 2020: $0.50.") Written and committed before it is
run. NOTHING IS FIXED HERE: no table and no series is changed.

THE DAYS are written below, in DAYS, each with the filing's sentence. There
is one: MAC, 21 April 2020. The rule is general and is used for this day
only: no other day is looked for (research/CHANGELOG.md, 12 Dec 2026, "a
morning session, 10:08am", point 4).

FOR EACH DAY, and anything else STOPS the script:
  - the sentence that gives the amount must be IN the saved document it
    names, all white space taken out of both (big_steps_terms
    .in_the_document), and the filed amount must be a figure of that
    sentence;
  - the day must be one of the key's own traded days with an own bar before
    it;
  - Alpaca's first list must hold, under the symbol on the day, rows that
    add up to the listed amount written here, and that amount must differ
    from the filed one.

WHAT IS MEASURED, price levels only:
  THE STEP        what the fully adjusted series takes out on the day
                  (research.lab.prices.series_step)
  AS LISTED       what the list's rows would take out, each at the key's own
                  close as traded the day before: one dividend of their sum,
                  and each row in turn (their product)
  AS FILED        ONE dividend of the filed amount at that close
                  (research.lab.double_dividends.once)
  THE FIX         the fully adjusted closes before the day would be
                  multiplied by THE STEP over AS FILED: what Alpaca took out
                  is put back and one dividend of the filed amount is taken
                  out. The split-adjusted closes carry no dividend.
  TOO HIGH BY     THE STEP over AS FILED, less one, in percent: how far the
                  series' return across the day is above the filed one.

WHAT A FIX WOULD TOUCH, members only, by the calendar (the rule of
other_companys_dividends.py): the member months whose hold of 21, 63, 126 or
252 trading days has the day after its entry day and on or before its last
day, split into discovery, validation and lockbox by the month's entry.

Price LEVELS only. No return, no score. No call: the whole run is inside
research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/dividends_at_the_filed_amount_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import big_steps_terms as checked  # noqa: E402  (starts on the scratch database; its main() is not run)
import other_companys_dividends as base  # noqa: E402  (its main() is not run)

import json  # noqa: E402
from bisect import bisect_left  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, paths, prices, pull, results  # noqa: E402
from research.lab import double_dividends as dd  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "dividends_at_the_filed_amount_check.json"
HOLDS, INDEXES = base.HOLDS, base.INDEXES
DAYS = (
    {"key": "MAC", "symbol": "MAC", "ex_day": "2020-04-21", "listed_rate": 1.90, "filed_rate": 0.50, "filed_as_written": "0.50",
     "filer": "0000912242", "accession": "0000912242-20-000007", "document": "mac-20200331.htm",
     "says": "On March 16, 2020, the Company announced a dividend/distribution of $ 0.50 per share for common stockholders and OP Unit "
             "holders of record on April 22, 2020.",
     "also_says": "The cash component of the dividend will not exceed 20 % in aggregate, or $ 0.10 per share."},
)


def main() -> int:
    first = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", base.FIRST_LIST)).read_text(encoding="utf-8"))["rows"]
    files = prices.default_files()
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    market = calendar.covered(all_days, last_price_day=prices.last_price_day(files))
    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}

    each, problems = [], []
    for one in DAYS:
        key, day = one["key"], date.fromisoformat(one["ex_day"])
        where = f"{key} {one['ex_day']}"
        in_document = checked.in_the_document(one["filer"], one["accession"], one["document"], one["says"])
        also = checked.in_the_document(one["filer"], one["accession"], one["document"], one["also_says"]) if one.get("also_says") else None
        if not in_document or one["filed_as_written"] not in one["says"]:
            problems.append(f"{where}: the sentence is not in its saved document, or the filed amount is not a figure of it")
        listed = [float(row["rate"]) for row in first if row["symbol"] == one["symbol"] and str(row["ex_date"])[:10] == one["ex_day"]]
        if not listed or abs(sum(listed) - one["listed_rate"]) > 1e-9 or abs(one["listed_rate"] - one["filed_rate"]) < 1e-9:
            problems.append(f"{where}: the list holds {listed} under the symbol that day; written here {one['listed_rate']}, filed {one['filed_rate']}")
        step = prices.series_step(key, day, files)
        if step is None:
            problems.append(f"{where}: not one of the key's own traded days, or no own bar before it")
            continue
        close = step["close_as_traded_the_day_before"]
        as_filed = dd.once(close, one["filed_rate"])
        in_turn = 1.0
        for rate in listed:
            in_turn *= dd.once(close, rate)
        touched = {}
        for index in INDEXES:
            mine = members[index][members[index]["key"] == key]
            by_hold = {}
            for hold in HOLDS:
                counts = {"discovery": 0, "validation": 0, "lockbox": 0}
                for got in mine.itertuples():
                    entry = base.the_day(got.entry)
                    at = bisect_left(market, entry)
                    if at + hold < len(market) and entry < day <= market[at + hold]:
                        counts[base.split_of(str(got.month))] += 1
                by_hold[str(hold)] = counts
            touched[index] = {"member_months_of_the_key": int(len(mine)), "by_hold": by_hold}
        held = step["fully_adjusted_step"]
        got = prices._load({"first": files.first, "earlier": files.earlier}[step["piece"]], "all", key)
        adjusted = {date.fromisoformat(row[0]): float(row[1]) for row in got["rows"] if row[1]}
        rounding = dd.allowed(close, adjusted[step["the_day_before"]], step["close_as_traded_on_the_day"], adjusted[day])
        each.append({"key": key, "symbol": one["symbol"], "ex_day": one["ex_day"], "the_day_before": step["the_day_before"],
                     "close_as_traded_the_day_before": close, "the_lists_rows_that_day": listed, "listed_rate": one["listed_rate"],
                     "filed_rate": one["filed_rate"], "accession": one["accession"], "says": one["says"], "sentence_in_its_document": in_document,
                     "also_says": one.get("also_says"), "also_in_its_document": also,
                     "the_series_step": held, "the_split_adjusted_step": step["split_adjusted_step"],
                     "as_listed_one_dividend_of_the_sum": dd.once(close, one["listed_rate"]) if one["listed_rate"] < close else None,
                     "as_listed_each_row_in_turn": in_turn,
                     "the_step_off_each_row_in_turn_pct": 100.0 * abs(held / in_turn - 1.0),
                     "rounding_allows_pct": 100.0 * rounding,
                     "as_filed_one_dividend": as_filed, "the_fix_multiplies_the_closes_before_the_day_by": held / as_filed,
                     "too_high_by_pct": 100.0 * (held / as_filed - 1.0), "what_a_fix_would_touch": touched,
                     "row_for_a_table": {"key": key, "symbol": one["symbol"], "ex_day": one["ex_day"], "listed_rate": one["listed_rate"],
                                         "filed_rate": one["filed_rate"], "the_series_step": round(held, 6), "accession": one["accession"],
                                         "says": one["says"]}})
    if problems:
        print(f"STOP: {problems}. Nothing is written.")
        return 2
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "price levels (the adjusted close against the close as traded on the same day, on two days) and a "
                                            "count from days; no return, score or IC; nothing is fixed here",
                            "days": len(each), "each": each}, default=str)
    guard.assert_scratch(paths.scratch_db())
    for item in each:
        print(f"   {item['key']:5s} {item['ex_day']} close the day before {item['close_as_traded_the_day_before']} | the list's rows {item['the_lists_rows_that_day']} "
              f"(sum {item['listed_rate']}) | filed {item['filed_rate']} ({item['accession']}), the sentence in its document: {item['sentence_in_its_document']} | "
              f"the series' step {item['the_series_step']:.6f} | as listed, each row in turn {item['as_listed_each_row_in_turn']:.6f} (off "
              f"{item['the_step_off_each_row_in_turn_pct']:.4f}%, rounding allows {item['rounding_allows_pct']:.4f}%) | as filed {item['as_filed_one_dividend']:.6f} | "
              f"the fix multiplies by {item['the_fix_multiplies_the_closes_before_the_day_by']:.6f} | too high by {item['too_high_by_pct']:.2f}%")
        for index in INDEXES:
            got = item["what_a_fix_would_touch"][index]
            print(f"         {index}: member months of the key {got['member_months_of_the_key']} | " + "; ".join(
                f"{hold}d {sum(counts.values())} months {list(counts.values())}" for hold, counts in got["by_hold"].items()))
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
