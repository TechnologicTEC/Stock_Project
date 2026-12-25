"""
Ten values of WS-02's entries worked out by hand from the rows of the lab's table, beside the value the workstream's
feature gives for the same name and month. NO RETURN IS COMPUTED OR READ HERE, the harness is not run, and no month from
June 2024 on is asked for.

BY HAND means: the checker read the table's rows for the name (the files, not the helper), chose each row by its item, tag
and period end, and wrote the sum from the registry's formula. This file names those rows and that sum, fetches the rows
again so that the numbers on the page are the table's own, and does the arithmetic. It uses neither the checker's own
version (own_version.py) nor the lab's helper to choose a figure.

WHAT IS HELD FOR EACH ROW NAMED: there is exactly one such row for the company the name was that month (filed_for); it
was public by the scoring day; its period ended at most 200 days before it; and for a figure of the newest period, the
same tag has no row of a later period by that day. For a line READ AS ZERO: the item has no row of any tag for a period
that ended in the 200 days before the scoring day, no row "filed, not zero" for a period that ended in the 365 days up to
the day of assets, and the operating cash flow has a figure for that day.

THE TEN, at least one for each entry, with
  a company that changed ticker     HWM, June 2020: Alcoa Inc (AA) until October 2016, Arconic (ARNC) until March 2020; its
                                    figures a year before were filed under ARNC. And EHC, June 2018, in the S&P 400: HealthSouth
                                    (HLS) until December 2017
  a year end that is not December   AAPL (September), MSFT (June), WMT and HD (the end of January)
  a blank read as zero              HD (minority_interest, short_term_investments) and ORLY (short_term_investments,
                                    debt_due_in_a_year, short_term_borrowings)
And one name that must have NO value: DOW in July 2019, when the ticker had just become another company's (Dow Inc), which
had filed no year of its own yet.

THE RULE, written before the run: a value by hand agrees with the workstream's when the two are within 1e-9 x
max(1, |value|) of each other; the name with no value agrees when the workstream gives it none in any entry.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_02.by_hand
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from research.reviews.ws_02 import compare
from research.reviews.ws_02 import own_version as own

RESULTS = Path(__file__).resolve().parent / "results"
TOLERANCE = 1e-9
MARK = "filed, not zero"
OCF = ("operating_cash_flow", "NetCashProvidedByUsedInOperatingActivities")
D = date.fromisoformat

# name: (item, tag, period end). "zero": the lines read as zero. "sum": the registry's formula on those names.
CASES = [
    {"index": "sp500", "month": "2022-04", "key": "KO", "entry": "WS02-GPA", "day": "2021-12-31",
     "rows": {"gross": ("gross_profit", "GrossProfit", "2021-12-31"), "assets": ("assets", "Assets", "2021-12-31")},
     "written": "gross / assets", "sum": lambda f: f["gross"] / f["assets"]},
    {"index": "sp500", "month": "2022-04", "key": "KO", "entry": "WS02-DGPA", "day": "2021-12-31",
     "rows": {"gross": ("gross_profit", "GrossProfit", "2021-12-31"), "assets": ("assets", "Assets", "2021-12-31"),
              "gross_before": ("gross_profit", "GrossProfit", "2020-12-31"), "assets_before": ("assets", "Assets", "2020-12-31")},
     "written": "gross / assets - gross_before / assets_before", "sum": lambda f: f["gross"] / f["assets"] - f["gross_before"] / f["assets_before"]},
    {"index": "sp500", "month": "2021-03", "key": "AAPL", "entry": "WS02-CFOA", "day": "2020-12-26",
     "rows": {"cash_flow": (*OCF, "2020-12-26"), "assets": ("assets", "Assets", "2020-12-26")},
     "written": "cash_flow / assets", "sum": lambda f: f["cash_flow"] / f["assets"]},
    {"index": "sp500", "month": "2019-09", "key": "MSFT", "entry": "WS02-PACC", "day": "2019-06-30",
     "rows": {"income": ("net_income", "NetIncomeLoss", "2019-06-30"), "cash_flow": (*OCF, "2019-06-30"), "assets": ("assets", "Assets", "2019-06-30")},
     "written": "-(income - cash_flow) / |income|", "sum": lambda f: -(f["income"] - f["cash_flow"]) / abs(f["income"])},
    {"index": "sp500", "month": "2018-05", "key": "WMT", "entry": "WS02-INVCH", "day": "2018-01-31",
     "rows": {"stock": ("inventory", "InventoryNet", "2018-01-31"), "stock_before": ("inventory", "InventoryNet", "2017-01-31"),
              "assets": ("assets", "Assets", "2018-01-31"), "assets_before": ("assets", "Assets", "2017-01-31")},
     "written": "-(stock - stock_before) / ((assets + assets_before) / 2)",
     "sum": lambda f: -(f["stock"] - f["stock_before"]) / ((f["assets"] + f["assets_before"]) / 2)},
    {"index": "sp500", "month": "2020-06", "key": "HWM", "entry": "WS02-INVCH", "day": "2020-03-31",
     "rows": {"stock": ("inventory", "InventoryNet", "2020-03-31"), "stock_before": ("inventory", "InventoryNet", "2019-03-31"),
              "assets": ("assets", "Assets", "2020-03-31"), "assets_before": ("assets", "Assets", "2019-03-31")},
     "written": "-(stock - stock_before) / ((assets + assets_before) / 2)",
     "sum": lambda f: -(f["stock"] - f["stock_before"]) / ((f["assets"] + f["assets_before"]) / 2)},
    {"index": "sp500", "month": "2020-06", "key": "HWM", "entry": "WS02-CFOA", "day": "2020-03-31",
     "rows": {"cash_flow": (*OCF, "2020-03-31"), "assets": ("assets", "Assets", "2020-03-31")},
     "written": "cash_flow / assets", "sum": lambda f: f["cash_flow"] / f["assets"]},
    {"index": "sp500", "month": "2020-06", "key": "HD", "entry": "WS02-NOA", "day": "2020-05-03",
     "rows": {"debt": ("long_term_debt", "LongTermDebtAndCapitalLeaseObligations", "2020-05-03"), "equity": ("equity", "StockholdersEquity", "2020-05-03"),
              "cash": ("cash", "CashAndCashEquivalentsAtCarryingValue", "2020-05-03"), "assets": ("assets", "Assets", "2020-05-03"),
              "assets_before": ("assets", "Assets", "2019-05-05"), "cash_flow": (*OCF, "2020-05-03")},
     "zero": ("minority_interest", "short_term_investments"),
     "written": "-(debt + 0 + equity - cash - 0) / assets_before", "sum": lambda f: -(f["debt"] + 0 + f["equity"] - f["cash"] - 0) / f["assets_before"]},
    {"index": "sp500", "month": "2020-06", "key": "ORLY", "entry": "WS02-ACCR", "day": "2020-03-31",
     "rows": {"current": ("current_assets", "AssetsCurrent", "2020-03-31"), "current_before": ("current_assets", "AssetsCurrent", "2019-03-31"),
              "cash": ("cash", "CashAndCashEquivalentsAtCarryingValue", "2020-03-31"), "cash_before": ("cash", "CashAndCashEquivalentsAtCarryingValue", "2019-03-31"),
              "owed": ("current_liabilities", "LiabilitiesCurrent", "2020-03-31"), "owed_before": ("current_liabilities", "LiabilitiesCurrent", "2019-03-31"),
              "wear": ("depreciation", "DepreciationDepletionAndAmortization", "2020-03-31"), "assets": ("assets", "Assets", "2020-03-31"),
              "assets_before": ("assets", "Assets", "2019-03-31"), "cash_flow": (*OCF, "2020-03-31")},
     "zero": ("short_term_investments", "debt_due_in_a_year", "short_term_borrowings"), "no_row_at_all": ("current_debt_all",),
     "written": "-((current - current_before) - ((cash - cash_before) + 0) - (owed - owed_before) + 0 - wear) / ((assets + assets_before) / 2)",
     "sum": lambda f: -((f["current"] - f["current_before"]) - ((f["cash"] - f["cash_before"]) + 0) - (f["owed"] - f["owed_before"]) + 0 - f["wear"])
     / ((f["assets"] + f["assets_before"]) / 2)},
    {"index": "sp400", "month": "2018-06", "key": "EHC", "entry": "WS02-NOA", "day": "2018-03-31",
     "rows": {"debt": ("long_term_debt", "LongTermDebtAndCapitalLeaseObligations", "2018-03-31"), "minority": ("minority_interest", "MinorityInterest", "2018-03-31"),
              "equity": ("equity", "StockholdersEquity", "2018-03-31"), "cash": ("cash", "CashAndCashEquivalentsAtCarryingValue", "2018-03-31"),
              "assets": ("assets", "Assets", "2018-03-31"), "assets_before": ("assets", "Assets", "2017-03-31"), "cash_flow": (*OCF, "2018-03-31")},
     "zero": ("short_term_investments",),
     "written": "-(debt + minority + equity - cash - 0) / assets_before",
     "sum": lambda f: -(f["debt"] + f["minority"] + f["equity"] - f["cash"] - 0) / f["assets_before"]},
]
COMBINATION = {"index": "sp500", "month": "2020-06", "key": "HWM"}
NO_VALUE = {"index": "sp500", "month": "2019-07", "key": "DOW"}
BEFORE = ("gross_before", "assets_before", "stock_before", "current_before", "cash_before", "owed_before")


class Table:
    """One index's files, read as they are."""

    def __init__(self, index: str):
        files = own.files_of(index)
        self.figures = pd.read_parquet(files["figures"])
        self.filed_for = pd.read_parquet(files["filed_for"])
        self.members = pd.read_parquet(files["members"], columns=["month", "as_of", "key"])

    def as_of(self, month: str, key: str) -> date:
        return self.members[(self.members["month"] == month) & (self.members["key"] == key)]["as_of"].iloc[0]

    def filings(self, month: str, key: str) -> str:
        day = self.as_of(month, key)
        return str(self.filed_for[(self.filed_for["date"] == day) & (self.filed_for["key"] == key)]["filings"].iloc[0])

    def rows(self, filings: str, item: str, as_of: date) -> pd.DataFrame:
        found = self.figures
        return found[((found["filings"] == filings) & (found["item"] == item) & (found["date"] <= as_of)).to_numpy()]


def one_row(table: Table, filings: str, as_of: date, item: str, tag: str, end: str, newest: bool) -> dict:
    """The one row named, with what is held of it."""
    rows = table.rows(filings, item, as_of)
    rows = rows[(rows["kind"] != MARK).to_numpy()]
    mine = rows[((rows["tag"] == tag) & (rows["period_end"] == D(end))).to_numpy()]
    if len(mine) != 1:
        raise RuntimeError(f"{filings} {item} {tag} {end}: {len(mine)} rows public by {as_of}, not one")
    row = mine.iloc[0]
    later = rows[((rows["tag"] == tag) & (rows["period_end"] > D(end))).to_numpy()]
    return {"item": item, "tag": tag, "period_end": end, "kind": str(row["kind"]), "public": row["date"].isoformat(), "value": float(row["value"]),
            "days_before_the_scoring_day": (as_of - D(end)).days, "no_later_period_of_the_tag": len(later) == 0 if newest else None,
            "held": bool(np.isfinite(row["value"])) and (not newest or (len(later) == 0 and (as_of - D(end)).days <= own.MAX_AGE))}


def read_as_zero(table: Table, filings: str, as_of: date, item: str, day: str) -> dict:
    rows = table.rows(filings, item, as_of)
    figures, marks = rows[(rows["kind"] != MARK).to_numpy()], rows[(rows["kind"] == MARK).to_numpy()]
    in_date = figures[(figures["period_end"] >= as_of - timedelta(days=own.MAX_AGE)).to_numpy()]
    marked = marks[((marks["period_end"] > D(day) - timedelta(days=365)) & (marks["period_end"] <= D(day))).to_numpy()]
    return {"item": item, "rows_of_a_period_in_date": len(in_date), "marks_in_the_twelve_months": len(marked),
            "newest_figure_of_any_day": max(figures["period_end"]).isoformat() if len(figures) else None,
            "held": len(in_date) == 0 and len(marked) == 0}


def by_hand(case: dict, table: Table) -> dict:
    as_of, filings = table.as_of(case["month"], case["key"]), table.filings(case["month"], case["key"])
    rows = {name: one_row(table, filings, as_of, item, tag, end, newest=name not in BEFORE) for name, (item, tag, end) in case["rows"].items()}
    zero = [read_as_zero(table, filings, as_of, item, case["day"]) for item in case.get("zero", ())]
    none = [{"item": item, "rows_public_by_the_day": len(table.rows(filings, item, as_of))} for item in case.get("no_row_at_all", ())]
    value = float(case["sum"]({name: row["value"] for name, row in rows.items()}))
    held = all(row["held"] for row in rows.values()) and all(one["held"] for one in zero) and all(one["rows_public_by_the_day"] == 0 for one in none)
    return {"index": case["index"], "month": case["month"], "key": case["key"], "entry": case["entry"], "scoring_day": as_of.isoformat(), "filings": filings,
            "rows": rows, "read_as_zero": zero, "no_row_at_all": none, "the_sum": case["written"], "by_hand": value, "every_row_is_as_held": held}


def combination_by_hand(seven: dict, key: str) -> dict:
    """WS02-ALL for one name from the workstream's own seven values of every name that month."""
    steps, total = [], 0.0
    for entry in own.IDS:
        values = seven[entry]
        if key not in values.index:
            steps.append({"entry": entry, "value": None, "rank": None, "adds": 0.0})
            continue
        mine, names = float(values[key]), len(values)
        lower, equal = int((values < mine).sum()), int((values == mine).sum())
        rank = lower + (equal + 1) / 2
        scaled = (rank - 1) / (names - 1) - 0.5
        total += scaled
        steps.append({"entry": entry, "value": mine, "names_with_a_value": names, "names_lower": lower, "names_equal": equal, "rank": rank, "adds": scaled})
    with_a_rank = sum(step["rank"] is not None for step in steps)
    return {"steps": steps, "entries_with_a_rank": with_a_rank, "the_sum": "the sum of the seven, over 7, rounded to 12 decimals",
            "by_hand": round(total / len(own.IDS), 12) if with_a_rank >= own.FEWEST_ENTRIES else None}


def measure() -> dict:
    from research.lab import run_settings

    features, table_names = compare.the_workstreams()
    wanted = {index: sorted({case["month"] for case in (*CASES, COMBINATION, NO_VALUE) if case["index"] == index}) for index in ("sp500", "sp400")}
    cases, combination, no_value = [], None, None
    for index, labels in wanted.items():
        lab, table = run_settings.for_index(index), Table(index)
        months = [month for month in lab.months_in() if month.label in labels]
        if len(months) != len(labels):
            raise RuntimeError(f"{index}: a month asked for is not in discovery or validation")
        panel = lab.panel(months, source=lab.source(), tables=lab.lab_tables(*table_names))
        for month in months:
            view = panel.at(month.as_of)
            theirs = {entry: compare.with_a_value(feature.values(view)) for entry, feature in features.items()}
            for case in CASES:
                if (case["index"], case["month"]) != (index, month.label):
                    continue
                got = by_hand(case, table)
                got["the_workstreams"] = float(theirs[case["entry"]][case["key"]]) if case["key"] in theirs[case["entry"]].index else None
                got["agrees"] = bool(got["every_row_is_as_held"] and got["the_workstreams"] is not None
                                     and abs(got["by_hand"] - got["the_workstreams"]) <= TOLERANCE * max(1.0, abs(got["by_hand"])))
                cases.append(got)
            if (COMBINATION["index"], COMBINATION["month"]) == (index, month.label):
                key = COMBINATION["key"]
                combination = {**COMBINATION, "entry": own.ALL, **combination_by_hand(theirs, key),
                               "the_workstreams": float(theirs[own.ALL][key]) if key in theirs[own.ALL].index else None}
                combination["agrees"] = bool(combination["by_hand"] is not None and combination["the_workstreams"] is not None
                                             and abs(combination["by_hand"] - combination["the_workstreams"]) <= TOLERANCE)
            if (NO_VALUE["index"], NO_VALUE["month"]) == (index, month.label):
                key, as_of = NO_VALUE["key"], table.as_of(NO_VALUE["month"], NO_VALUE["key"])
                filings = table.filings(NO_VALUE["month"], key)
                every = table.figures[((table.figures["filings"] == filings) & (table.figures["date"] <= as_of) & (table.figures["kind"] != MARK)).to_numpy()]
                flows = every[every["kind"].isin(["twelve months", "full year"]).to_numpy()]
                no_value = {**NO_VALUE, "scoring_day": as_of.isoformat(), "filings": filings, "rows_public_by_the_day": len(every),
                            "items_with_a_row": sorted(set(every["item"].astype(str))), "rows_of_twelve_months_or_a_year": len(flows),
                            "entries_with_a_value_in_the_workstreams": [entry for entry in theirs if key in theirs[entry].index]}
                no_value["agrees"] = not no_value["entries_with_a_value_in_the_workstreams"]
            panel.forget(month.as_of)
    return {"no_return_read": True, "tolerance": TOLERANCE, "cases": cases, "the_combination": combination, "the_name_with_no_value": no_value,
            "values_by_hand": len(cases) + 1, "all_agree": all(case["agrees"] for case in cases) and combination["agrees"] and no_value["agrees"]}


def main() -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    got = measure()
    written = results.write_new(RESULTS / "by_hand.json", got)
    print("values by hand:", got["values_by_hand"], "| all agree:", got["all_agree"], "| written to", written.name)
    for case in got["cases"]:
        print(f"  {case['entry']:11s} {case['key']:5s} {case['month']} ({case['index']}): by hand {case['by_hand']!r}  the workstream's {case['the_workstreams']!r}  "
              f"rows as held {case['every_row_is_as_held']}  agrees {case['agrees']}")
        for name, row in case["rows"].items():
            print(f"      {name:14s} {row['value']:>18,.0f}  {row['item']} | {row['tag']} | {row['period_end']} | {row['kind']} | public {row['public']}")
        for one in case["read_as_zero"]:
            print(f"      read as zero: {one}")
    one = got["the_combination"]
    print(f"  {one['entry']:11s} {one['key']:5s} {one['month']}: by hand {one['by_hand']!r}  the workstream's {one['the_workstreams']!r}  agrees {one['agrees']}")
    for step in one["steps"]:
        print(f"      {step}")
    print("  no value:", got["the_name_with_no_value"])


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
