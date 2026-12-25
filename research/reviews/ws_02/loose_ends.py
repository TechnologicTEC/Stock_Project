"""
Four counts the review of WS-02 cites, written down so that each has a result file. Counts only: no rule is taken from
any of them. NO RETURN IS COMPUTED OR READ HERE, the harness is not run, and no month from June 2024 on is asked for.

  names_with_no_code     the names of the window with no SIC code (the registry keeps them): their member months, how many
                         rows of figures the lab's table holds for them, and their name-months with a value in any entry
  very_large_values      name-months whose value is over 5 in size in WS02-NOA, over 3 in WS02-GPA, or over 2 in WS02-CFOA
                         or WS02-DGPA, a name at a time, with the assets figure the value was divided by
  two_balance_sheets     name-months where the same tag of `assets` has two rows 355 to 373 days before the newest one,
                         public by the scoring day, with different values: which the lab's "nearest to 365 days" takes,
                         and how far apart the two are
  exactly_nil            values that are exactly nil, an entry at a time; and the names whose net income is nil

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_02.loose_ends sp500
    and the same with sp400
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path

import numpy as np

from research.reviews.ws_02 import compare
from research.reviews.ws_02 import own_version as own

RESULTS = Path(__file__).resolve().parent / "results"
LARGE = {"WS02-NOA": 5.0, "WS02-GPA": 3.0, "WS02-CFOA": 2.0, "WS02-DGPA": 2.0}
DIVIDED_BY = {"WS02-NOA": "before", "WS02-GPA": "value", "WS02-CFOA": "value", "WS02-DGPA": "value"}


def read(months: list, panel, tables, features: dict) -> dict:
    from research.reviews.ws_02.what_is_read import Month

    no_code: dict = {}
    large: dict = {entry: {} for entry in LARGE}
    two, apart = Counter(), []
    nil, nil_income = Counter(), Counter()
    for month in months:
        label, view = month.label, panel.at(month.as_of)
        theirs = {entry: compare.with_a_value(features[entry].values(view)) for entry in own.IDS}
        now = Month(view)
        day_number = now.as_of.toordinal()
        for i, key in enumerate(now.keys):
            filings = tables.filings_of(label, key)
            company = None if filings is None else tables.company(filings)
            with_a_value = [entry for entry in own.IDS if key in theirs[entry].index]
            if tables.code_of(label, key) is None:
                found = no_code.setdefault(key, {"member_months": 0, "months_with_filings_named": 0, "rows_of_figures_in_the_table": 0, "name_months_with_a_value": 0})
                found["member_months"] += 1
                found["months_with_filings_named"] += filings is not None
                found["rows_of_figures_in_the_table"] = max(found["rows_of_figures_in_the_table"],
                                                            0 if company is None else sum(len(rows.end) for rows in company._figures.values()))
                found["name_months_with_a_value"] += bool(with_a_value)
            for entry in with_a_value:
                value = float(theirs[entry][key])
                nil[entry] += value == 0
                if entry in LARGE and abs(value) > LARGE[entry]:
                    one = large[entry].setdefault(key, {"months": [], "lowest": value, "highest": value, "assets_it_was_divided_by": []})
                    one["months"].append(label)
                    one["lowest"], one["highest"] = min(one["lowest"], value), max(one["highest"], value)
                    one["assets_it_was_divided_by"].append(now.of("assets", DIVIDED_BY[entry], i))
            if "WS02-PACC" in with_a_value and now.of("net_income", "value", i) == 0:
                nil_income[key] += 1
            if company is None or own.is_financial(tables.code_of(label, key)):
                continue
            assets = company.figure("assets", now.as_of)
            if assets is None or assets.before_end is None:
                continue
            two["name_months_with_assets_a_year_before"] += 1
            rows, end = company._figures["assets"], assets.end.toordinal()      # the checker's own rows of the table
            near = (rows.public <= day_number) & (rows.tag == assets.tag) & (end - rows.end >= 355) & (end - rows.end <= 373)
            values = sorted({float(value) for value, kind in zip(rows.value[near], rows.kind[near]) if kind not in own.NO_VALUE})
            if len(values) > 1:
                two["with_two_balance_sheets_of_different_values"] += 1
                apart.append((max(values) - min(values)) / max(abs(max(values)), 1.0))
        panel.forget(month.as_of)
    apart = np.array(apart, dtype="float64")
    for found in large.values():
        for one in found.values():
            one["months"] = [one["months"][0], one["months"][-1], len(one["months"])]
            one["assets_it_was_divided_by"] = sorted(set(one["assets_it_was_divided_by"]))[:3]
    return {"months": [months[0].label, months[-1].label, len(months)], "no_return_read": True,
            "names_with_no_code": dict(sorted(no_code.items())),
            "very_large_values": {entry: {"over": LARGE[entry], "name_months": sum(one["months"][2] for one in found.values()), "names": dict(sorted(found.items()))}
                                  for entry, found in large.items()},
            "two_balance_sheets": {**dict(two), "apart_by_over_1_percent": int((apart > 0.01).sum()), "apart_by_over_5_percent": int((apart > 0.05).sum()),
                                   "the_middle_one_apart_by": float(np.median(apart)) if len(apart) else None},
            "exactly_nil": {"values": dict(nil), "name_months_with_a_net_income_of_nil": dict(nil_income)}}


def measure(index: str) -> dict:
    from research.lab import calendar, run_settings

    features, table_names = compare.the_workstreams()
    lab = run_settings.for_index(index)
    months = lab.months_in()
    if any(calendar.split_of_month(month.label) not in ("discovery", "validation") for month in months):
        raise RuntimeError("a month outside discovery and validation was handed over: nothing is measured")
    panel = lab.panel(months, source=lab.source(), tables=lab.lab_tables(*table_names))
    tables, _ = own.read_tables(index)
    return {"index": index, **read(months, panel, tables, features)}


def main(index: str) -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    got = measure(index)
    written = results.write_new(RESULTS / f"loose_ends_{index}.json", got)
    print(index, got["months"], "| written to", written.name)
    print("  no code:", got["names_with_no_code"])
    for entry, found in got["very_large_values"].items():
        print(f"  very large, {entry} (over {found['over']}): {found['name_months']} name-months", {key: (one["months"], one["lowest"], one["highest"], one["assets_it_was_divided_by"])
                                                                                                 for key, one in found["names"].items()})
    print("  two balance sheets:", got["two_balance_sheets"])
    print("  exactly nil:", got["exactly_nil"])


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
