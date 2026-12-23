"""How many member months does each item still open since 5 Dec touch? A list
for the owner to rule by size. NOTHING IS CLOSED OR CHANGED HERE. (the owner, 7 Dec
2026: "The items open since 5 Dec: list each with the number of member months
it touches in 2016 to August 2021 (no returns), so I can rule by size. Each is
closed or recorded as a known limit before WS00-H2016 runs.")

LISTS AND DATES ONLY: the monthly membership tables, the lists of company
numbers, the day a filing was filed, the days of a key's bars. No close, no
return, no score. Written and committed before it is run.

"2016 to August 2021" is every member month entered before 1 September 2021
(68 months). The months from then on are counted beside it, because the same
items sit under the 2021-26 baseline.

THE ITEMS (research/HANDOFF.md of 7 Dec 2026, "For the owner, open", point 8), and
WHAT "TOUCHES" MEANS FOR EACH, fixed here:

  1. SIX SUCCESSION CASES NOT CARRIED ON (BlackRock, Disney, Cigna, HF
     Sinclair, Viper, R1 RCM) and 2. BROADCOM. After the change of company
     number the lab reads today's number alone, whose first reports hold only
     part of the earlier history, so a twelve-month figure can be missing for
     up to a year (registry WS00-H2016, company_numbers_corrected, point 2).
     TOUCHED: the key's member months scored after the earlier company's last
     day and no more than 365 days after it. That is an UPPER BOUND from
     dates: how many of them really lack a figure needs the score, which is
     locked. Shown beside it: the months no more than 730 days after (a
     year-on-year growth figure needs two years).
  3. THE 35 NAMES NOT SEARCHED FOR AN EARLIER NUMBER. TOUCHED: their member
     months with no annual or quarterly report filed under the number the lab
     holds (results/earlier_numbers.json, listed_and_not_searched). No
     fundamental factor on those. And, in the same open item: BKH and NWE (no
     SEC company number in the lab's lists) and OZK, CADE, SBNY, FRC (no
     facts file): every member month of each.
  4. A KEY THAT WAS TWO COMPANIES (Q, SKYD). TOUCHED, on true members: the
     member months on which the key's company is not the one whose bars the
     key gives. That is counted from the key's pieces and the company number
     of each month. And on "today's list on every date" (the platform version,
     WS00-H2016 secondary test (d), and gate P1-G1): every month before the
     key's present company began, because there the key gives an EARLIER
     company's bars.
  5. SAME-BARS PAIRS WITH NO RULING (EHC and HLS, FBHS and FBIN, SW and WRK,
     TNL and WYN, CHK and EXE, CHRD and OAS: two keys whose price files hold
     the same bars). TOUCHED: nothing can be said to be wrong from lists
     alone, so what is counted is what a ruling would have to cover: the
     member months of each key, and whether the two keys are one SEC company
     number in the lab's tables (a rename) or two.
  6. THE DIVIDEND CHECK'S FLAG SORTING (looks_like in
     dividend_check_extension.py). It sorts the check's flags into kinds for
     reading. It is an input of nothing: no price, count, score or return
     reads it. TOUCHED: none.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/open_items_size.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

import json  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, locks, paths, prices, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "open_items_size.json"
SUCCESSION = ("BLK", "DIS", "CI", "DINO", "VNOM", "RCM")
BROADCOM = ("AVGO",)
NO_NUMBER = ("BKH", "NWE")
NO_FACTS = ("OZK", "CADE", "SBNY", "FRC")
TWO_COMPANIES = ("Q", "SKYD")
PAIRS = (("EHC", "HLS"), ("FBHS", "FBIN"), ("SW", "WRK"), ("TNL", "WYN"), ("CHK", "EXE"), ("CHRD", "OAS"))


def the_day(value) -> date:
    return date.fromisoformat(str(value)[:10])


def split(months: list[tuple[str, date]]) -> dict:
    before = sorted(m for m, entry in months if entry < locks.LOCK_DATE)
    later = sorted(m for m, entry in months if entry >= locks.LOCK_DATE)
    return {"2016_to_august_2021": len(before), "from_september_2021": len(later),
            "first_and_last": [before[0], before[-1]] if before else ([later[0], later[-1]] if later else [])}


def main() -> int:
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    files = prices.default_files()
    members = pd.concat([pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
                         for index in cover.INDEXES])
    members["as_of_day"], members["entry_day"] = members["as_of"].map(the_day), members["entry"].map(the_day)

    def months_of(key: str, keep=lambda row: True) -> list[tuple[str, date]]:
        return [(f"{row.month} {row.universe}", row.entry_day) for row in members[members["key"] == key].itertuples() if keep(row)]

    out = {"run": engine_pin.stamp(), "what_this_is": "a list for the owner to rule by size; lists and dates only; nothing is closed or changed",
           "rule": "this script's docstring, committed before the run", "items": {}}

    # 1 and 2: changes of company number that are not carried on
    for name, keys in (("1_six_succession_cases_not_carried_on", SUCCESSION), ("2_broadcom", BROADCOM)):
        each = {}
        for key in keys:
            rows = earlier.get(key, [])
            if len(rows) != 1:
                raise SystemExit(f"{key}: expected one earlier company in the lists, found {len(rows)}")
            last = date.fromisoformat(rows[0]["last_day"])
            each[key] = {"the_earlier_company": rows[0]["cik"], "its_last_day": last.isoformat(),
                         "member_months_scored_within_365_days_after": split(months_of(key, lambda r: last < r.as_of_day <= last + timedelta(days=365))),
                         "member_months_scored_within_730_days_after": split(months_of(key, lambda r: last < r.as_of_day <= last + timedelta(days=730)))}
        out["items"][name] = {"each": each,
                              "total_within_365_days": {part: sum(v["member_months_scored_within_365_days_after"][part] for v in each.values())
                                                        for part in ("2016_to_august_2021", "from_september_2021")},
                              "total_within_730_days": {part: sum(v["member_months_scored_within_730_days_after"][part] for v in each.values())
                                                        for part in ("2016_to_august_2021", "from_september_2021")}}

    # 3: the names not searched, and the six with no number or no facts file
    listed = json.loads((HERE / "results" / "earlier_numbers.json").read_text(encoding="utf-8"))["listed_and_not_searched"]
    entry_of = {(row.key, row.month): row.entry_day for row in members.itertuples()}
    not_searched = {}
    for item in listed:
        found = [(month, entry_of[(item["key"], month)]) for month in item["months"] if (item["key"], month) in entry_of]
        not_searched[item["key"]] = {"name_dates_listed": item["name_dates_without_a_report"], "found_in_the_membership_tables": len(found),
                                     **split(found)}
    out["items"]["3_names_not_searched_for_an_earlier_number"] = {
        "names": len(listed),
        "member_months_with_no_report_under_the_held_number": {
            part: sum(v[part] for v in not_searched.values()) for part in ("2016_to_august_2021", "from_september_2021")},
        "names_with_such_a_month_in_2016_to_august_2021": sorted(k for k, v in not_searched.items() if v["2016_to_august_2021"]),
        "each": not_searched,
        "no_sec_company_number": {key: split(months_of(key)) for key in NO_NUMBER},
        "no_facts_file": {key: split(months_of(key)) for key in NO_FACTS}}

    # 4: a key that was two companies
    two = {}
    for key in TWO_COMPANIES:
        pieces = [row for row in prices._rows(files.pieces) if row["key"] == key]
        present_from = next(date.fromisoformat(row["not_before"]) for row in pieces if row["piece"] == "first")
        by_company: dict[str, list] = {}
        for row in members[members["key"] == key].itertuples():
            cik = numbers.number_for(key, row.as_of_day, row.entry_day, today, earlier)
            by_company.setdefault(str(cik), []).append((f"{row.month} {row.universe}", row.entry_day))
        own = sorted(day for _, _, days in prices._own_pieces(key, files) for day in days)
        grid = sorted({(row.month, row.entry_day) for row in members.itertuples()})
        two[key] = {"todays_company_number": today.get(key), "its_bars_begin": present_from.isoformat(),
                    "the_keys_own_bars_run": [own[0].isoformat(), own[-1].isoformat()],
                    "member_months_by_company_number": {cik: split(found) for cik, found in by_company.items()},
                    "member_months_scored_before_the_present_company_began_under_another_number": split(
                        [(m, e) for cik, found in by_company.items() if cik != str(today.get(key)) for m, e in found]),
                    "months_of_the_calendar_before_the_present_company_began": split([(m, e) for m, e in grid if e < present_from])}
    out["items"]["4_a_key_that_was_two_companies"] = two

    # 5: same-bars pairs with no ruling
    pairs = {}
    for one, other in PAIRS:
        ciks = {key: sorted({str(numbers.number_for(key, r.as_of_day, r.entry_day, today, earlier)) for r in members[members["key"] == key].itertuples()})
                for key in (one, other)}
        pairs[f"{one} and {other}"] = {"member_months": {key: split(months_of(key)) for key in (one, other)},
                                      "company_numbers": ciks,
                                      "one_company_number": len({c for found in ciks.values() for c in found}) == 1,
                                      "ruled_in_series_rulings_or_price_pieces": sorted(
                                          key for key in (one, other)
                                          if any(row["key"] == key for row in prices._rows(files.rulings) + prices._rows(files.pieces)))}
    out["items"]["5_same_bars_pairs_with_no_ruling"] = pairs
    out["items"]["6_the_dividend_checks_flag_sorting"] = {"member_months_touched": 0,
                                                          "why": "it labels the check's flags for reading; no price, count, score or return reads it"}
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    items = out["items"]
    for name in ("1_six_succession_cases_not_carried_on", "2_broadcom"):
        print(f"\n{name}: within 365 days {items[name]['total_within_365_days']} | within 730 days {items[name]['total_within_730_days']}")
        for key, got in items[name]["each"].items():
            print(f"   {key:5s} earlier company's last day {got['its_last_day']} | 365: {got['member_months_scored_within_365_days_after']} | 730: {got['member_months_scored_within_730_days_after']}")
    third = items["3_names_not_searched_for_an_earlier_number"]
    print(f"\n3: {third['names']} names | member months with no report under the held number: {third['member_months_with_no_report_under_the_held_number']}")
    print(f"   names with such a month in 2016 to August 2021: {third['names_with_such_a_month_in_2016_to_august_2021']}")
    print(f"   no SEC company number: {third['no_sec_company_number']}")
    print(f"   no facts file: {third['no_facts_file']}")
    print("\n4:")
    for key, got in two.items():
        print(f"   {key}: {json.dumps(got)}")
    print("\n5:")
    for pair, got in pairs.items():
        print(f"   {pair}: one company number {got['one_company_number']} {got['company_numbers']} | {got['member_months']} | ruled: {got['ruled_in_series_rulings_or_price_pieces']}")
    print(f"\n6: {items['6_the_dividend_checks_flag_sorting']}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
