"""The days on which the fully adjusted series of COR, DOC and CADE take out
ANOTHER COMPANY'S dividend, by the owner's rulings of 12 Dec 2026, and what
taking them out would touch. Written and committed before it is run. NOTHING
IS FIXED HERE: no table and no series is changed.

HIS WORDS (research/CHANGELOG.md, 12 Dec 2026, "a morning session, 10:08am"):
  "DOC: confirmed; fix it (one dividend counted once). CADE: take the other
   company's 11 days out as for BNY; its own missing dividend of 14 Dec 2021
   is a known limit, under the existing limit on dividends missing from
   Alpaca's list."
  "COR: yes, hold the step to CoreSite's own close. Record it first."

THE KEYS AND WHAT MUST BE TRUE OF THE MATCH (results/whose_dividends_match
.json, as it came on 11 Dec), else STOP:
  COR    reads CONFIRMED
  DOC    reads BETWEEN: 17 days, none the own company's; of 33 own ex-days
         31 read once and 2 read "another size", 2 August and 1 November
         2019, each listed under both HCP and PEAK at 0.37
  CADE   reads BETWEEN: 11 days, none the own company's; of 24 own ex-days
         23 read once and 1 reads "no step", 14 December 2021 (0.20)
DOC and CADE are fixed BY HIS RULING, not by the rule of the match, which
read them "between" and still does.

FOR EVERY EX-DAY Alpaca's first list holds under the key's own symbol, 2016
to 2026, that is one of the key's own traded days with an own bar before
it, as other_companys_dividends.py did for BNY on 11 Dec (its own functions
are used here):
  - how the own company's list under its earlier ticker holds the day
    (research.lab.whose_dividends.sort_day);
  - the step the fully adjusted series takes out on the day, measured in
    the files, and how it reads against ONE dividend of the listed rate at
    the key's OWN close the day before, by what rounding allows
    (research.lab.whose_dividends.own_day_reads);
  - FOR COR ONLY: how the same step reads against ONE dividend of the
    listed rate at CORESITE'S OWN close as traded on CoreSite's last own
    traded day before the ex-day (the own bars of COR@2021-12-28, which end
    on 27 December 2021), by the same allowance. Where CoreSite has no own
    bar before the day, there is no such close. THE LEAD'S READING, written
    before the run: a bar more than 7 calendar days before the ex-day is not
    "the day before" (a weekend and a holiday are; a close of December 2021
    is not the day before a dividend of 2023): then there is no such close
    either, and the day cannot be ruled the other company's.

THE RULE (research.lab.whose_dividends.rule_day, tested):
  DOC, CADE   the rule of 11 Dec, word for word. THE OTHER COMPANY'S: the
              own company lists nothing that day and the step is ANOTHER
              SIZE at the key's own close. THE KEY'S OWN: the step reads
              ONCE at the key's own close. NOT SETTLED: anything else.
  COR         the rule of 12 Dec, written in the changelog before CoreSite's
              close was read beside any step. THE OTHER COMPANY'S: the own
              company lists nothing that day AND the step reads ONCE at
              CoreSite's own close, whatever it reads at the key's own. THE
              KEY'S OWN: not that, and the step reads ONCE at the key's own
              close. NOT SETTLED: anything else.
  THE ORDER   every day ruled THE OTHER COMPANY'S must be before every day
              ruled THE KEY'S OWN (research.lab.whose_dividends.in_order).
              If not, STOP for that key: no rows for a table.
A day that is NOT SETTLED is listed for the owner and is not in the table.

SAID BEFORE THE RUN (the changelog entry named above): for COR, if the rule
works as he means it, the 22 days ruled the other company's on 11 Dec and
the two days of 28 December 2016 and 29 March 2017 read the other company's
(24 rows), and the 13 days from November 2023 the key's own. For CADE, 11
is the count of the member months of 2016 to 2021; every day the rule reads
the other company's is a row, and the count is said.

ALSO MEASURED, for the record of his rulings, levels only:
  DOC    the two own ex-days of 2019 held to ONE dividend of 0.37 at the
         key's own close: how far the step is from it, and what rounding
         allows (the hand-over of 11 Dec gave 0.0075% and 0.0055%)
  CADE   its own dividend of 14 December 2021 that the series does not
         carry: 0.20 over the key's own close the day before, in percent,
         and the S&P 400 member months whose hold contains the day. NOT
         FIXED: a known limit by his ruling.

WHAT A FIX WOULD TOUCH, members only, by the calendar, and THE SIZE, from
price levels only: as other_companys_dividends.py counts them.

Price LEVELS only (two closes of two series on two days). No return, no
score. No call: the whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/other_companys_dividends_by_ruling.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import other_companys_dividends as base  # noqa: E402  (starts on the scratch database; its main() is not run)

import json  # noqa: E402
import statistics  # noqa: E402
from bisect import bisect_left  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, paths, prices, pull, results  # noqa: E402
from research.lab import double_dividends as dd  # noqa: E402
from research.lab import whose_dividends as whose  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "other_companys_dividends_by_ruling.json"
KEYS = ("COR", "DOC", "CADE")
THE_OTHER_COMPANYS_KEY = {"COR": "COR@2021-12-28"}            # whose own closes the step is held to (the owner, 12 Dec 2026, of COR)
EXPECTED_MATCH = {"COR": {"reading": whose.CONFIRMED},
                  "DOC": {"reading": whose.BETWEEN, "days": {whose.OWN: 0, whose.SHARED: 0, whose.OTHERS: 17},
                          "own_ex_days": {whose.ONCE: 31, whose.NO_STEP: 0, whose.ANOTHER_SIZE: 2, whose.CANNOT_TELL: 0},
                          "not_once": {"2019-08-02": whose.ANOTHER_SIZE, "2019-11-01": whose.ANOTHER_SIZE}},
                  "CADE": {"reading": whose.BETWEEN, "days": {whose.OWN: 0, whose.SHARED: 0, whose.OTHERS: 11},
                           "own_ex_days": {whose.ONCE: 23, whose.NO_STEP: 1, whose.ANOTHER_SIZE: 0, whose.CANNOT_TELL: 0},
                           "not_once": {"2021-12-14": whose.NO_STEP}}}
DOCS_ONE_DIVIDEND = {"2019-08-02": 0.37, "2019-11-01": 0.37}
CADES_OWN_MISSING = ("2021-12-14", 0.20)
HOLDS, INDEXES = base.HOLDS, base.INDEXES


def the_match_is_as_it_came(match: dict) -> list[str]:
    """What of the match is not as this script was written on: [] where all is as expected."""
    problems = []
    each = {item["key"]: item for item in match["each"]}
    for key, expected in EXPECTED_MATCH.items():
        got = each.get(key)
        if got is None or match["readings"].get(key) != expected["reading"]:
            problems.append(f"{key}: the match reads {match['readings'].get(key)!r}, not {expected['reading']!r}")
            continue
        for part in ("days", "own_ex_days"):
            if part in expected and got[part] != expected[part]:
                problems.append(f"{key}: {part} are {got[part]}, not {expected[part]}")
        not_once = {day: item["reads"] for day, item in got["each_own_ex_day"].items() if item["reads"] != whose.ONCE}
        if "not_once" in expected and not_once != expected["not_once"]:
            problems.append(f"{key}: the own ex-days that do not read once are {not_once}, not {expected['not_once']}")
    return problems


def touched(key: str, table_days: list, step_of: dict, members: dict, market: list) -> dict:
    """The member months whose hold has one of `table_days` after its entry and on or before its last day, by
    index and hold, and the size across each such hold from the steps (levels only)."""
    out = {}
    for index in INDEXES:
        mine = members[index][members[index]["key"] == key]
        by_hold = {}
        for hold in HOLDS:
            counts, sizes = {"discovery": 0, "validation": 0, "lockbox": 0}, []
            for got in mine.itertuples():
                entry = base.the_day(got.entry)
                at = bisect_left(market, entry)
                if at + hold >= len(market):
                    continue
                inside = [day for day in table_days if entry < day <= market[at + hold]]
                if inside:
                    counts[base.split_of(str(got.month))] += 1
                    product = 1.0
                    for day in inside:
                        product *= step_of[day]
                    sizes.append(100.0 * (product - 1.0))
            by_hold[str(hold)] = {"member_months": counts, "holds": len(sizes),
                                  "too_high_by_pct_largest": max(sizes) if sizes else None,
                                  "too_high_by_pct_middle": statistics.median(sizes) if sizes else None,
                                  "holds_too_high_by_more_than_1_pct": sum(size > 1.0 for size in sizes)}
        out[index] = {"member_months_of_the_key": int(len(mine)), "by_hold": by_hold}
    return out


def main() -> int:
    match = json.loads(base.MATCH.read_text(encoding="utf-8"))
    problems = the_match_is_as_it_came(match)
    if problems:
        print(f"STOP: the match is not as this script was written on: {problems}. Nothing is measured.")
        return 2
    asked = json.loads(base.ASKED.read_text(encoding="utf-8"))["tickers"]
    first = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", base.FIRST_LIST)).read_text(encoding="utf-8"))["rows"]
    earlier = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", base.EARLIER_LIST)).read_text(encoding="utf-8"))["rows"]
    files = prices.default_files()
    folder = {"first": files.first, "earlier": files.earlier}
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    market = calendar.covered(all_days, last_price_day=prices.last_price_day(files))
    members = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}

    each, stopped = [], []
    for key in KEYS:
        own = base.by_day(earlier, {item["symbol"] for item in asked[key]["asked"]})
        under_symbol = base.by_day(first, {key})
        others_key = THE_OTHER_COMPANYS_KEY.get(key)
        others_close = {day: close for day, close, _ in prices.own_bars(others_key, files)} if others_key else None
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
            item = {"rates_under_the_symbol": rates, "sorted": sort, "the_day_before": before.isoformat(),
                    "close_as_traded_the_day_before": raw[before], "the_series_step": the_step, "once_at_the_keys_own_close": the_once,
                    "rounding_allows": allowed, "reads": reads,
                    "the_price_the_step_implies": rate / (1.0 - 1.0 / the_step) if the_step > 1.0 else None}
            if others_close is None:
                ruled = whose.rule_day(sort, reads)
            else:
                others_before = max((d for d in others_close if d < day), default=None)
                # the other company's last own traded day before the ex-day; a close more than a week back is no close for the day
                if others_before is None or (day - others_before).days > 7 or rate >= others_close[others_before]:
                    reads_there = whose.NO_CLOSE
                    item.update({"the_other_companys_day_before": None, "the_other_companys_close_the_day_before": None,
                                 "once_at_the_other_companys_close": None})
                else:
                    once_there = dd.once(others_close[others_before], rate)
                    reads_there = whose.own_day_reads(the_step, once_there, allowed=allowed)
                    item.update({"the_other_companys_day_before": others_before.isoformat(),
                                 "the_other_companys_close_the_day_before": others_close[others_before],
                                 "once_at_the_other_companys_close": once_there, "off_once_at_the_other_companys_close": abs(the_step / once_there - 1.0)})
                item["reads_at_the_other_companys_close"] = reads_there
                ruled = whose.rule_day(sort, reads, at_the_other_companys_close=reads_there)
            item["ruled"] = ruled
            days[text] = item
        others = sorted(text for text, item in days.items() if item["ruled"] == whose.THE_OTHER_COMPANYS)
        owns = sorted(text for text, item in days.items() if item["ruled"] == whose.THE_KEYS_OWN)
        in_order = whose.in_order(others, owns)
        if not in_order:
            stopped.append(key)
        table_days = [date.fromisoformat(text) for text in others]
        step_of = {date.fromisoformat(text): days[text]["the_series_step"] for text in others}
        steps = [days[text]["the_series_step"] for text in others]
        found = {"key": key, "by": "the rule of 12 Dec 2026, held to the other company's own close" if others_key else "the rule of 11 Dec 2026, word for word",
                 "the_other_companys_key": others_key,
                 "rows_under_the_symbol": sum(len(rates) for rates in under_symbol.values()), "days_under_the_symbol": len(under_symbol),
                 "days_not_read": not_read,
                 "by_ruling": {kind: sum(item["ruled"] == kind for item in days.values())
                               for kind in (whose.THE_OTHER_COMPANYS, whose.THE_KEYS_OWN, whose.DAY_NOT_SETTLED)},
                 "the_other_companys": {"first": others[0] if others else None, "last": others[-1] if others else None,
                                        "smallest_step_pct": 100.0 * (min(steps) - 1.0) if steps else None,
                                        "largest_step_pct": 100.0 * (max(steps) - 1.0) if steps else None,
                                        "to_august_2021": sum(text < "2021-09-01" for text in others),
                                        "from_september_2021": sum(text >= "2021-09-01" for text in others)},
                 "the_keys_own": {"first": owns[0] if owns else None, "last": owns[-1] if owns else None},
                 "in_order": in_order, "not_settled_days": {text: item for text, item in days.items() if item["ruled"] == whose.DAY_NOT_SETTLED},
                 "what_a_fix_would_touch": touched(key, table_days, step_of, members, market),
                 "rows_for_a_table": [{"key": key, "symbol": key, "ex_day": text, "rate": sum(days[text]["rates_under_the_symbol"]),
                                       "the_series_step": round(days[text]["the_series_step"], 6)} for text in others] if in_order else [],
                 "each_day": days}
        if others_key:
            found["read_once_at_the_other_companys_close_and_at_the_keys_own_too"] = sorted(
                text for text in others if days[text]["reads"] == whose.ONCE)
        each.append(found)

    # DOC's two own ex-days held to ONE dividend, and CADE's own dividend the series lacks: levels, for the record of his rulings
    def own_day(key: str, text: str) -> dict:
        day = date.fromisoformat(text)
        for piece, raw_rows, own_days in prices._own_pieces(key, files):
            if day in own_days:
                raw = {date.fromisoformat(r[0]): float(r[1]) for r in raw_rows}
                adjusted = {date.fromisoformat(r[0]): float(r[1]) for r in prices._load(folder[piece], "all", key)["rows"] if r[1]}
                before = max(d for d in own_days if d < day)
                return {"the_day_before": before.isoformat(), "close_as_traded_the_day_before": raw[before],
                        "the_series_step": dd.step(raw[before], adjusted[before], raw[day], adjusted[day]),
                        "rounding_allows": dd.allowed(raw[before], adjusted[before], raw[day], adjusted[day])}
        raise ValueError(f"{key} {text}: not one of the key's own traded days")

    docs = {}
    for text, rate in DOCS_ONE_DIVIDEND.items():
        got = own_day("DOC", text)
        one = dd.once(got["close_as_traded_the_day_before"], rate)
        docs[text] = {**got, "one_dividend_of": rate, "once": one, "off_once_pct": 100.0 * abs(got["the_series_step"] / one - 1.0),
                      "rounding_allows_pct": 100.0 * got["rounding_allows"],
                      "reads_once": bool(abs(got["the_series_step"] / one - 1.0) <= got["rounding_allows"])}
    text, rate = CADES_OWN_MISSING
    got = own_day("CADE", text)
    missing_day = date.fromisoformat(text)
    cades = {"day": text, "rate": rate, **got, "the_dividend_over_the_close_pct": 100.0 * rate / got["close_as_traded_the_day_before"],
             "what_one_dividend_would_take_out_pct": 100.0 * (dd.once(got["close_as_traded_the_day_before"], rate) - 1.0),
             "member_months_whose_hold_contains_the_day": {
                 index: {hold: one["member_months"] for hold, one in found["by_hold"].items()}
                 for index, found in touched("CADE", [missing_day], {missing_day: 1.0}, members, market).items()},
             "fixed": False, "why": "a known limit (the owner, 12 Dec 2026): under the existing limit on dividends missing from Alpaca's list"}

    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "price levels (the adjusted close against the close as traded on the same day, on two days) and a count from days; "
                           "no return, score or IC; nothing is fixed here",
           "keys": list(KEYS), "stopped_on_the_order": stopped, "each": each,
           "docs_two_own_ex_days_held_to_one_dividend": docs, "cades_own_dividend_the_series_lacks": cades}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for item in each:
        other = item["the_other_companys"]
        steps = (f"steps {other['smallest_step_pct']:.3f}% to {other['largest_step_pct']:.3f}%" if other["first"] else "no such day")
        print(f"   {item['key']:5s} days under the symbol {item['days_under_the_symbol']} (not read {item['days_not_read']}) | {item['by_ruling']} | "
              f"the other company's {other['first']} to {other['last']}, {steps}, {other['to_august_2021']} to Aug 2021 and "
              f"{other['from_september_2021']} from Sept 2021 | the key's own {item['the_keys_own']['first']} to {item['the_keys_own']['last']} | "
              f"in order {item['in_order']} | rows for a table {len(item['rows_for_a_table'])}")
        if item.get("read_once_at_the_other_companys_close_and_at_the_keys_own_too") is not None:
            print(f"         ruled the other company's though the step also reads once at the key's own close: "
                  f"{item['read_once_at_the_other_companys_close_and_at_the_keys_own_too']}")
        if item["not_settled_days"]:
            print(f"         NOT SETTLED: {sorted(item['not_settled_days'])}")
        for index in INDEXES:
            got = item["what_a_fix_would_touch"][index]
            if not got["member_months_of_the_key"]:
                continue
            print(f"         {index}: " + "; ".join(
                f"{hold}d {sum(one['member_months'].values())} months {list(one['member_months'].values())} "
                f"largest {one['too_high_by_pct_largest'] if one['too_high_by_pct_largest'] is None else round(one['too_high_by_pct_largest'], 2)}% "
                f"over 1%: {one['holds_too_high_by_more_than_1_pct']}" for hold, one in got["by_hold"].items()))
    for text, one in docs.items():
        print(f"   DOC   {text} held to one dividend of {one['one_dividend_of']}: off by {one['off_once_pct']:.4f}%, rounding allows "
              f"{one['rounding_allows_pct']:.4f}% | reads once: {one['reads_once']}")
    print(f"   CADE  {cades['day']} its own dividend of {cades['rate']} is {cades['the_dividend_over_the_close_pct']:.2f}% of the close the day before "
          f"({cades['close_as_traded_the_day_before']}); the series' step that day {cades['the_series_step']:.6f} | member months whose hold contains "
          f"it: {cades['member_months_whose_hold_contains_the_day']}")
    print(f"stopped on the order: {stopped} | wrote {OUT.name}")
    return 2 if stopped else 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
