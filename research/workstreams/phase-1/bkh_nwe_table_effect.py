"""What putting BKH's company number and NWE's two into the lab's table
touches, COUNTED FROM FILINGS ONLY. (the owner, 8 Dec 2026: "put all three into
the lab's table, recorded under WS00-H2016 first with what it touches".)
Written and committed before it is run.

THE TABLE is earlier_numbers.csv, which research.lab.company_numbers
.number_for reads with predecessors.csv. This script reads both as they
stand. Run BEFORE the three rows are added it shows what they would touch
(results/bkh_nwe_table_effect_before.json); run after, what they touched
(..._after.json): it says which it found, and neither file is written over.

WHAT IS COUNTED for BKH and for NWE, in each index, over the key's member
months (the lab's membership), all of them and those entered before 1
September 2021:
  - the months in which the key means a company number, as the tables stand
    and with the key's own rows left out (how it stood before);
  - the months in which that number has a company facts file saved;
  - the months with an annual report filed on or before the day the month is
    scored on, and the months with at least four annual or quarterly reports
    filed in the 400 days up to that day (a year of quarters), from the facts
    file's own filing days.
FOR NWE's months from October 2023 the same two counts are given a second
way: as they are (only the successor's own reports), and AS THEY WOULD BE if
NorthWestern Corp's reports filed on or before 1 October 2023 were carried
into them. That second figure is NOT how the lab works today: a carried-on
row is read only for the number a key has today, and NWE has none. It is
measured so that the owner can rule on it.

FILINGS ONLY. Days on which reports were filed are counted. No price, no
return and no score is read or computed, for any date. No call of any kind:
the whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/bkh_nwe_table_effect.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database; today's company numbers)

from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import edgar_raw, guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT_BEFORE = HERE / "results" / "bkh_nwe_table_effect_before.json"
OUT_AFTER = HERE / "results" / "bkh_nwe_table_effect_after.json"
KEYS = ("BKH", "NWE")
LOCK_MONTH = "2021-09"
A_YEAR_OF_QUARTERS, WITHIN = 4, timedelta(days=400)
NWE_EARLIER, NWE_CHANGE = "0000073088", date(2023, 10, 2)


def reports_of(cik: str) -> list[tuple[date, str]] | None:
    """[(the day filed, the form)] of every annual or quarterly report in the number's saved facts file; None
    where no facts file is saved."""
    for folder in ("edgar", "edgar_phase1"):
        path = paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz"
        if path.is_file():
            facts = edgar_raw.read_json(path)
            found = {(item["accn"], item["form"], item["filed"]) for taxonomy in facts.get("facts", {}).values() for tag in taxonomy.values()
                     for unit in tag.get("units", {}).values() for item in unit
                     if item.get("form") in numbers.ANNUAL_OR_QUARTERLY and item.get("filed") and item.get("accn")}
            return sorted({(date.fromisoformat(filed), form) for _, form, filed in found})
    return None


def has_enough(filed: list[tuple[date, str]], as_of: date) -> dict:
    upto = [(day, form) for day, form in filed if day <= as_of]
    return {"an_annual_report": any(form.startswith(("10-K", "20-F", "40-F")) for _, form in upto),
            "a_year_of_quarters": sum(day >= as_of - WITHIN for day, _ in upto) >= A_YEAR_OF_QUARTERS}


def main() -> int:
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    without = {key: rows for key, rows in earlier.items() if key not in KEYS}
    rows_in_the_table = {key: [(row["cik"], row["first_day"], row["last_day"]) for row in earlier.get(key, [])] for key in KEYS}
    print(f"the key's rows in the lab's lists of earlier companies: {rows_in_the_table} | the number each has today: "
          f"{ {key: today.get(key) for key in KEYS} }")
    reports: dict[str, list | None] = {}
    out = {}
    for key in KEYS:
        out[key] = {}
        for index in cover.INDEXES:
            table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
            mine = table[table["key"] == key]
            if not len(mine):
                continue
            tally = {name: {"member_months": 0, "meant_a_number_with_the_keys_rows_left_out": 0, "means_a_number": 0, "the_number_has_a_facts_file": 0,
                            "an_annual_report_filed_by_the_as_of_day": 0, "a_year_of_quarters_filed_by_the_as_of_day": 0}
                     for name in ("all", "entered_before_2021_09", "entered_from_2021_09")}
            later = {"months": 0, "as_they_are": {"an_annual_report": 0, "a_year_of_quarters": 0},
                     "if_the_earlier_companys_reports_were_carried_on": {"an_annual_report": 0, "a_year_of_quarters": 0}}
            by_number: dict[str, int] = {}
            for item in mine.itertuples():
                as_of, entry = date.fromisoformat(str(item.as_of)[:10]), date.fromisoformat(str(item.entry)[:10])
                before = numbers.number_for(key, as_of, entry, today, without)
                now = numbers.number_for(key, as_of, entry, today, earlier)
                groups = ["all", "entered_before_2021_09" if item.month < LOCK_MONTH else "entered_from_2021_09"]
                filed = None
                if now:
                    by_number[now] = by_number.get(now, 0) + 1
                    if now not in reports:
                        reports[now] = reports_of(now)
                    filed = reports[now]
                enough = has_enough(filed, as_of) if filed else {"an_annual_report": False, "a_year_of_quarters": False}
                for name in groups:
                    tally[name]["member_months"] += 1
                    tally[name]["meant_a_number_with_the_keys_rows_left_out"] += before is not None
                    tally[name]["means_a_number"] += now is not None
                    tally[name]["the_number_has_a_facts_file"] += filed is not None
                    tally[name]["an_annual_report_filed_by_the_as_of_day"] += enough["an_annual_report"]
                    tally[name]["a_year_of_quarters_filed_by_the_as_of_day"] += enough["a_year_of_quarters"]
                if key == "NWE" and entry >= NWE_CHANGE and now and now != NWE_EARLIER:
                    if NWE_EARLIER not in reports:
                        reports[NWE_EARLIER] = reports_of(NWE_EARLIER)
                    carried = sorted((filed or []) + [(day, form) for day, form in (reports[NWE_EARLIER] or []) if day < NWE_CHANGE])
                    with_them = has_enough(carried, as_of)
                    later["months"] += 1
                    for part in ("an_annual_report", "a_year_of_quarters"):
                        later["as_they_are"][part] += enough[part]
                        later["if_the_earlier_companys_reports_were_carried_on"][part] += with_them[part]
            out[key][index] = {"by_group": tally, "member_months_by_number": by_number}
            if key == "NWE":
                out[key][index]["months_entered_from_the_change_of_2_october_2023"] = later
            print(f"{key} {index}: {tally['all']} | before September 2021: {tally['entered_before_2021_09']} | by number {by_number}")
            if key == "NWE":
                print(f"   NWE's months entered from 2 October 2023: {later}")
    if all(rows_in_the_table[key] for key in KEYS):
        state, out_path = "the three rows are in the table", OUT_AFTER
    elif not any(rows_in_the_table.values()):
        state, out_path = "the rows are NOT in the table yet: the counts show how it stands before", OUT_BEFORE
    else:
        print(f"STOP: some of the rows are in the table and some are not: {rows_in_the_table}. Nothing is written.")
        return 2
    results.write_new(out_path, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "counts of filing days only; no price, return or score is read or computed",
                            "the_table_as_found": state, "rows_in_the_table": rows_in_the_table, "the_number_each_has_today": {key: today.get(key) for key in KEYS},
                            "reports_in_each_facts_file": {cik: (None if filed is None else {"reports": len(filed), "first": str(filed[0][0]) if filed else None,
                                                                                               "last": str(filed[-1][0]) if filed else None})
                                                           for cik, filed in reports.items()},
                            "each": out}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"{state} | wrote {out_path.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
