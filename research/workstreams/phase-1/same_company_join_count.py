"""How many member months would a same-company join recover? A COUNT. NOTHING
IS BUILT AND NO SERIES IS JOINED. (the owner, 7 Dec 2026: "Howmet: do not join the
series yet. Measure first, without building: how many member months (returns
and momentum) would a same-company join recover? Count AA 2016, ARNC/HWM 2020
and any other case where a member's ticker passed to a company it spun off,
with one SEC company number on both sides, cited. Bring me the count.")

DATES ONLY. No close is read, no return is computed. What is read: the two
monthly membership tables, the trading calendar, and the DAYS of each name's
own traded bars (research.lab.prices), and how each name's stretch before the
day ends (the word, not a number).

THE RULE, written and committed before the count was run.

A CASE is a member whose ticker, from the day P, is the ticker of a company
it handed out to its own holders, while the member itself trades on under
another ticker, with one SEC company number for the member on both sides.

HOW THE CASES WERE LOOKED FOR (lists only):
  - every SEC company number that sits under more than one key in the lab's
    universe tables: 17 of them. Two passes of this kind are among them, both
    of one company (0000004281: AA to ARNC on 1 November 2016, ARNC to HWM on
    1 April 2020). The other 16 are renames, share classes, mergers and one
    bankruptcy gap, with nothing handed out as a ticker passed.
  - every key whose two price files meet at a join ruled "not one for one"
    (price_pieces.csv: BBWI, SKYD, CXT, PRG, JHG, UAA). In two the old ticker
    passed to the company handed out, by the company's own filing and the
    bars: PRG (AAN to PRG, 1 December 2020) and CXT (CR to CXT, 4 April 2023).
The four cases, and what each rests on, are in CASES below. Two joins of a
like kind are counted BESIDE them and are not his case: BBWI (3 August 2021:
Victoria's Secret was handed out, but the old ticker LB did not pass to it)
and UAA (8 April 2016: a class of share was handed out, not a company).
JHG and SKYD are mergers.

WHAT IS COUNTED, for each case, on every member month of the name (either
index), split at 1 September 2021:
  RETURNS    the member months whose holding period contains the day P (entered
             before P, ending on or after it), at 21, 63, 126 and 252 trading
             days; and the month ENTERED on P where it is ruled to have no
             return (no_return_months.csv). Beside the count: how the stretch
             before P ends in the lab today, because that says what such a
             month gets now ("gone": a return cut short at the last bar before
             P, the rule for a delisted name; "no return across": no return).
  MOMENTUM   the member months scored after P whose bars AFTER P number fewer
             than 253 in the engine's look-back of 400 calendar days: no
             twelve-month momentum (the engine then falls back to about six
             months, and has nothing under 20 bars). And how many of those
             would have 253 with the bars before P counted too: what a join
             would recover. The months of 2016 that lack a year of bars on any
             count (the first bar is 4 January 2016) are not recovered and are
             shown apart.
A JOIN HERE WOULD NOT BE ONE SHARE FOR ONE: something of value was handed out
on P. An honest join needs the engine's spin-off factor on P (the new
company's first close and the filing's rate), as the price-series door does
inside one file. That is said with the count; it is not built.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/same_company_join_count.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from bisect import bisect_left  # noqa: E402
from datetime import date, timedelta  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from engine import screener  # noqa: E402
from research.lab import calendar, engine_pin, locks, prices, results  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "same_company_join_count.json"
HOLDS = (21, 63, 126, 252)
INDEXES = ("sp500", "sp400")
YEAR_OF_BARS = screener.MOMENTUM_12_1_LOOKBACK_DAYS + 1          # 253: what the engine needs for the twelve-month figure
LOOK_BACK = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)      # 400 calendar days
NO_MOMENTUM_UNDER = 20                                           # engine.screener._compute_momentum_raw

# before: (key, piece or None) whose own bars are the member's up to the day before P; after: the same from P.
CASES = [
    {"case": "Alcoa Inc. to Arconic Inc.", "his_case": True, "day": "2016-11-01", "before": ("AA", "earlier"), "after": ("ARNC", None),
     "sec_number": "0000004281",
     "rests_on": "predecessors.csv (AA, 2016-01-04 to 2016-10-31, 0000004281: the only candidate whose own annual report states AA); "
                 "settled_names.csv (ARNC: 0000004281 states ARNC in its annual reports filed 2017 to 2020); price_pieces.csv (AA: from "
                 "1 November 2016 the bars under AA are the new Alcoa Corporation's, another company number). THE HAND-OUT'S OWN FILING "
                 "(its rate) HAS NOT BEEN READ."},
    {"case": "Arconic Inc. to Howmet Aerospace", "his_case": True, "day": "2020-04-01", "before": ("ARNC", None), "after": ("HWM", None),
     "sec_number": "0000004281",
     "rests_on": "the company's current report 0001104659-20-043824: 'received one share of Arconic Corporation common stock for every "
                 "four shares of the Company's common stock held as of the Record Date' (split_list_rulings.csv); settled_names.csv "
                 "(0000004281, then Arconic Inc., now Howmet Aerospace; 0001790982 is Arconic Corp, the company spun off on 1 April 2020)."},
    {"case": "Aaron's Holdings to PROG Holdings", "his_case": True, "day": "2020-12-01", "before": ("PRG", "earlier"), "after": ("PRG", "first"),
     "sec_number": "the number PRG has today (Aaron's, Inc. before October 2020 has another: predecessors.csv)",
     "rests_on": "the company's current report 0001193125-20-306234: its shareholders 'received one share of Aaron's SpinCo's common "
                 "stock for every two shares of common stock of the Company', and its own stock 'began regular-way trading ... under the "
                 "symbol PRG ... on December 1, 2020'; from that day the bars under AAN are another company's (price_pieces.csv)."},
    {"case": "Crane Holdings to Crane NXT", "his_case": True, "day": "2023-04-04", "before": ("CXT", "earlier"), "after": ("CXT", "first"),
     "sec_number": "0000025445",
     "rests_on": "the company's current report 0001193125-23-089723: 'one share of Crane Company's common stock ... for every one share "
                 "of Crane NXT Common Stock held', its own stock to 'commence trading under its new symbol CXT' on 4 April 2023; SEC's "
                 "dated ticker lists carry 0000025445 as CR to 2023-04-02 and CXT after (price_pieces.csv)."},
    {"case": "L Brands to Bath & Body Works (NOT his case: the old ticker did not pass to the company handed out)", "his_case": False,
     "day": "2021-08-03", "before": ("BBWI", "earlier"), "after": ("BBWI", "first"), "sec_number": "0000701985",
     "rests_on": "the company's current report 0001140361-21-026658: a 'distribution ... of 100% of the shares of Victoria's Secret "
                 "common stock to holders of Bath & Body Works common stock' (price_pieces.csv)."},
    {"case": "Under Armour class A, UA to UAA (NOT his case: a class of share was handed out, not a company)", "his_case": False,
     "day": "2016-04-08", "before": ("UAA", "earlier"), "after": ("UAA", "first"), "sec_number": "0001336917",
     "rests_on": "the company's current report 0001336917-16-000068: 'the issuance of the Company's new Class C non-voting common stock "
                 "through a stock dividend to existing shareholders' (price_pieces.csv)."},
]


def the_day(value) -> date:
    return value.date() if hasattr(value, "date") and not isinstance(value, date) else value


def trading_days() -> list[date]:
    path = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))
    return sorted(date.fromisoformat(json.loads(line)["date"])
                  for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def own_days(key: str, piece: str | None, files: prices.Files) -> list[date]:
    """The days of a key's own traded bars; of one piece of it where a piece is named."""
    days: set[date] = set()
    for name, _, own in prices._own_pieces(key, files):
        if piece is None or name == piece:
            days |= own
    return sorted(days)


def by_lock(months: list[tuple[str, date]]) -> dict:
    return {"before_1_september_2021": sorted(m for m, entry in months if entry < locks.LOCK_DATE),
            "from_1_september_2021": sorted(m for m, entry in months if entry >= locks.LOCK_DATE)}


def counted(split: dict) -> dict:
    return {part: len(months) for part, months in split.items()}


def main() -> int:
    files = prices.default_files()
    market = calendar.covered(trading_days(), last_price_day=prices.last_price_day(files))
    members = pd.concat([pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES])
    ruled_none = prices.default_no_return_months()
    rows = []
    for case in CASES:
        day = date.fromisoformat(case["day"])
        (key_before, piece_before), (key_after, piece_after) = case["before"], case["after"]
        days_before = [d for d in own_days(key_before, piece_before, files) if d < day]
        days_after = [d for d in own_days(key_after, piece_after, files) if d >= day]
        mine = members[members["key"].isin({key_before, key_after})]
        holds = {hold: [] for hold in HOLDS}
        entered_on_the_day, lost, recovered, no_year_either_way, under_20 = [], [], [], [], []
        for got in mine.itertuples():
            as_of, entry = the_day(got.as_of), the_day(got.entry)
            label = f"{got.month} {got.key} {got.universe}"
            at = bisect_left(market, entry)
            for hold in HOLDS:
                if at + hold < len(market) and entry < day <= market[at + hold]:
                    holds[hold].append((label, entry))
            if entry == day and (got.key, got.universe, got.month) in ruled_none:
                entered_on_the_day.append((label, entry))
            if as_of >= day and got.key == key_after:
                after = sum(as_of - LOOK_BACK < d <= as_of for d in days_after)
                both = after + sum(as_of - LOOK_BACK < d <= as_of for d in days_before)
                if after < YEAR_OF_BARS:
                    lost.append((label, entry))
                    (recovered if both >= YEAR_OF_BARS else no_year_either_way).append((label, entry))
                    if after < NO_MOMENTUM_UNDER:
                        under_20.append((label, entry))
        before_stretches = prices.stretches_for(key_before, files)
        ends = sorted({s["ends"] for s in before_stretches if s["closes"].index[-1] < day and s["closes"].index[-1] >= day - timedelta(days=10)})
        row = {"case": case["case"], "his_case": case["his_case"], "the_day": case["day"], "before": list(case["before"]),
               "after": list(case["after"]), "sec_number": case["sec_number"], "rests_on": case["rests_on"],
               "last_own_bar_before_the_day": days_before[-1].isoformat() if days_before else None,
               "first_own_bar_from_the_day": days_after[0].isoformat() if days_after else None,
               "member_months_of_the_name": int(len(mine)),
               "how_the_stretch_before_the_day_ends_today": ends,
               "returns": {"month_entered_on_the_day_ruled_no_return": by_lock(entered_on_the_day),
                           "holds_that_contain_the_day": {str(hold): by_lock(holds[hold]) for hold in HOLDS}},
               "momentum": {"member_months_with_no_twelve_month_momentum_from_the_bars_after_the_day": by_lock(lost),
                            "of_them_a_join_would_recover": by_lock(recovered),
                            "of_them_no_year_of_bars_either_way": by_lock(no_year_either_way),
                            "of_them_under_20_bars_no_momentum_at_all": by_lock(under_20)}}
        rows.append(row)

    def total(pick, part, his=True):
        return sum(len(pick(row)[part]) for row in rows if row["his_case"] == his)

    parts = ("before_1_september_2021", "from_1_september_2021")
    totals = {name: {
        "month_entered_on_the_day_ruled_no_return": {p: total(lambda r: r["returns"]["month_entered_on_the_day_ruled_no_return"], p, his) for p in parts},
        "holds_that_contain_the_day": {str(h): {p: total(lambda r, h=h: r["returns"]["holds_that_contain_the_day"][str(h)], p, his) for p in parts} for h in HOLDS},
        "no_twelve_month_momentum": {p: total(lambda r: r["momentum"]["member_months_with_no_twelve_month_momentum_from_the_bars_after_the_day"], p, his) for p in parts},
        "momentum_a_join_would_recover": {p: total(lambda r: r["momentum"]["of_them_a_join_would_recover"], p, his) for p in parts},
    } for name, his in (("his_cases", True), ("the_two_like_joins_beside_them", False))}
    out = {"run": engine_pin.stamp(), "what_this_is": "a count from dates; nothing is built, no close is read, no return is computed",
           "rule": "this script's docstring, committed before the run",
           "a_year_of_bars": YEAR_OF_BARS, "look_back_calendar_days": screener.MOMENTUM_LOOKBACK_DAYS,
           "totals": totals, "each": rows}
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    for row in rows:
        r, m = row["returns"], row["momentum"]
        print(f"\n{row['case']} | {row['the_day']} | last bar before {row['last_own_bar_before_the_day']}, first from {row['first_own_bar_from_the_day']} "
              f"| the stretch before ends today: {row['how_the_stretch_before_the_day_ends_today']}")
        print(f"   entered on the day, ruled no return: {counted(r['month_entered_on_the_day_ruled_no_return'])} "
              f"{r['month_entered_on_the_day_ruled_no_return']['before_1_september_2021'] + r['month_entered_on_the_day_ruled_no_return']['from_1_september_2021']}")
        for hold in HOLDS:
            got = r["holds_that_contain_the_day"][str(hold)]
            print(f"   holds of {hold:3d} days that contain the day: {counted(got)} {(got['before_1_september_2021'] + got['from_1_september_2021'])[:14]}")
        lost = m["member_months_with_no_twelve_month_momentum_from_the_bars_after_the_day"]
        print(f"   no twelve-month momentum: {counted(lost)} {(lost['before_1_september_2021'] + lost['from_1_september_2021'])}")
        print(f"      a join would recover {counted(m['of_them_a_join_would_recover'])}; no year of bars either way "
              f"{counted(m['of_them_no_year_of_bars_either_way'])} {m['of_them_no_year_of_bars_either_way']['before_1_september_2021']}; "
              f"under 20 bars {counted(m['of_them_under_20_bars_no_momentum_at_all'])}")
    print(f"\ntotals: {json.dumps(totals, indent=1)}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
