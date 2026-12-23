"""How many member months lose their twelve-month momentum if a look-back may
not cross a cut in a name's bars? A COUNT for the owner, made before the loader of
plan task 2.14 is designed. NOTHING IS BUILT.

DATES ONLY: the days of each name's own traded bars and how each stretch
ends (research.lab.prices.stretches_for), and the monthly membership tables.
No close is compared, no return, no score. Written and committed before it is
run.

WHY. The engine's twelve-month momentum needs 253 bars inside the 400
calendar days before the day a month is scored (engine.screener). A name's
bars come as stretches (research.lab.series.own_stretches, and the cuts the
price-series door adds). A return never crosses the end of a stretch unless
the join is shown to be the same shares ("joins the next"). The same must be
decided for momentum: the loader either hands the engine ONLY the bars since
the last cut, or every bar the name has.

WHAT IS COUNTED, on every member month of both indexes, split at 1 September
2021:
  A SEGMENT is a run of stretches joined as the same shares.
  NO YEAR SINCE THE CUT: the segment that holds the name's latest bar on or
      before the scoring day has fewer than 253 bars in the look-back, and
      the name's bars in the look-back, all segments together, number 253 or
      more. These are the months that lose twelve-month momentum under "only
      the bars since the last cut" and keep it under "every bar".
  They are counted by how the stretch BEFORE the segment ends: "no return
  across" (a join or an event ruled to carry no return), "gone" (a gap of
  more than 30 days, or another company's bars follow), "not ruled".
  Beside them, for scale: the member months with fewer than 253 bars in the
  look-back whichever way it is done (a new listing; every month scored
  before January 2017, because the first bar is 4 January 2016).

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/momentum_across_cuts_count.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

from bisect import bisect_right  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from engine import screener  # noqa: E402
from research.lab import engine_pin, locks, prices, results  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "momentum_across_cuts_count.json"
YEAR_OF_BARS = screener.MOMENTUM_12_1_LOOKBACK_DAYS + 1
LOOK_BACK = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
INDEXES = ("sp500", "sp400")


def the_day(value) -> date:
    return date.fromisoformat(str(value)[:10])


def segments_of(stretches: list[dict]) -> list[dict]:
    """[{"days", "cut_before"}]: runs of stretches joined as the same shares, in date order; cut_before
    is how the stretch before the run ends (None for the first)."""
    ordered = sorted(stretches, key=lambda s: s["closes"].index[0])
    out: list[dict] = []
    for i, stretch in enumerate(ordered):
        days = list(stretch["closes"].index)
        if out and ordered[i - 1]["ends"] == "joins the next":
            out[-1]["days"] += days
        else:
            out.append({"days": days, "cut_before": ordered[i - 1]["ends"] if i else None,
                        "why": ordered[i - 1].get("why") if i else None})
    return out


def within(days: list[date], lo: date, hi: date) -> int:
    return bisect_right(days, hi) - bisect_right(days, lo)


def main() -> int:
    files = prices.default_files()
    members = pd.concat([pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES])
    segments: dict[str, list[dict]] = {}
    errors: dict[str, str] = {}
    lost, either_way, rows = Counter(), Counter(), []
    member_months = Counter()
    for got in members.itertuples():
        key, as_of, entry = got.key, the_day(got.as_of), the_day(got.entry)
        part = "before_1_september_2021" if entry < locks.LOCK_DATE else "from_1_september_2021"
        member_months[part] += 1
        if key not in segments:
            try:
                segments[key] = segments_of(prices.stretches_for(key, files))
            except (ValueError, FileNotFoundError) as exc:
                errors[key] = f"{type(exc).__name__}: {str(exc)[:160]}"
                segments[key] = []
        mine = segments[key]
        started = [s for s in mine if s["days"][0] <= as_of]
        if not started:
            continue
        current = started[-1]
        here = within(current["days"], as_of - LOOK_BACK, as_of)
        every = sum(within(s["days"], as_of - LOOK_BACK, as_of) for s in started)
        if every < YEAR_OF_BARS:
            either_way[part] += 1
        elif here < YEAR_OF_BARS:
            lost[(part, current["cut_before"])] += 1
            rows.append({"key": key, "universe": got.universe, "month": got.month, "bars_since_the_cut": here, "bars_in_all": every,
                         "the_stretch_before_ends": current["cut_before"], "why": (current["why"] or "")[:140]})
    by_name = Counter((row["key"], row["the_stretch_before_ends"]) for row in rows)
    out = {"run": engine_pin.stamp(), "what_this_is": "a count from dates; nothing is built, no close is compared, no return or score",
           "rule": "this script's docstring, committed before the run", "a_year_of_bars": YEAR_OF_BARS,
           "look_back_calendar_days": screener.MOMENTUM_LOOKBACK_DAYS, "member_months": dict(member_months),
           "no_year_since_the_cut": {part: {str(kind): lost[(part, kind)] for (p, kind) in sorted(lost, key=str) if p == part}
                                     for part in ("before_1_september_2021", "from_1_september_2021")},
           "no_year_of_bars_either_way": dict(either_way),
           "by_name": [{"key": key, "the_stretch_before_ends": kind, "member_months": n} for (key, kind), n in sorted(by_name.items())],
           "load_errors": errors, "each": rows}
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())
    print(f"member months: {dict(member_months)}")
    print(f"NO YEAR SINCE THE CUT (lost under 'only the bars since the last cut'): {out['no_year_since_the_cut']}")
    print(f"no year of bars either way: {dict(either_way)}")
    for item in out["by_name"]:
        print(f"   {item['key']:16s} {item['member_months']:3d}  after a stretch that ends: {item['the_stretch_before_ends']}")
    print(f"load errors: {errors}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
