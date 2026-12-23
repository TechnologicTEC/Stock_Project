"""Whose dividends the fully adjusted series of BNY, COR, DOC and CADE carry:
THE MATCH of Alpaca's list under the earlier tickers against the days the
sort of 10 Dec found. (the owner, 11 Dec 2026: "BNY, COR, DOC, CADE: check the
reading first. Ask Alpaca's dividend list under the earlier tickers (count
first, my go) and match the dates.") WRITTEN AND COMMITTED BEFORE THE LIST
UNDER THE EARLIER TICKERS IS PULLED: no row of it had been seen.

THE READING TO BE CHECKED and THE RULE OF THE MATCH are in
research/lab/whose_dividends.py, word for word from research/CHANGELOG.md
(11 Dec 2026, "How it is read", point 2). This script only gathers what the
rule reads and prints what the rule says. NOTHING IS FIXED HERE: no table
and no series is changed.

SEEN BEFORE THIS WAS WRITTEN: the keys' days and the series' steps on them
(results/data_check_2016_2021_whose_ticker.json, 10 Dec); the earlier
tickers, read by the dry run from SEC's dated lists and one cited filing
(BK for BNY; ABC for COR; PEAK and HCP for DOC; BXS for CADE). NOT SEEN: any
dividend listed under an earlier ticker.

WHAT IS GATHERED for each key:
  THE KEY'S DAYS   the days the whose-ticker result holds for the key, in
                   either index, with the rate listed under the key's symbol
                   (they must be BNY 68 in the S&P 500; COR 20 and 16; DOC 17
                   and 1; CADE 11 in the S&P 400: else STOP). Each is held
                   against the rates the list under the earlier tickers
                   holds that day: OWN, SHARED or OTHERS.
  THE OWN EX-DAYS  every ex-day the list holds under the key's earlier
                   tickers, 2016 to 2026, that Alpaca's first list does NOT
                   hold under the key's own symbol, and that is one of the
                   key's own traded days with an own bar before it. Each is
                   read in the files: the step the fully adjusted series
                   takes out on the day, against ONCE at the key's own close
                   the day before, by what rounding allows. An own ex-day
                   the first list also holds under the key's symbol is
                   counted and not read (the step may hold two dividends).
  THE READING      CONFIRMED, WRONG or BETWEEN (research.lab.whose_dividends
                   .verdict).
SHOWN BESIDE, with no part in the reading: every row the first list holds
under the key's symbol, 2016 to 2026, sorted the same way, by year; it is
what a table of the other company's days would be made from, if the reading
is confirmed and after it is recorded.

Price LEVELS only (two closes of two series on two days). No return, no
score. No call: the whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/whose_dividends_match.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from datetime import date  # noqa: E402

from research.lab import double_dividends as dd  # noqa: E402
from research.lab import engine_pin, prices, results  # noqa: E402
from research.lab import whose_dividends as whose  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "whose_dividends_match.json"
WHOSE = HERE / "results" / "data_check_2016_2021_whose_ticker.json"
ASKED = HERE / "results" / "dividends_under_earlier_tickers.json"
FIRST_LIST = "cash_dividends_2016-01-01_to_2026-11-30.json"
EARLIER_LIST = "cash_dividends_earlier_tickers_2016-01-01_to_2026-11-30.json"
KEYS = ("BNY", "COR", "DOC", "CADE")
EXPECTED_DAYS = {("BNY", "sp500"): 68, ("COR", "sp500"): 20, ("COR", "sp400"): 16, ("DOC", "sp500"): 17, ("DOC", "sp400"): 1,
                 ("CADE", "sp400"): 11}


def by_day(rows: list, symbols: set) -> dict:
    """{ex-day text: [rates]} of the rows listed under any of `symbols`."""
    out: dict[str, list] = {}
    for row in rows:
        if row["symbol"] in symbols:
            out.setdefault(str(row["ex_date"])[:10], []).append(float(row["rate"]))
    return out


def main() -> int:
    whose_ticker = json.loads(WHOSE.read_text(encoding="utf-8"))
    found = {(item["key"], item["index"]): len(item["each_day"]) for item in whose_ticker["each"] if item["key"] in KEYS}
    if found != EXPECTED_DAYS:
        print(f"STOP: the whose-ticker result holds {found}, not {EXPECTED_DAYS}. Nothing is matched.")
        return 2
    earlier_path = paths.raw("alpaca", "corporate_actions", EARLIER_LIST)
    if not earlier_path.is_file() or not ASKED.is_file():
        print("STOP: the list under the earlier tickers is not saved (dividends_under_earlier_tickers.py). Nothing is matched.")
        return 2
    asked = json.loads(ASKED.read_text(encoding="utf-8"))["tickers"]
    first = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", FIRST_LIST)).read_text(encoding="utf-8"))["rows"]
    earlier = json.loads(earlier_path.read_text(encoding="utf-8"))["rows"]
    files = prices.default_files()
    folder = {"first": files.first, "earlier": files.earlier}

    each = []
    for key in KEYS:
        own_symbols = {item["symbol"] for item in asked[key]["asked"]}
        own = by_day(earlier, own_symbols)
        under_symbol = by_day(first, {key})

        days = {}
        for item in whose_ticker["each"]:
            if item["key"] == key:
                for day, said in item["each_day"].items():
                    days[day] = {"rate_under_the_symbol": float(said["dividend_a_share"]), "the_series_step": said["the_series_step"],
                                 "the_own_companys_rates_that_day": own.get(day, []),
                                 "sorted": whose.sort_day(float(said["dividend_a_share"]), own.get(day, []))}

        closes = []
        for piece, raw_rows, own_days in prices._own_pieces(key, files):
            got = prices._load(folder[piece], "all", key)
            closes.append((own_days, {date.fromisoformat(r[0]): float(r[1]) for r in raw_rows},
                           {date.fromisoformat(r[0]): float(r[1]) for r in got["rows"] if r[1]}))
        own_ex_days, not_read = {}, {"also listed under the key's symbol": 0, "not one of the key's own traded days, or no own bar before it": 0}
        for text in sorted(own):
            if text in under_symbol:
                not_read["also listed under the key's symbol"] += 1
                continue
            day = date.fromisoformat(text)
            holder = next(((own_days, raw, adjusted) for own_days, raw, adjusted in closes if day in own_days), None)
            before = max((d for d in holder[0] if d < day), default=None) if holder else None
            if holder is None or before is None or before not in holder[2] or day not in holder[2]:
                not_read["not one of the key's own traded days, or no own bar before it"] += 1
                continue
            _, raw, adjusted = holder
            rate = sum(own[text])                                    # two rows on one day are both taken out that day
            the_step = dd.step(raw[before], adjusted[before], raw[day], adjusted[day])
            the_once = dd.once(raw[before], rate)
            allowed = dd.allowed(raw[before], adjusted[before], raw[day], adjusted[day])
            own_ex_days[text] = {"rates": own[text], "the_series_step": the_step, "once": the_once, "rounding_allows": allowed,
                                 "off_once": abs(the_step / the_once - 1.0), "reads": whose.own_day_reads(the_step, the_once, allowed=allowed)}

        got = whose.verdict([item["sorted"] for item in days.values()], [item["reads"] for item in own_ex_days.values()])
        beside: dict[str, dict] = {}
        for text, rates in sorted(under_symbol.items()):
            kinds = {whose.sort_day(rate, own.get(text, [])) for rate in rates}
            kind = whose.OWN if kinds == {whose.OWN} else whose.OTHERS if kinds == {whose.OTHERS} else whose.SHARED
            year = beside.setdefault(text[:4], {whose.OWN: 0, whose.SHARED: 0, whose.OTHERS: 0})
            year[kind] += 1
        each.append({"key": key, "the_own_companys_earlier_tickers": sorted(own_symbols),
                     "rows_under_the_earlier_tickers": sum(len(rates) for rates in own.values()), **got,
                     "the_keys_days": len(days), "own_ex_days_read": len(own_ex_days), "own_ex_days_not_read": not_read,
                     "each_day": days, "each_own_ex_day": own_ex_days,
                     "beside_every_row_under_the_keys_symbol_by_year": beside})

    out = {"run": engine_pin.stamp(), "rule": "research/lab/whose_dividends.py and this script's docstring, committed before the list was pulled",
           "what_this_is": "dates and rates matched between two lists, and price levels (the adjusted close against the close as traded on "
                           "the same day, on two days); no return, score or IC; nothing is fixed here",
           "readings": {item["key"]: item["reading"] for item in each}, "each": each}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for item in each:
        print(f"   {item['key']:5s} earlier {item['the_own_companys_earlier_tickers']} ({item['rows_under_the_earlier_tickers']} rows) | "
              f"the key's days {item['the_keys_days']}: {item['days']} | own ex-days read {item['own_ex_days_read']}: {item['own_ex_days']} "
              f"(not read {item['own_ex_days_not_read']}) | READS {item['reading'].upper()}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
