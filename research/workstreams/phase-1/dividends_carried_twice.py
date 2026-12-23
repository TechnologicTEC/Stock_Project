"""A dividend the saved list holds ONCE and the fully adjusted series takes out
TWICE, across a change of ticker: measured from price levels, and what a fix
would touch counted from days. (the owner, 11 Dec 2026: "every real dividend is
taken out exactly once, whatever doubled it. By the materiality rule.")
Written and committed before it is run. NOTHING IS FIXED HERE: no table and
no series is changed by this script.

THE SYMBOL-DAYS are the four the sort of 10 Dec found, as its whose-ticker
result holds them (results/data_check_2016_2021_whose_ticker.json): the days
of the keys DHC, SVC and AVNT on which a dividend is listed under the key's
symbol, the series steps, and the step is about the listed step squared. If
they are not DHC 2019-07-26, DHC 2019-10-25, SVC 2019-07-26 and AVNT
2020-06-11, STOP.

FOR EACH, by the words of research.lab.double_dividends:
  - the rows Alpaca's saved list holds under the symbol on the ex-day (it
    must be ONE row, at the rate the sort read; else it is the case of 8 Dec
    and this script says so and does not judge it);
  - ONCE, from the key's own close as traded the day before and that rate;
  - THE STEP the fully adjusted file holds on the day, from the key's own
    files (the piece whose own traded days hold the ex-day);
  - how the step READS by what rounding allows, held against ONCE and
    against ONCE squared (`reading` with two): TWICE, ONCE or CANNOT BE
    SETTLED;
  - TOO HIGH BY: ONCE less one, in percent: what the series' return across
    the day is too high by if the dividend is in it twice.

THE RULE, written before any of it is measured (the materiality rule the owner
confirmed on 11 Dec 2026):
  TAKE OUT ONCE     it reads TWICE, it is too high by MORE THAN 1%, and a
                    member hold of 21 trading days entered in the discovery
                    months (January 2016 to October 2021) contains the day
  NONE: UNDER THE LINE   it reads TWICE and one of the other two is not so:
                    a known limit, recorded
  NOT SETTLED       anything else: listed for the owner, nothing fixed

WHAT A FIX WOULD TOUCH, members only, by the calendar (the rule of
double_dividend_touch_fixed.py): the member months whose hold of 21, 63, 126
or 252 trading days has the ex-day after its entry day and on or before its
last day, each split into discovery, validation and lockbox by the month's
entry. Momentum is not counted: it reads the split-adjusted closes, which
carry no dividend and which the fix does not touch.

Price LEVELS only (two closes of two series on two days): no return, no
score. No call: the whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/dividends_carried_twice.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from bisect import bisect_left  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, prices, results  # noqa: E402
from research.lab import double_dividends as dd  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "dividends_carried_twice.json"
WHOSE = HERE / "results" / "data_check_2016_2021_whose_ticker.json"
LIST = "cash_dividends_2016-01-01_to_2026-11-30.json"
EXPECTED = [("AVNT", "2020-06-11"), ("DHC", "2019-07-26"), ("DHC", "2019-10-25"), ("SVC", "2019-07-26")]
HOLDS = (21, 63, 126, 252)
INDEXES = ("sp500", "sp400")
DISCOVERY_TO, VALIDATION_TO = "2021-10", "2024-05"
LINE_PCT = 1.0
TAKE_OUT, UNDER, NOT_SETTLED = "take out once", "none: under the line", "not settled"


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def split_of(month: str) -> str:
    return "discovery" if month <= DISCOVERY_TO else "validation" if month <= VALIDATION_TO else "lockbox"


def main() -> int:
    whose = json.loads(WHOSE.read_text(encoding="utf-8"))
    found = sorted((item["key"], day) for item in whose["each"] if item["key"] in ("DHC", "SVC", "AVNT") for day in item["each_day"])
    if found != EXPECTED:
        print(f"STOP: the whose-ticker result holds {found}, not {EXPECTED}. Nothing is measured.")
        return 2
    sorted_rate = {(item["key"], day): said["dividend_a_share"] for item in whose["each"] if item["key"] in ("DHC", "SVC", "AVNT")
                   for day, said in item["each_day"].items()}
    saved = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", LIST)).read_text(encoding="utf-8"))
    files = prices.default_files()
    folder = {"first": files.first, "earlier": files.earlier}
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    market = calendar.covered(all_days, last_price_day=prices.last_price_day(files))
    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}

    rows = []
    for key, text in EXPECTED:
        day = date.fromisoformat(text)
        listed = [row for row in saved["rows"] if row["symbol"] == key and str(row["ex_date"])[:10] == text]
        item = {"key": key, "symbol": key, "ex_day": text, "rows_in_the_list": len(listed), "rates_in_the_list": [float(row["rate"]) for row in listed],
                "the_rate_the_sort_read": sorted_rate[(key, text)]}
        holds = {index: {hold: [] for hold in HOLDS} for index in INDEXES}
        for index in INDEXES:
            mine = members[index][members[index]["key"] == key]
            for got in mine.itertuples():
                entry = the_day(got.entry)
                at = bisect_left(market, entry)
                for hold in HOLDS:
                    if at + hold < len(market) and entry < day <= market[at + hold]:
                        holds[index][hold].append(str(got.month))
        item["holds_that_contain_the_day"] = {index: {str(hold): {split: sum(split_of(month) == split for month in months)
                                                                 for split in ("discovery", "validation", "lockbox")}
                                                      for hold, months in holds[index].items()} for index in INDEXES}
        item["months_at_21_trading_days"] = {index: holds[index][21] for index in INDEXES}
        in_discovery_at_21 = sum(split_of(month) == "discovery" for index in INDEXES for month in holds[index][21])
        if len(listed) != 1 or abs(float(listed[0]["rate"]) - sorted_rate[(key, text)]) > 1e-9:
            rows.append({**item, "reads": NOT_SETTLED, "fix": NOT_SETTLED, "why": "the list does not hold one row at the rate the sort read"})
            continue
        rate = float(listed[0]["rate"])
        pieces = prices._own_pieces(key, files)
        holder = next(((piece, raw_rows, own) for piece, raw_rows, own in pieces if day in own), None)
        before = max((d for d in holder[2] if d < day), default=None) if holder else None
        if holder is None or before is None:
            rows.append({**item, "reads": NOT_SETTLED, "fix": NOT_SETTLED, "why": "the ex-day is not one of the key's own traded days, or has no own bar before it"})
            continue
        piece, raw_rows, _ = holder
        raw = {date.fromisoformat(r[0]): float(r[1]) for r in raw_rows}
        got = prices._load(folder[piece], "all", key)
        adjusted = {date.fromisoformat(r[0]): float(r[1]) for r in got["rows"] if r[1]}
        the_step = dd.step(raw[before], adjusted[before], raw[day], adjusted[day])
        the_once = dd.once(raw[before], rate)
        allowed = dd.allowed(raw[before], adjusted[before], raw[day], adjusted[day])
        read = dd.reading(the_step, the_once, rows=2, allowed=allowed)
        reads = {dd.EVERY_ROW: "twice", dd.ONCE: "once"}.get(read, NOT_SETTLED)
        too_high = 100.0 * (the_once - 1.0)
        if reads == "twice":
            fix = TAKE_OUT if too_high > LINE_PCT and in_discovery_at_21 else UNDER
        else:
            fix = NOT_SETTLED
        rows.append({**item, "rate": rate, "cusip": str(listed[0].get("cusip")), "the_piece_that_holds_the_day": piece,
                     "the_day_before": before.isoformat(), "close_as_traded": [raw[before], raw[day]],
                     "close_adjusted": [adjusted[before], adjusted[day]], "the_series_step": the_step, "once": the_once, "twice": the_once ** 2,
                     "rounding_allows": allowed, "off_once": abs(the_step / the_once - 1.0), "off_twice": abs(the_step / the_once ** 2 - 1.0),
                     "reads": reads, "too_high_by_pct": too_high, "member_holds_of_21_days_in_discovery": in_discovery_at_21, "fix": fix,
                     "the_multiplier": dd.multiplier(raw[before], rate, rows=2) if fix == TAKE_OUT else None})

    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "price levels (the adjusted close against the close as traded on the same day, on two days) and a count from days; "
                           "no return, score or IC; nothing is fixed here",
           "symbol_days": len(rows), "by_fix": {fix: sum(row["fix"] == fix for row in rows) for fix in (TAKE_OUT, UNDER, NOT_SETTLED)},
           "each": rows}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for row in rows:
        if "the_series_step" in row:
            held = {index: [sum(row["holds_that_contain_the_day"][index][str(hold)].values()) for hold in HOLDS] for index in INDEXES}
            print(f"   {row['key']:5s} {row['ex_day']} rate {row['rate']:<7g} listed {row['rows_in_the_list']} | step {row['the_series_step']:.6f} | "
                  f"once {row['once']:.6f} (off {100 * row['off_once']:.4f}%) | twice {row['twice']:.6f} (off {100 * row['off_twice']:.4f}%) | "
                  f"rounding allows {100 * row['rounding_allows']:.4f}% | READS {row['reads'].upper()} | too high by {row['too_high_by_pct']:.2f}% | "
                  f"holds 21/63/126/252 {held} | {row['fix']}")
        else:
            print(f"   {row['key']:5s} {row['ex_day']} {row['why']} | {row['fix']}")
    print(f"by fix: {out['by_fix']} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
