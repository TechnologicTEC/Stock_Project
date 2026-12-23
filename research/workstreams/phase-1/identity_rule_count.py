"""What would Phase 0's identity rule change in the lab's loader, across every
name? A COUNT for the owner, made before the rule is put into the loader of plan
task 2.14. NOTHING IS CUT. Written and committed before it is run.

THE RULE (registry ws-00.yaml, WS00-H2016, identity_rule; phase_1_conventions,
price_series_identity): a price series is a company's own only on days when
SEC's dated ticker lists carry that company's number
(research.lab0.identity.listed_span). The lists are copies of SEC's ticker
file saved at the time, the first dated 3 January 2021. Before that day
nothing can be said by this rule.

DATES ONLY. The days of each name's own traded bars
(research.lab.prices.own_bars: the bars left after the lab's rulings and
pieces), the dates of the dated lists, and the monthly membership tables. No
close is compared, no return, no score.

FOR EACH KEY of the two membership tables, and each of its own traded days:
  THE COMPANY NUMBER OF THE DAY: an earlier company's number where a row of
  predecessors.csv or earlier_numbers.csv covers the day (first_day to
  last_day); otherwise the number the key has today. A day two rows cover
  with different numbers is listed, not chosen between.
  A day is FLAGGED when the dated lists say the number was not listed then:
    AFTER    the day is later than the first copy that no longer carries the
             number (span "absent_after"). This is how a ticker that passed
             to another company shows up.
    BEFORE   the day is earlier than the last copy that does not yet carry
             the number (span "absent_before"). A company whose number is
             newer than its shares (a new holding company the lab's lists of
             earlier numbers do not cover) shows up here.
    NEVER    the number is in no copy at all, and the day is on or after the
             first copy.
  A key with no number, or a day before the first copy with the number in
  the first copy, is not flagged: nothing is known.

WHAT IS REPORTED, for each flagged key: how many of its own traded days are
flagged each way, the first and last of them, and how many of its MEMBER
MONTHS would be handed a flagged bar by the loader: (a) the latest own bar on
or before the scoring day is flagged (the price in the market cap), (b) any
flagged bar lies in the 400 calendar days before the scoring day (the
engine's momentum look-back). Split at 1 September 2021.

KNOWN BEFOREHAND (HANDOFF.md, 7 Dec 2026): WestRock (WRK, last own bar 5 July
2024) and Signature Bank (SBNY, after 10 March 2023). If the count flags
more than those two, the list goes to the owner before anything is cut.

NOT IN THIS COUNT: the other parts of Phase 0's rule (a known leaving day; a
series ends at its last bar with volume). The lab's own bars are traded days
only, and its rulings and pieces already end a series where the ticker
passed on.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/identity_rule_count.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

from bisect import bisect_right  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from engine import screener  # noqa: E402
from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, locks, paths, prices, results  # noqa: E402
from research.lab0 import guard, identity  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "identity_rule_count.json"
LOOK_BACK = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
KNOWN_BEFOREHAND = ("WRK", "SBNY")


def the_day(value) -> date:
    return date.fromisoformat(str(value)[:10])


def main() -> int:
    files = prices.default_files()
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))
    first_copy, last_copy = history[0][0], history[-1][0]
    spans: dict[str, dict | None] = {}

    def span_of(cik: str) -> dict | None:
        if cik not in spans:
            spans[cik] = identity.listed_span(cik, history)
        return spans[cik]

    def number_on(key: str, day: date) -> str | None:
        found = {row["cik"] for row in earlier.get(key, []) if row["first_day"] <= day.isoformat() <= row["last_day"]}
        if len(found) > 1:
            return "TWO"
        return found.pop() if found else today.get(key)

    members = pd.concat([pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
                         for index in cover.INDEXES])
    months_of: dict[str, list[tuple[date, date, str, str]]] = {}
    for row in members.itertuples():
        months_of.setdefault(row.key, []).append((the_day(row.as_of), the_day(row.entry), row.universe, row.month))

    each, load_errors, no_number, two_numbers = [], {}, [], []
    for key in sorted(months_of):
        try:
            days = [day for day, _, _ in prices.own_bars(key, files)]
        except (ValueError, FileNotFoundError) as exc:
            load_errors[key] = f"{type(exc).__name__}: {str(exc)[:160]}"
            continue
        flagged: dict[date, str] = {}
        seen_numbers = set()
        for day in days:
            cik = number_on(key, day)
            if cik is None:
                continue
            if cik == "TWO":
                two_numbers.append((key, day.isoformat()))
                continue
            seen_numbers.add(cik)
            span = span_of(cik)
            if span is None:
                if day >= first_copy:
                    flagged[day] = "never"
            elif span["absent_after"] and day > span["absent_after"]:
                flagged[day] = "after"
            elif span["absent_before"] and day < span["absent_before"]:
                flagged[day] = "before"
        if not days or key not in today and not earlier.get(key):
            if key not in today and not earlier.get(key):
                no_number.append(key)
        if not flagged:
            continue
        flagged_days = sorted(flagged)
        by_kind = Counter(flagged.values())
        months = Counter()
        for as_of, entry, universe, _ in months_of[key]:
            part = "before_1_september_2021" if entry < locks.LOCK_DATE else "from_1_september_2021"
            i = bisect_right(days, as_of)
            if i and days[i - 1] in flagged:
                months[f"latest_bar_flagged_{part}"] += 1
            lo = bisect_right(flagged_days, as_of - LOOK_BACK)
            hi = bisect_right(flagged_days, as_of)
            if hi > lo:
                months[f"a_flagged_bar_in_the_look_back_{part}"] += 1
        each.append({"key": key, "numbers": sorted(seen_numbers), "own_traded_days": len(days), "flagged_days": len(flagged),
                     "by_kind": dict(by_kind),
                     "first_flagged": {kind: min(d for d, k in flagged.items() if k == kind).isoformat() for kind in by_kind},
                     "last_flagged": {kind: max(d for d, k in flagged.items() if k == kind).isoformat() for kind in by_kind},
                     "spans": {cik: ({k: (v.isoformat() if isinstance(v, date) else v) for k, v in span_of(cik).items()}
                                     if span_of(cik) else None) for cik in sorted(seen_numbers)},
                     "member_months": len(months_of[key]), "member_months_handed_a_flagged_bar": dict(months),
                     "known_beforehand": key in KNOWN_BEFOREHAND})

    def total(field: str) -> int:
        return sum(item["member_months_handed_a_flagged_bar"].get(field, 0) for item in each)

    by_kind_keys = Counter(kind for item in each for kind in item["by_kind"])
    out = {"run": engine_pin.stamp(), "what_this_is": "a count from dates; nothing is cut, no close is compared, no return or score",
           "rule": "this script's docstring, committed before the run",
           "dated_lists": {"copies": len(history), "first": first_copy.isoformat(), "last": last_copy.isoformat()},
           "keys": len(months_of), "keys_flagged": len(each), "keys_flagged_by_kind": dict(by_kind_keys),
           "keys_flagged_not_known_beforehand": sorted(item["key"] for item in each if not item["known_beforehand"]),
           "member_months_handed_a_flagged_bar": {field: total(field) for field in (
               "latest_bar_flagged_before_1_september_2021", "latest_bar_flagged_from_1_september_2021",
               "a_flagged_bar_in_the_look_back_before_1_september_2021", "a_flagged_bar_in_the_look_back_from_1_september_2021")},
           "keys_with_no_company_number": sorted(set(no_number)), "days_two_rows_cover": two_numbers[:50],
           "load_errors": load_errors, "each": each}
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())
    print(f"dated lists: {len(history)} copies, {first_copy} to {last_copy} | keys {len(months_of)} | flagged {len(each)} "
          f"{dict(by_kind_keys)}")
    print(f"member months handed a flagged bar: {out['member_months_handed_a_flagged_bar']}")
    for item in sorted(each, key=lambda item: -item["flagged_days"]):
        print(f"   {item['key']:16s} {item['flagged_days']:5d} of {item['own_traded_days']:5d} days {item['by_kind']} "
              f"first {item['first_flagged']} last {item['last_flagged']} | months {item['member_months_handed_a_flagged_bar']}"
              + ("  (known beforehand)" if item["known_beforehand"] else ""))
    print(f"no company number: {sorted(set(no_number))} | load errors: {load_errors} | days two rows cover: {len(two_numbers)}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
