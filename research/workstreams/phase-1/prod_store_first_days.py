"""Two things the listing of production's spans left open (8 Dec 2026).
Written and committed before it is run, AND AFTER the listing's result was
seen (results/prod_store_before_listing.json): these are further looks at
the same saved rows, added because of what that result showed. Said plainly.

WHAT WAS SEEN FIRST. (1) The listing's count "the store is about 400 days
long" was a poor measure and is not used: a store that began as one 400-day
fetch keeps growing at its newest end, so its length says little. It found 6
of the 400 S&P 400 tickers, while 398 of them begin later than the
validation's span for no reason the lab knows. (2) One ticker besides SW is
listed: EXE, "a gap". Production's store for it begins on 30 October 2020;
the lab's own traded bars begin on 10 February 2021 after 229 days with no
traded bar.

NO CALL. It reads the rows saved by the read of production's spans, the
scratch database's stored bars (Phase 0's pull of 2 December 2026) and the
lab's own price file, with the network blocked.

PART 1. WHEN THE STORES BEGIN, as counts and no ticker named. For each of
today's two index lists: the tickers' first stored days counted by month; the
single commonest first stored day and how many tickers share it; and how many
begin within 4 days of 22 September 2025, which is 400 days before 27 October
2026 (the day production's rows for CR were first written, the size of the
weekly leaderboard's fetch).

PART 2. EXE BEFORE 10 FEBRUARY 2021, levels only (days, closes as stored,
volume; no price change is computed). From the scratch database's bars for
EXE under "alpaca", which the engine's own code fetched on 2 December 2026:
how many are dated before 10 February 2021, how many of those have no
volume, how many different closes they hold, and the first and last of them.
And from the lab's raw file for the key: its last traded bar before the gap
and its first after. THESE ARE NOT PRODUCTION'S ROWS: production's bars were
not read (the read was an aggregate). What the scratch store holds for those
days is what the same engine code got from Alpaca five days ago, and no more
than that is claimed. No company is named for the earlier bars: nothing here
reads a filing.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/prod_store_first_days.py <the day of the read>
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, prices, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"       # the source is named; only stored bars are read

import json  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402

from engine import cache, universe  # noqa: E402
from research.lab import engine_pin  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "prod_store_first_days.json"
INDEXES = ("sp500", "sp400")
LEADERBOARD_FIRST_DAY = date(2025, 9, 22)            # 400 days before 27 October 2026
NEAR = timedelta(days=4)
TICKER, OWN_FROM = "EXE", date(2021, 2, 10)


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("say the day of the read (the folder under raw/prod_bars), as 2026-12-07")
        return 2
    saved = json.loads(paths.must_exist(paths.raw("prod_bars", argv[0], "store_spans.json")).read_text(encoding="utf-8"))
    stored = {row["ticker"]: row for row in saved["rows"] if row["source"] == "alpaca"}

    part_1 = {}
    for index in INDEXES:
        firsts = [date.fromisoformat(stored[ticker]["first_day"]) for ticker in (t.strip().upper() for t in universe.tickers(index)) if ticker in stored]
        by_month = Counter(day.strftime("%Y-%m") for day in firsts)
        commonest, shared = Counter(firsts).most_common(1)[0]
        part_1[index] = {"tickers_stored": len(firsts), "first_stored_day_by_month": dict(sorted(by_month.items())),
                         "commonest_first_stored_day": commonest.isoformat(), "tickers_that_share_it": shared,
                         "begin_within_4_days_of_22_september_2025": sum(abs((day - LEADERBOARD_FIRST_DAY).days) <= NEAR.days for day in firsts),
                         "earliest": min(firsts).isoformat(), "latest": max(firsts).isoformat()}
        print(f"PART 1. {index}: {len(firsts)} stored | commonest first stored day {commonest} ({shared} tickers) | within 4 days of "
              f"{LEADERBOARD_FIRST_DAY}: {part_1[index]['begin_within_4_days_of_22_september_2025']} | by month {dict(sorted(by_month.items()))}",
              flush=True)

    rows = [row for row in cache.get_price_history(TICKER, "alpaca", date(2016, 1, 1), date(2026, 12, 31))]
    before = [row for row in rows if row["date"] < OWN_FROM]
    files = prices.default_files()
    own = prices.own_bars(TICKER, files)
    own_before = [bar for bar in own if bar[0] < OWN_FROM]
    part_2 = {
        "ticker": TICKER, "production": {key: stored[TICKER][key] for key in ("first_day", "last_day", "bars")},
        "the_scratch_store": {
            "bars": len(rows), "first_day": rows[0]["date"].isoformat() if rows else None,
            "bars_before_10_february_2021": len(before), "of_them_with_no_volume": sum(not row["volume"] for row in before),
            "different_closes_among_them": len({row["close"] for row in before}),
            "first_of_them": {"day": before[0]["date"].isoformat(), "close": before[0]["close"], "volume": before[0]["volume"]} if before else None,
            "last_of_them": {"day": before[-1]["date"].isoformat(), "close": before[-1]["close"], "volume": before[-1]["volume"]} if before else None,
            "first_bar_from_10_february_2021": next(({"day": row["date"].isoformat(), "close": row["close"], "volume": row["volume"]}
                                                     for row in rows if row["date"] >= OWN_FROM), None)},
        "the_labs_own_traded_bars": {
            "last_before_the_gap": {"day": own_before[-1][0].isoformat(), "close_as_traded": own_before[-1][1], "volume": own_before[-1][2]} if own_before else None,
            "first_after_it": next(({"day": bar[0].isoformat(), "close_as_traded": bar[1], "volume": bar[2]} for bar in own if bar[0] >= OWN_FROM), None),
            "traded_bars_before_10_february_2021": len(own_before)},
        "said": "the scratch store's rows are the engine's fetch of 2 December 2026, not production's rows"}
    print(f"PART 2. {TICKER}: production {part_2['production']} | the scratch store {part_2['the_scratch_store']} | "
          f"the lab's own traded bars {part_2['the_labs_own_traded_bars']}", flush=True)

    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run and after the listing was seen",
                            "the_read": {"read_at_utc": saved["read_at_utc"], "file": f"raw/prod_bars/{argv[0]}/store_spans.json"},
                            "part_1_when_the_stores_begin": part_1, "part_2_exe_before_10_february_2021": part_2}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main(sys.argv[1:]))
