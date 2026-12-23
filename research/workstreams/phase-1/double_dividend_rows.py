"""A dividend that Alpaca's list holds TWICE on one ex-day: does the fully
adjusted series carry it once or twice? A SCAN OF PRICE LEVELS, found while
reading AIV's day of 3 November 2020 (the owner, 8 Dec 2026: "read the seven steps
and AIV in filings before the test"). Written and committed before it is run.

WHAT WAS SEEN BEFORE THIS WAS WRITTEN (8 Dec 2026, from the saved list and
AIV's two closes, no call): the list of cash dividends holds Aimco's special
dividend of 8.20 a share twice for the ex-day 3 November 2020, once under
each of two CUSIPs. Aimco's own filing declares one (0001193125-20-274940).
The series' step that day, 1.8025, is not one dividend's (32.12 / (32.12 -
8.20) = 1.3428) and is near that figure squared (1.8032). A count of the
list: 41 symbol-days hold two rows with one rate under two CUSIPs, and 4
hold two rows with one rate under one CUSIP. No other step had been read.

WHAT IS MEASURED, for every symbol-day of the saved list (2016 to 30 November
2026) that holds more than one row with ONE rate, where the lab has the
symbol's own bars on the ex-day and on its own traded day before:
  THE SERIES' STEP   (adjusted close / close as traded) on the ex-day over
                     the same on the day before, from the lab's own files,
                     fully adjusted: what the series takes out on the day
  ONCE               close as traded the day before / (that close - the rate)
  TWICE              ONCE squared, for a pair of rows (to the power of the
                     rows, for more)
  It READS AS ONCE where the step is within 0.3% of ONCE and nearer it than
  TWICE; AS EVERY ROW where within 0.3% of TWICE and nearer it; else NEITHER.
  0.3% is a tenth of the smallest gap between ONCE and TWICE worth telling
  apart (a dividend of 3% of the price); a pair whose ONCE and TWICE are
  less than 0.6% apart is "too small to tell".
A day with a split of the name's own on it is listed apart, not read.
Whether the key was an index member that month is shown.

LEVELS ONLY. Two series on the same day, on two days: no close is divided by
an earlier close of the same series, the returns door is not opened, and no
return, score or IC is computed. NOTHING IS FIXED. No call: the whole run is
inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/double_dividend_rows.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import engine_pin, prices, results  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "double_dividend_rows.json"
LIST = "cash_dividends_2016-01-01_to_2026-11-30.json"
WITHIN = 0.003
LOCK = date(2021, 9, 1)
INDEXES = ("sp500", "sp400")


def main() -> int:
    saved = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", LIST)).read_text(encoding="utf-8"))
    by_day = defaultdict(list)
    for row in saved["rows"]:
        by_day[(row["symbol"], str(row["ex_date"])[:10])].append(row)
    pairs = {where: rows for where, rows in by_day.items() if len(rows) > 1 and len({row["rate"] for row in rows}) == 1}
    with open(HERE.parent / "ws-00" / "past_members.csv", encoding="utf-8", newline="") as handle:
        key_of = {row["ticker"]: row["key"] for row in csv.DictReader(handle)}
    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}
    member_months = {index: set(zip(table["key"], table["month"])) for index, table in members.items()}
    files = prices.default_files()
    folder = {"first": files.first, "earlier": files.earlier}

    rows_out = []
    for (symbol, text), rows in sorted(pairs.items()):
        day, key = date.fromisoformat(text), key_of.get(symbol, symbol)
        item = {"symbol": symbol, "key": key, "ex_day": text, "rows": len(rows), "rate": float(rows[0]["rate"]),
                "cusips": sorted({str(row["cusip"]) for row in rows}), "special": sorted({bool(row.get("special")) for row in rows}),
                "member_that_month": {index: (key, text[:7]) in member_months[index] for index in INDEXES},
                "before_1_september_2021": day < LOCK}
        try:
            pieces = prices._own_pieces(key, files)
        except Exception as exc:  # noqa: BLE001 - named in the result
            rows_out.append({**item, "reads": "no bars", "why": f"{type(exc).__name__}: {str(exc)[:100]}"})
            continue
        holder = next(((piece, raw_rows, own) for piece, raw_rows, own in pieces if day in own), None)
        if holder is None:
            rows_out.append({**item, "reads": "no bars", "why": "the ex-day is not one of the key's own traded days"})
            continue
        piece, raw_rows, own = holder
        raw = {date.fromisoformat(r[0]): float(r[1]) for r in raw_rows}
        before = max((d for d in own if d < day), default=None)
        got = prices._load(folder[piece], "all", key)
        adjusted = {date.fromisoformat(r[0]): float(r[1]) for r in got["rows"] if r[1]} if got else {}
        if before is None or day not in adjusted or before not in adjusted or not raw.get(before) or not raw.get(day):
            rows_out.append({**item, "reads": "no bars", "why": "no own bar the day before, or no adjusted close on one of the two days"})
            continue
        if any(when == day for when, _ in prices.own_splits(key, files)):
            rows_out.append({**item, "reads": "a split of its own on the day", "why": "listed apart, not read"})
            continue
        step = (raw[before] / adjusted[before]) / (raw[day] / adjusted[day])
        if item["rate"] >= raw[before]:
            rows_out.append({**item, "reads": "no bars", "why": "the rate is not under the close the day before"})
            continue
        once = raw[before] / (raw[before] - item["rate"])
        every = once ** len(rows)
        off_once, off_every = abs(step / once - 1.0), abs(step / every - 1.0)
        if every / once - 1.0 < 2 * WITHIN:
            reads = "too small to tell"
        elif off_once <= WITHIN and off_once < off_every:
            reads = "once"
        elif off_every <= WITHIN and off_every < off_once:
            reads = "every row"
        else:
            reads = "neither"
        rows_out.append({**item, "the_day_before": before.isoformat(), "close_as_traded": [raw[before], raw[day]],
                         "close_adjusted": [adjusted[before], adjusted[day]], "the_series_step": step, "once": once, "every_row": every,
                         "off_once": off_once, "off_every_row": off_every, "reads": reads})

    tally = Counter(row["reads"] for row in rows_out)
    every = [row for row in rows_out if row["reads"] == "every row"]
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "a scan of price levels (the adjusted close against the close as traded on the same day, on two days); no return, score "
                           "or IC is computed; nothing is fixed",
           "list": LIST, "symbol_days_in_the_list": len(by_day), "symbol_days_with_more_than_one_row": sum(len(rows) > 1 for rows in by_day.values()),
           "symbol_days_with_more_than_one_row_of_one_rate": len(pairs),
           "of_them_under_more_than_one_cusip": sum(len({str(row["cusip"]) for row in rows}) > 1 for rows in pairs.values()),
           "reads": dict(tally),
           "carried_for_every_row": {"symbol_days": len(every), "symbols": sorted({row["symbol"] for row in every}),
                                     "before_1_september_2021": sum(row["before_1_september_2021"] for row in every),
                                     "from_1_september_2021": sum(not row["before_1_september_2021"] for row in every),
                                     "in_a_month_the_key_was_a_member": sum(any(row["member_that_month"].values()) for row in every)},
           "each": rows_out}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"symbol-days with more than one row of one rate: {len(pairs)} ({out['of_them_under_more_than_one_cusip']} under more than one CUSIP) | reads: {dict(tally)}")
    for row in rows_out:
        if "the_series_step" in row:
            print(f"   {row['symbol']:5s} {row['ex_day']} rate {row['rate']:<8g} rows {row['rows']} | as traded {row['close_as_traded'][0]:.2f}, {row['close_as_traded'][1]:.2f} | "
                  f"the series' step {row['the_series_step']:.4f} | once {row['once']:.4f} | every row {row['every_row']:.4f} | {row['reads'].upper():17s} | "
                  f"member {'yes' if any(row['member_that_month'].values()) else 'no'}")
        else:
            print(f"   {row['symbol']:5s} {row['ex_day']} rate {row['rate']:<8g} rows {row['rows']} | {row['reads']}: {row['why']}")
    print(f"carried for every row: {json.dumps(out['carried_for_every_row'])}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
