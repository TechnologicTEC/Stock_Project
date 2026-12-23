"""The days on which a fully adjusted series takes out ANOTHER COMPANY'S
dividend, for the keys whose reading the match confirmed, and what taking
them out would touch. (the owner, 11 Dec 2026: "If confirmed, take the other
company's dividends out of the adjusted series as the doubled dividends
were, recorded first, then the level check.") Written and committed before
it is run. NOTHING IS FIXED HERE: no table and no series is changed.

THE KEYS are those results/whose_dividends_match.json reads CONFIRMED. They
must be BNY and COR (the result as it came on 11 Dec: DOC and CADE read
"between" and are the owner's): else STOP.

SEEN BEFORE THIS WAS WRITTEN: the match's result. For the keys' days of
2016 to 2021 (68 and 20) the series' steps, measured on 10 Dec; how many
rows the first list holds under each symbol a year, and that none of them
is a day the own company lists under its earlier ticker. NOT SEEN: the step
the series carries on any day from September 2021 on.

FOR EVERY EX-DAY Alpaca's first list holds under the key's own symbol, 2016
to 2026, that is one of the key's own traded days with an own bar before it:
  - how the own company's list under its earlier ticker holds the day
    (research.lab.whose_dividends.sort_day);
  - the step the fully adjusted series takes out on the day, measured in
    the files, and how it reads against ONE dividend of the listed rate at
    the key's OWN close the day before, by what rounding allows
    (research.lab.whose_dividends.own_day_reads).

THE RULE, written before any step from September 2021 on is measured:
  THE OTHER COMPANY'S   the own company lists nothing that day (OTHERS) and
                        the step is ANOTHER SIZE: cash taken out at a price
                        that is not the key's own
  THE KEY'S OWN         the step reads ONCE at the key's own close: a
                        dividend of the company whose series this is (after
                        the ticker became its own)
  NOT SETTLED           anything else (no step; too small to tell; a day
                        both companies share): listed for the owner, not in the
                        table
  THE ORDER             a ticker changes hands once: every day read THE
                        OTHER COMPANY'S must be before every day read THE
                        KEY'S OWN. If not, STOP: no rows for a table.
A day that is not one of the key's own traded days, or has no own bar before
it, is counted and not read.

THE FIX, if the owner's ruling is carried out (not here): the fully adjusted
closes before such a day are multiplied by THE STEP THE SERIES CARRIES ON
THE DAY, which puts back what was taken out. The split-adjusted closes carry
no dividend and are not touched.

WHAT A FIX WOULD TOUCH, members only, by the calendar (the rule of
dividends_carried_twice.py): the member months whose hold of 21, 63, 126 or
252 trading days has such a day after its entry day and on or before its
last day, each split into discovery, validation and lockbox by the month's
entry. And THE SIZE, from price levels only: for each such hold, the product
of the steps of the days inside it, less one, in percent: what the series is
too high by across the hold. The largest and the middle one are reported for
each index and hold. Momentum is not counted: it reads the split-adjusted
closes.

Price LEVELS only (two closes of two series on two days). No return, no
score. No call: the whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/other_companys_dividends.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
import statistics  # noqa: E402
from bisect import bisect_left  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, prices, results  # noqa: E402
from research.lab import double_dividends as dd  # noqa: E402
from research.lab import whose_dividends as whose  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "other_companys_dividends.json"
MATCH = HERE / "results" / "whose_dividends_match.json"
ASKED = HERE / "results" / "dividends_under_earlier_tickers.json"
FIRST_LIST = "cash_dividends_2016-01-01_to_2026-11-30.json"
EARLIER_LIST = "cash_dividends_earlier_tickers_2016-01-01_to_2026-11-30.json"
EXPECTED_KEYS = ["BNY", "COR"]
HOLDS = (21, 63, 126, 252)
INDEXES = ("sp500", "sp400")
DISCOVERY_TO, VALIDATION_TO = "2021-10", "2024-05"
OTHERS, OWN, NOT_SETTLED = "the other company's", "the key's own", "not settled"


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def split_of(month: str) -> str:
    return "discovery" if month <= DISCOVERY_TO else "validation" if month <= VALIDATION_TO else "lockbox"


def by_day(rows: list, symbols: set) -> dict:
    out: dict[str, list] = {}
    for row in rows:
        if row["symbol"] in symbols:
            out.setdefault(str(row["ex_date"])[:10], []).append(float(row["rate"]))
    return out


def main() -> int:
    match = json.loads(MATCH.read_text(encoding="utf-8"))
    confirmed = sorted(key for key, reading in match["readings"].items() if reading == whose.CONFIRMED)
    if confirmed != EXPECTED_KEYS:
        print(f"STOP: the match reads {confirmed} confirmed, not {EXPECTED_KEYS}. Nothing is measured.")
        return 2
    asked = json.loads(ASKED.read_text(encoding="utf-8"))["tickers"]
    first = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", FIRST_LIST)).read_text(encoding="utf-8"))["rows"]
    earlier = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", EARLIER_LIST)).read_text(encoding="utf-8"))["rows"]
    files = prices.default_files()
    folder = {"first": files.first, "earlier": files.earlier}
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    market = calendar.covered(all_days, last_price_day=prices.last_price_day(files))
    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}

    each, stopped = [], False
    for key in confirmed:
        own = by_day(earlier, {item["symbol"] for item in asked[key]["asked"]})
        under_symbol = by_day(first, {key})
        closes = []
        for piece, raw_rows, own_days in prices._own_pieces(key, files):
            got = prices._load(folder[piece], "all", key)
            closes.append((own_days, {date.fromisoformat(r[0]): float(r[1]) for r in raw_rows},
                           {date.fromisoformat(r[0]): float(r[1]) for r in got["rows"] if r[1]}))
        days, not_read = {}, 0
        for text, rates in sorted(under_symbol.items()):
            day = date.fromisoformat(text)
            holder = next(((own_days, raw, adjusted) for own_days, raw, adjusted in closes if day in own_days), None)
            before = max((d for d in holder[0] if d < day), default=None) if holder else None
            if holder is None or before is None or before not in holder[2] or day not in holder[2]:
                not_read += 1
                continue
            _, raw, adjusted = holder
            rate = sum(rates)
            the_step = dd.step(raw[before], adjusted[before], raw[day], adjusted[day])
            the_once = dd.once(raw[before], rate)
            allowed = dd.allowed(raw[before], adjusted[before], raw[day], adjusted[day])
            kinds = {whose.sort_day(one, own.get(text, [])) for one in rates}
            sort = whose.OWN if kinds == {whose.OWN} else whose.OTHERS if kinds == {whose.OTHERS} else whose.SHARED
            reads = whose.own_day_reads(the_step, the_once, allowed=allowed)
            if reads == whose.ONCE:
                ruled = OWN
            elif sort == whose.OTHERS and reads == whose.ANOTHER_SIZE:
                ruled = OTHERS
            else:
                ruled = NOT_SETTLED
            days[text] = {"rates_under_the_symbol": rates, "sorted": sort, "the_day_before": before.isoformat(),
                          "close_as_traded_the_day_before": raw[before], "the_series_step": the_step, "once_at_the_keys_own_close": the_once,
                          "rounding_allows": allowed, "reads": reads, "ruled": ruled,
                          "the_price_the_step_implies": rate / (1.0 - 1.0 / the_step) if the_step > 1.0 else None}
        others = sorted(text for text, item in days.items() if item["ruled"] == OTHERS)
        owns = sorted(text for text, item in days.items() if item["ruled"] == OWN)
        in_order = not others or not owns or others[-1] < owns[0]
        stopped = stopped or not in_order

        touched = {}
        table_days = [date.fromisoformat(text) for text in others]
        for index in INDEXES:
            mine = members[index][members[index]["key"] == key]
            by_hold = {}
            for hold in HOLDS:
                counts, sizes = {"discovery": 0, "validation": 0, "lockbox": 0}, []
                for got in mine.itertuples():
                    entry = the_day(got.entry)
                    at = bisect_left(market, entry)
                    if at + hold >= len(market):
                        continue
                    inside = [day for day in table_days if entry < day <= market[at + hold]]
                    if inside:
                        counts[split_of(str(got.month))] += 1
                        product = 1.0
                        for day in inside:
                            product *= days[day.isoformat()]["the_series_step"]
                        sizes.append(100.0 * (product - 1.0))
                by_hold[str(hold)] = {"member_months": counts, "holds": len(sizes),
                                      "too_high_by_pct_largest": max(sizes) if sizes else None,
                                      "too_high_by_pct_middle": statistics.median(sizes) if sizes else None,
                                      "holds_too_high_by_more_than_1_pct": sum(size > 1.0 for size in sizes)}
            touched[index] = {"member_months_of_the_key": int(len(mine)), "by_hold": by_hold}
        steps = [days[text]["the_series_step"] for text in others]
        each.append({"key": key, "rows_under_the_symbol": sum(len(rates) for rates in under_symbol.values()), "days_under_the_symbol": len(under_symbol),
                     "days_not_read": not_read, "by_ruling": {kind: sum(item["ruled"] == kind for item in days.values()) for kind in (OTHERS, OWN, NOT_SETTLED)},
                     "the_other_companys": {"first": others[0] if others else None, "last": others[-1] if others else None,
                                            "smallest_step_pct": 100.0 * (min(steps) - 1.0) if steps else None,
                                            "largest_step_pct": 100.0 * (max(steps) - 1.0) if steps else None,
                                            "from_september_2021": sum(text >= "2021-09-01" for text in others)},
                     "the_keys_own": {"first": owns[0] if owns else None, "last": owns[-1] if owns else None},
                     "in_order": in_order, "not_settled_days": {text: item for text, item in days.items() if item["ruled"] == NOT_SETTLED},
                     "what_a_fix_would_touch": touched,
                     "rows_for_a_table": [{"key": key, "symbol": key, "ex_day": text, "rate": sum(days[text]["rates_under_the_symbol"]),
                                           "the_series_step": round(days[text]["the_series_step"], 6)} for text in others] if in_order else [],
                     "each_day": days})

    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "price levels (the adjusted close against the close as traded on the same day, on two days) and a count from days; "
                           "no return, score or IC; nothing is fixed here",
           "keys": confirmed, "stopped_on_the_order": stopped, "each": each}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for item in each:
        other = item["the_other_companys"]
        print(f"   {item['key']:5s} days under the symbol {item['days_under_the_symbol']} (not read {item['days_not_read']}) | {item['by_ruling']} | "
              f"the other company's {other['first']} to {other['last']}, steps {other['smallest_step_pct']:.3f}% to {other['largest_step_pct']:.3f}%, "
              f"{other['from_september_2021']} from Sept 2021 | the key's own {item['the_keys_own']['first']} to {item['the_keys_own']['last']} | "
              f"in order {item['in_order']}")
        for index in INDEXES:
            got = item["what_a_fix_would_touch"][index]
            print(f"         {index}: " + "; ".join(
                f"{hold}d {sum(one['member_months'].values())} months {list(one['member_months'].values())} "
                f"largest {one['too_high_by_pct_largest'] if one['too_high_by_pct_largest'] is None else round(one['too_high_by_pct_largest'], 2)}% "
                f"over 1%: {one['holds_too_high_by_more_than_1_pct']}" for hold, one in got["by_hold"].items()))
    print(f"stopped on the order: {stopped} | wrote {OUT.name}")
    return 2 if stopped else 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
