"""Are International Speedway's and Talen's bars before 2021 the member's own?
(the owner, 7 Dec 2026: "Before January 2021 the change log governs, as
registered: no cut. For International Speedway and Talen, check that the bars
in their member months are the member's own, against a filing of the time
(levels only).") Written and committed before any close of either name is
read.

WHY THESE TWO. SEC's dated ticker lists begin on 3 January 2021, so the
identity rule can say nothing about a bar before then. The two names have
member months handed such a bar: International Speedway 45, Talen 11
(results/identity_rule_count.json).

WHAT A CLOSE IS HELD AGAINST: prices the company itself stated in a filing of
the time (identity_filed_prices.csv; each row has the filing's number and its
words; gathered by identity_filings.py):
  - a CLOSE on a named day (a merger proxy: "the closing price ... on ...");
  - a QUARTER's high and low sale prices (the table in an annual report or a
    merger proxy).

THE RULE. LEVELS ONLY: a close as traded in the lab's file (the key's own
bars, research.lab.prices.own_bars) against a price in a filing, for the same
day or the same quarter. No close is compared with another day's close; no
price change, no return, no score.
  CLOSE     the lab's close as traded on the day is the filed close, within
            half a cent. The day must be one of the key's own traded days.
  QUARTER   every close as traded of the key's own bars inside the quarter is
            no lower than the filed low and no higher than the filed high,
            within half a cent. (A closing price is a sale price, so it lies
            inside the range of sale prices.) A quarter with no own bar is
            "not covered" and is listed; it is not a pass and not a miss.
PASS: every row that is covered holds, for both names. A MISS IS A STOP:
bring the owner the row.

THE LEAD'S READING, said beforehand:
  - International Speedway's fiscal year ends on 30 November, so its quarters
    are read as December to February, March to May, June to August and
    September to November. The filings give the table by fiscal quarter and
    not the days.
  - Its merger proxy of 2019 labels as "Fiscal 2017" the figures both annual
    reports give for fiscal 2016. The annual reports are used for 2016 to
    2018; the proxy only for fiscal 2019.
  - Talen's annual report gives quarters of 2015 only, before the first price
    bar (4 January 2016), and its proxy has no table. Two closes on named
    days are all the filings read give. That is thin, and is said with the
    result: how many of each name's own traded days in its member months a
    filed price covers is reported.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/identity_levels_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

import csv  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import engine_pin, paths, prices, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "identity_levels_check.json"
FILED = HERE / "identity_filed_prices.csv"
WITHIN = 0.005                     # half a cent
FIRST_LIST = date(2021, 1, 3)      # the first of SEC's dated lists


def judged(row: dict, closes: dict[date, float]) -> dict:
    """One filed price against the key's own closes as traded."""
    first, last = date.fromisoformat(row["first_day"]), date.fromisoformat(row["last_day"])
    inside = {day: close for day, close in closes.items() if first <= day <= last}
    out = {"key": row["key"], "kind": row["kind"], "first_day": row["first_day"], "last_day": row["last_day"], "form": row["form"],
           "accession": row["accession"], "own_bars_inside": len(inside)}
    if not inside:
        return {**out, "verdict": "not covered"}
    if row["kind"] == "close":
        close = inside[first]
        return {**out, "filed_close": float(row["close"]), "close_as_traded": close,
                "verdict": "holds" if abs(close - float(row["close"])) <= WITHIN + 1e-9 else "MISS"}
    low, high = float(row["low"]), float(row["high"])
    outside = sorted(day for day, close in inside.items() if close < low - WITHIN - 1e-9 or close > high + WITHIN + 1e-9)
    return {**out, "filed_low": low, "filed_high": high, "lowest_close_as_traded": min(inside.values()),
            "highest_close_as_traded": max(inside.values()), "closes_outside": len(outside),
            "first_outside": outside[0].isoformat() if outside else None, "verdict": "holds" if not outside else "MISS"}


def main() -> int:
    with open(FILED, encoding="utf-8", newline="") as handle:
        filed = list(csv.DictReader(handle))
    files = prices.default_files()
    members = pd.concat([pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
                         for index in cover.INDEXES])
    rows, by_key = [], {}
    for key in sorted({row["key"] for row in filed}):
        closes = {day: close for day, close, _ in prices.own_bars(key, files)}
        mine = [judged(row, closes) for row in filed if row["key"] == key]
        rows += mine
        early = sorted(day for day in closes if day < FIRST_LIST)
        covered = {day for day in early for row in filed
                   if row["key"] == key and date.fromisoformat(row["first_day"]) <= day <= date.fromisoformat(row["last_day"])}
        months = members[(members["key"] == key) & (members["entry"].astype(str).str[:10] < FIRST_LIST.isoformat())]
        by_key[key] = {"own_traded_days_before_the_first_list": len(early),
                       "first": early[0].isoformat() if early else None, "last": early[-1].isoformat() if early else None,
                       "of_them_inside_a_filed_quarter_or_on_a_filed_day": len(covered),
                       "member_months_before_the_first_list": int(len(months)),
                       "rows": {verdict: sum(1 for row in mine if row["verdict"] == verdict) for verdict in ("holds", "MISS", "not covered")}}
    misses = [row for row in rows if row["verdict"] == "MISS"]
    passes = not misses and all(got["rows"]["holds"] for got in by_key.values())
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before any close was read",
                            "what_this_is": "levels only: a close as traded against a price the company stated in a filing of the time",
                            "by_key": by_key, "rows": rows, "misses": misses, "passes": passes})
    guard.assert_scratch(paths.scratch_db())
    for key, got in by_key.items():
        print(f"{key}: {got}")
    for row in rows:
        print("   ", {k: v for k, v in row.items() if k not in ("form", "accession")})
    print(f"{'PASSES' if passes else 'DOES NOT PASS: STOP'} | misses {len(misses)} | wrote {OUT.name}")
    return 0 if passes else 2


if __name__ == "__main__":
    raise SystemExit(main())
