"""THE CHECK of every dividend Alpaca's list holds more than once, by what
rounding allows, and THE TABLE of what is fixed. (the owner, 8 Dec 2026, that
night: "where Alpaca's list holds one dividend twice, take it out once. Fix
the 25 that read as doubled; put the other 20 through the same check and list
any it cannot settle.") Written and committed before it is run. Registered
first: research/registry/phase-1.yaml, decisions_added_8_dec_2026_night
(a_dividend_listed_twice_is_taken_out_once), and research/CHANGELOG.md ("a
fresh session, 8:30pm").

THE 45 are the symbol-days of the scan of 6:38pm
(results/double_dividend_rows.json) on which the saved list of cash dividends
holds more than one row with ONE rate: 25 it read as carried for every row,
19 as too small to tell at 0.3%, 1 with no bars. If the scan's result does
not hold exactly those counts, nothing is run.

THE CHECK, for each of the 45, from the lab's own files as the scan read
them (research.lab.double_dividends, tested):
  THE STEP    (close as traded / fully adjusted close) the day before over
              the same on the ex-day
  ONCE        close as traded the day before / (that close - the rate)
  EVERY ROW   ONCE to the power of the rows
  ALLOWED     half a cent on each of the four closes the step is made from
It READS AS EVERY ROW when EVERY ROW is within ALLOWED of the step and ONCE
is not; AS ONCE the other way round; anything else CANNOT BE SETTLED. A
symbol-day the scan could not read (no bars; a split of its own that day)
cannot be settled either.

WHAT IS FIXED ("take out once" in the table): each of the 25, by his word;
and each of the other 20 that reads as every row. One of the 25 that this
finer check does not read as every row is still fixed and is LISTED FOR HIM.
One of the other 20 that reads as once, or cannot be settled, is not fixed
and is LISTED.

THE TABLE, written by this run and never over an earlier one:
dividends_listed_twice.csv, one row a symbol-day (key, symbol, ex_day, rate,
rows, the_series_step, reads, fix, why). Writing it changes NO series: the
price door reads no such table until the fix is recorded under WS00-H2016
with what it touches (research.lab.prices.default_files).

SEEN BEFORE THIS WAS WRITTEN: the scan's result, which holds every step.
Each of the 19 steps is within 0.06% of the doubled figure.

LEVELS ONLY. Two series on the same day, on two days. No return, score or IC
is computed. No call: the whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/double_dividend_check.py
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
from collections import Counter  # noqa: E402

from research.lab import double_dividends as dd  # noqa: E402
from research.lab import engine_pin, results  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "double_dividend_check.json"
SCAN = HERE / "results" / "double_dividend_rows.json"
TABLE = HERE / "dividends_listed_twice.csv"
EXPECTED = {"every row": 25, "too small to tell": 19, "no bars": 1}
COLUMNS = ("key", "symbol", "ex_day", "rate", "rows", "the_series_step", "reads", "fix", "why")


def main() -> int:
    scan = json.loads(SCAN.read_text(encoding="utf-8"))
    if scan["reads"] != EXPECTED or len(scan["each"]) != sum(EXPECTED.values()):
        print(f"STOP: the scan's result reads {scan['reads']}, not {EXPECTED}. Nothing is run.")
        return 2
    if TABLE.exists():
        print(f"STOP: {TABLE.name} is already there. A table is never written over.")
        return 2

    rows_out, table_rows = [], []
    for row in scan["each"]:
        item = {k: row[k] for k in ("symbol", "key", "ex_day", "rows", "rate", "cusips", "member_that_month", "before_1_september_2021")}
        item["the_scan_read"] = row["reads"]
        if "the_series_step" not in row:
            item.update({"reads": dd.NOT_SETTLED, "why": f"the scan could not read it: {row.get('why')}", "fix": "none"})
        else:
            raw_before, raw_day = row["close_as_traded"]
            adjusted_before, adjusted_day = row["close_adjusted"]
            the_step = dd.step(raw_before, adjusted_before, raw_day, adjusted_day)
            the_once = dd.once(raw_before, row["rate"])
            allowed = dd.allowed(raw_before, adjusted_before, raw_day, adjusted_day)
            reads = dd.reading(the_step, the_once, rows=row["rows"], allowed=allowed)
            fixed = row["reads"] == "every row" or reads == dd.EVERY_ROW
            item.update({"the_day_before": row["the_day_before"], "close_as_traded": row["close_as_traded"], "close_adjusted": row["close_adjusted"],
                         "the_series_step": the_step, "once": the_once, "every_row": the_once ** row["rows"], "rounding_allows": allowed,
                         "off_once": abs(the_step / the_once - 1.0), "off_every_row": abs(the_step / the_once ** row["rows"] - 1.0),
                         "reads": reads, "fix": "take out once" if fixed else "none",
                         "the_multiplier": dd.multiplier(raw_before, row["rate"], rows=row["rows"]) if fixed else None,
                         "too_high_by_pct": 100.0 * (dd.multiplier(raw_before, row["rate"], rows=row["rows"]) - 1.0),
                         "why": ("the scan of 6:38pm read it as carried for every row" if row["reads"] == "every row"
                                 else "too small to tell at 0.3%") + f"; by what rounding allows it reads: {reads}"})
        rows_out.append(item)
        table_rows.append({"key": item["key"], "symbol": item["symbol"], "ex_day": item["ex_day"], "rate": repr(float(item["rate"])),
                           "rows": item["rows"], "the_series_step": f"{item['the_series_step']:.6f}" if "the_series_step" in item else "",
                           "reads": item["reads"], "fix": item["fix"], "why": item["why"]})

    of_the_25 = [row for row in rows_out if row["the_scan_read"] == "every row"]
    the_other_20 = [row for row in rows_out if row["the_scan_read"] != "every row"]
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "price levels (the adjusted close against the close as traded on the same day, on two days); no return, score or IC; "
                           "the table it writes changes no series until the price door is given it",
           "symbol_days": len(rows_out),
           "of_the_25_the_scan_read_as_every_row": dict(Counter(row["reads"] for row in of_the_25)),
           "of_the_other_20": dict(Counter(row["reads"] for row in the_other_20)),
           "fixed": sum(row["fix"] == "take out once" for row in rows_out),
           "fixed_of_the_other_20": [(row["symbol"], row["ex_day"]) for row in the_other_20 if row["fix"] == "take out once"],
           "LISTED_of_the_25_not_read_as_every_row_by_rounding_and_fixed_by_his_word":
               [(row["symbol"], row["ex_day"], row["reads"]) for row in of_the_25 if row["reads"] != dd.EVERY_ROW],
           "LISTED_of_the_other_20_not_settled_or_read_as_once_and_not_fixed":
               [(row["symbol"], row["ex_day"], row["reads"]) for row in the_other_20 if row["fix"] != "take out once"],
           "table": TABLE.name, "each": rows_out}
    results.write_new(OUT, out, default=str)
    with open(TABLE, "x", encoding="utf-8", newline="\n") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(table_rows)
    guard.assert_scratch(paths.scratch_db())
    for row in rows_out:
        if "the_series_step" in row:
            print(f"   {row['symbol']:5s} {row['ex_day']} rate {row['rate']:<8g} rows {row['rows']} | step {row['the_series_step']:.6f} | once {row['once']:.6f} "
                  f"(off {100 * row['off_once']:.4f}%) | every row {row['every_row']:.6f} (off {100 * row['off_every_row']:.4f}%) | rounding allows "
                  f"{100 * row['rounding_allows']:.4f}% | the scan: {row['the_scan_read']:17s} | {row['reads'].upper():17s} | {row['fix']}")
        else:
            print(f"   {row['symbol']:5s} {row['ex_day']} rate {row['rate']:<8g} rows {row['rows']} | {row['why']} | {row['reads'].upper()} | {row['fix']}")
    for name in ("of_the_25_the_scan_read_as_every_row", "of_the_other_20", "fixed", "fixed_of_the_other_20",
                 "LISTED_of_the_25_not_read_as_every_row_by_rounding_and_fixed_by_his_word",
                 "LISTED_of_the_other_20_not_settled_or_read_as_once_and_not_fixed"):
        print(f"{name}: {out[name]}")
    print(f"wrote {OUT.name} and {TABLE.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
