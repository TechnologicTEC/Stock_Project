"""Which tickers of today's index lists does production store bars for from
before the present company's own bars begin? (the owner, 8 Dec 2026: "Use it to
list any other ticker whose stored bars begin before its company listed
(cases like SW), for the Phase 4 list.") Written and committed BEFORE the
read of production's spans is sent (prod_store_spans_read.py).

NO CALL. It reads the rows that read saves under the data folder and the
lab's own files, with the network blocked.

WHO IS JUDGED: the tickers of today's two public index lists
(engine/data/sp500.txt and sp400.txt). A ticker in production's store that is
on neither list is COUNTED AND NOT NAMED: it may be there because somebody
holds or watches it, and nothing per account is published.

"ITS COMPANY LISTED" is read from what the lab holds, and nothing is looked
up or guessed here. For a ticker, F is THE FIRST DAY OF THE BARS THE LAB
RULES TO BE THE PRESENT COMPANY'S OWN: the first day of the segment the lab's
loader hands over on the key's last own day
(research.lab.loader.segment_closes on research.lab.prices.stretches_for:
after every ruling, piece, cut and the gap rule). The lab's files begin on 4
January 2016 and production's store later, so F is after production's first
stored day only where the lab cuts the key inside the stored span.

A TICKER IS LISTED when production's first stored day under the source
"alpaca" is EARLIER than F. Each comes with:
  - production's first and last stored day and its count of bars;
  - F, and how many market days lie from production's first stored day to
    the day before F (AAPL's traded days in the lab's first pull). The read
    is an aggregate, so this is AT MOST how many of the stored bars are from
    before F, not a count of them;
  - THE KIND, from how the lab's bars before F end:
      "another company's bars"   the key's own bars begin at F by a ruling or
                                 a piece (SW's kind), or the stretch before
                                 ends "gone" because the bars that follow are
                                 another company's;
      "a gap"                    the stretch before ends "gone" at a gap of
                                 more than 30 days with no traded bar;
      "no return across"         the stretch before ends at a day ruled to
                                 carry no return (a merger that is not one
                                 share for one; a ticker passed to a company
                                 the member handed out). The same ticker and
                                 maybe the same business: LISTED APART, for
                                 the owner to say whether it is a case like SW;
      "not ruled"                the join before F has no ruling;
      "the lab's file begins later"  no cut: the lab's first bar for the key
                                 is F and production stores earlier days.
  - the lab's own words for the cut (the ruling's reason, or the stretch's).
KNOWN BEFOREHAND, and it must come out so or the script says so: SW is listed
as another company's bars, with F = 8 July 2024 and production's first
stored day 28 July 2020 (results/prod_bars_read.json). CR is NOT listed
(F = 4 April 2023; production's first stored day is 22 September 2025).

NOT JUDGED, and named: a ticker of the lists that production stores bars for
and the lab has no price file for.

ALSO COUNTED, for what the owner asked about the monthly job (counts by index, no
ticker named): of each list's tickers, how many production stores bars for;
how many of those begin on or before the first day the validation's span
reads plus 4 days (the engine's own tolerance: 15 December 2020 for the S&P
500's window, 10 November 2020 for the S&P 400's); how many begin later and
at F or within 4 days of it (a company that listed inside the span); and how
many begin later for neither reason. And the same split by how long the
store runs: the count of tickers whose store begins within 30 days of 400
days before its last stored day (the weekly leaderboard's window).

NOTHING IS ADDED TO THE PHASE 4 LIST BY THIS SCRIPT. The list goes to the owner.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/prod_store_before_listing.py <the day of the read>
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import loader, paths, prices, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
from bisect import bisect_left  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402

from engine import universe  # noqa: E402
from research.lab import engine_pin  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "prod_store_before_listing.json"
SPAN_STARTS = {"sp500": date(2020, 12, 15), "sp400": date(2020, 11, 10)}     # 260 days before each stored window's start
NEAR = timedelta(days=4)                                                    # engine.price_history._STALE_TOLERANCE_DAYS
LEADERBOARD_DAYS, LEADERBOARD_SLACK = 400, timedelta(days=30)
KNOWN = {"SW": ("another company's bars", date(2024, 7, 8)), "CR": (None, date(2023, 4, 4))}


def first_own_day(key: str, files: prices.Files) -> tuple[date | None, str | None, str]:
    """(F, how the lab's bars before F end, the lab's words for it). (None, None, "") with no price file."""
    stretches = prices.stretches_for(key, files, adjusted="split")
    if not stretches:
        return None, None, ""
    ordered = sorted(stretches, key=lambda stretch: stretch["closes"].index[0])
    last_day = max(stretch["closes"].index[-1] for stretch in ordered)
    closes, how = loader.segment_closes(ordered, last_day)
    first = closes.index[0]
    place = next(k for k, stretch in enumerate(ordered) if stretch["closes"].index[0] == first)      # the segment's first stretch
    words = ordered[place - 1].get("why", "") if place > 0 else ""
    return first, how["cut_before"], words


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("say the day of the read (the folder under raw/prod_bars), as 2026-12-08")
        return 2
    saved = json.loads(paths.must_exist(paths.raw("prod_bars", argv[0], "store_spans.json")).read_text(encoding="utf-8"))
    stored = {row["ticker"]: row for row in saved["rows"] if row["source"] == "alpaca"}
    other_sources = Counter(row["source"] for row in saved["rows"] if row["source"] != "alpaca")
    lists = {index: [ticker.strip().upper() for ticker in universe.tickers(index)] for index in SPAN_STARTS}
    on_a_list = {ticker for found in lists.values() for ticker in found}
    files = prices.default_files()
    with open(files.rulings, encoding="utf-8", newline="") as handle:
        rulings = {row["key"]: row for row in csv.DictReader(handle)}
    market_days = [day for day, _, _ in prices.own_bars("AAPL", files)]

    listed, not_judged, counts = [], [], {}
    for index, tickers in lists.items():
        tally = Counter()
        for ticker in tickers:
            if ticker not in stored:
                tally["no_stored_bars"] += 1
                continue
            row = stored[ticker]
            first_stored, last_stored = date.fromisoformat(row["first_day"]), date.fromisoformat(row["last_day"])
            tally["stored"] += 1
            own_from, cut_before, words = first_own_day(ticker, files)
            if abs((last_stored - first_stored).days - LEADERBOARD_DAYS) <= LEADERBOARD_SLACK.days:
                tally["store_is_about_400_days_long"] += 1
            if first_stored <= SPAN_STARTS[index] + NEAR:
                tally["begins_on_or_before_the_span"] += 1
            elif own_from is not None and first_stored <= own_from + NEAR:
                tally["begins_later_at_the_companys_first_own_day"] += 1
            else:
                tally["begins_later_for_neither_reason"] += 1
            if own_from is None:
                not_judged.append({"ticker": ticker, "index": index, "why": "the lab has no price file for the key"})
                tally["not_judged"] += 1
                continue
            if first_stored >= own_from:
                continue
            ruling = rulings.get(ticker, {})
            if cut_before is None:
                by_ruling = bool(ruling.get("not_before")) and date.fromisoformat(ruling["not_before"]) == own_from
                kind = "another company's bars" if by_ruling else "the lab's file begins later"
                words = ruling.get("reason", "") if by_ruling else ""
            elif cut_before == "gone":
                kind = "a gap" if words.startswith("a gap") else "another company's bars"
            else:
                kind = cut_before
            lo, hi = bisect_left(market_days, first_stored), bisect_left(market_days, own_from)
            listed.append({"ticker": ticker, "index": index, "kind": kind,
                           "production_first_stored_day": first_stored.isoformat(), "production_last_stored_day": last_stored.isoformat(),
                           "production_bars": int(row["bars"]), "the_present_companys_first_own_day": own_from.isoformat(),
                           "market_days_from_the_first_stored_day_to_the_day_before": hi - lo,
                           "the_labs_words": " ".join(str(words).split())[:400]})
            tally[f"listed: {kind}"] += 1
        counts[index] = dict(sorted(tally.items()))

    by_ticker = {item["ticker"]: item for item in listed}
    as_known = (by_ticker.get("SW", {}).get("kind") == KNOWN["SW"][0]
                and by_ticker.get("SW", {}).get("the_present_companys_first_own_day") == KNOWN["SW"][1].isoformat()
                and "CR" not in by_ticker)
    result = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the read was sent",
              "the_read": {"read_at_utc": saved["read_at_utc"], "statement": saved["statement"], "file": f"raw/prod_bars/{argv[0]}/store_spans.json"},
              "tickers_production_stores_under_alpaca": len(stored), "of_them_on_todays_two_lists": len(on_a_list & set(stored)),
              "of_them_on_neither_list_counted_not_named": len(set(stored) - on_a_list),
              "ticker_and_source_pairs_under_another_source": dict(other_sources),
              "counts_by_index": counts, "span_starts": {index: day.isoformat() for index, day in SPAN_STARTS.items()},
              "listed": sorted(listed, key=lambda item: (item["kind"], item["ticker"])), "not_judged": not_judged,
              "sw_and_cr_come_out_as_known_beforehand": as_known}
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"production stores bars under alpaca for {len(stored)} tickers: {len(on_a_list & set(stored))} on today's lists, "
          f"{len(set(stored) - on_a_list)} on neither (counted, not named) | other sources: {dict(other_sources)}")
    for index in counts:
        print(f"{index}: {counts[index]}")
    for item in result["listed"]:
        print(f"   LISTED {item['kind']:28s} {item['ticker']:6s} ({item['index']}) stored {item['production_first_stored_day']} to "
              f"{item['production_last_stored_day']} ({item['production_bars']} bars) | own from {item['the_present_companys_first_own_day']} | "
              f"at most {item['market_days_from_the_first_stored_day_to_the_day_before']} bars before | {item['the_labs_words'][:110]}")
    print(f"not judged: {[item['ticker'] for item in not_judged]}")
    print(f"SW and CR come out as known beforehand: {as_known}" + ("" if as_known else "  -> SAY SO TO THE OWNER: the rule does not see the case it was written for"))
    print(f"wrote {OUT.name}")
    return 0 if as_known else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main(sys.argv[1:]))
