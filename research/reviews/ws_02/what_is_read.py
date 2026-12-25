"""
What WS-02's features read, a name and a month at a time: the figures the lab's helper hands them, as a run would be
handed them. It looks for the faults that would hide a real signal and that two versions written from the same words would
share. NO RETURN IS COMPUTED OR READ HERE, the harness is not run, and no month from June 2024 on is asked for.

For every name with a value in an entry, in every discovery and validation month of an index:
  the_day            how old the figures are (the scoring day less the period end of assets), and whether any figure in a
                     value became public after the scoring day
  a_year_before      the days between a figure's period end and its "before"; and values in which a "before" is of
                     another day than the "before" of assets
  read_as_zero       a line at a time: values in which the line was blank and read as zero. For WS02-ACCR, where the
                     year before is then zero too: in how many the lab's table holds a figure other than zero for that
                     line on the day of assets a year before (public by the scoring day, under the tag the helper would
                     use first), and how large it is beside the average of assets
  how_noa_is_made    which line gave the debt (long_term_debt, a zero, or the total), the minority holders (a figure, a
                     zero, or not added because the equity is the whole group's), and the short-term investments
  how_accr_is_made   the debt in current liabilities as one line or as two, and each of the two as a figure or a zero;
                     values with a depreciation or a debt due in a year below zero (a known limit: a wrong sign can stay)
  pacc               values where net income is nil, and values over 100 in size
  stands_in          gross profits marked as standing in that reach a value (there should be none)
And for every name that is not a financial company, has filings and has NO value in an entry: why, by the first cause
in the entry's own order (no assets in date, a line with no figure, a line of another day, no figure a year before).

THE RULES, written before the run (research/RULES.md, "How a measurement is made"). Each is a count that should be nil,
and is brought to the review if it is not:
  1. no figure in a value is older than 200 days or newer than the scoring day, and none became public after it;
  2. no gross profit that stands in reaches a value;
  3. every "before" in a value is 355 to 373 days before its figure (the helper's own window).
Everything else here is a figure with no rule taken from it.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_02.what_is_read sp500
    and the same with sp400
"""
from __future__ import annotations

import math
from collections import Counter
from pathlib import Path

import numpy as np

from research.reviews.ws_02 import compare, differences
from research.reviews.ws_02 import own_version as own

RESULTS = Path(__file__).resolve().parent / "results"
GROUP = own.GROUP_EQUITY
ITEMS = ("assets", "gross_profit", "operating_cash_flow", "net_income", "inventory", "long_term_debt", "long_term_debt_total", "minority_interest",
         "equity", "cash", "short_term_investments", "current_assets", "current_liabilities", "depreciation", "current_debt_all",
         "debt_due_in_a_year", "short_term_borrowings")
SIZES = (0.001, 0.01, 0.05)                              # shares of average assets a figure a year before is set beside


class Month:
    """One month's figures as the helper hands them, a list a column, in the order of the month's names."""

    def __init__(self, view):
        from research.lab.features import filed

        self.keys = list(view.keys())
        self.as_of = view.as_of
        self.got = {}
        for item in ITEMS:
            handed = filed.figures(view, item)
            self.got[item] = {column: handed[column].tolist() for column in filed.COLUMNS}

    def of(self, item: str, column: str, i: int):
        return self.got[item][column][i]

    def state(self, item: str, i: int, zero: bool = False) -> str:
        """"figure", "zero" or the cause it is blank: as research/lab/features/ws_02/parts.py reads the helper."""
        day, end = self.of("assets", "period_end", i), self.of(item, "period_end", i)
        if day is not None and end is not None and end == day:
            return "figure"
        if zero and day is not None and bool(self.of(item, "may_be_zero", i)) and self.of("operating_cash_flow", "period_end", i) == day:
            return "zero"
        return "no figure" if end is None else "another day"

    def debt_is_one_line(self, i: int) -> bool:
        return self.state("current_debt_all", i) == "figure" and self.has_before("current_debt_all", i)

    def has_before(self, item: str, i: int) -> bool:
        value = self.of(item, "before", i)
        return value is not None and math.isfinite(value)


def first_cause(month: Month, i: int, entry: str) -> str:
    """Why an entry has no value for a name: the first of its lines, in order, that is blank. A line is (item, zero, needs before)."""
    if month.of("assets", "period_end", i) is None:
        return "assets: no figure in date"
    lines = list(LINES[entry])
    if entry == "WS02-NOA":
        if month.state("long_term_debt", i, True) not in ("figure", "zero") and month.state("long_term_debt_total", i) != "figure":
            return "long-term debt: no figure, no zero and no total"
        if month.of("equity", "tag", i) != GROUP:
            lines.append(("minority_interest", True, False))
    if entry == "WS02-ACCR" and not month.debt_is_one_line(i):
        lines += [("debt_due_in_a_year", True, True), ("short_term_borrowings", True, True)]
    for item, zero, before in lines:
        state = month.state(item, i, zero)
        if state not in ("figure", "zero"):
            return f"{item}: {state}"
        if before and state == "figure" and not month.has_before(item, i):
            return f"{item}: no figure a year before"
    return "what it is divided by is not above zero, or something else"


LINES = {
    "WS02-GPA": [("gross_profit", False, False)],
    "WS02-CFOA": [("operating_cash_flow", False, False)],
    "WS02-DGPA": [("assets", False, True), ("gross_profit", False, True)],
    "WS02-INVCH": [("assets", False, True), ("inventory", False, True)],
    "WS02-PACC": [("net_income", False, False), ("operating_cash_flow", False, False)],
    "WS02-NOA": [("assets", False, True), ("equity", False, False), ("cash", False, False), ("short_term_investments", True, False)],
    "WS02-ACCR": [("assets", False, True), ("current_assets", False, True), ("current_liabilities", False, True), ("cash", False, True),
                  ("depreciation", False, False), ("short_term_investments", True, True)],
}


def measure(index: str, only: tuple = ()) -> dict:
    """only: month labels for a trial on a few months; a trial's answer is printed and never written."""
    from research.lab import calendar, run_settings

    features, table_names = compare.the_workstreams()
    lab = run_settings.for_index(index)
    months = [month for month in lab.months_in() if not only or month.label in only]
    if any(calendar.split_of_month(month.label) not in ("discovery", "validation") for month in months):
        raise RuntimeError("a month outside discovery and validation was handed over: nothing is measured")
    panel = lab.panel(months, source=lab.source(), tables=lab.lab_tables(*table_names))
    tables, _ = own.read_tables(index)
    return {"index": index, **read(months, panel, tables, features)}


def read(months: list, panel, tables, features: dict) -> dict:
    """Everything this file writes down, from the lab's panel, the checker's own tables and the workstream's features."""
    causes = differences.Causes()

    ages, apart = Counter(), Counter()
    public_after = other_day_before = stands_in = 0
    zero = {entry: Counter() for entry in ("WS02-NOA", "WS02-ACCR")}
    values = Counter()
    noa, accr, pacc = Counter(), Counter(), Counter()
    before_not_zero = {item: {"read_as_zero": 0, "a_figure_other_than_zero_a_year_before": 0, **{f"over_{size}_of_average_assets": 0 for size in SIZES},
                              "sizes": [], "first": []} for item in ("short_term_investments", "debt_due_in_a_year", "short_term_borrowings")}
    why = {entry: Counter() for entry in LINES}
    could_have = Counter()

    for month in months:
        label, view = month.label, panel.at(month.as_of)
        theirs = {entry: compare.with_a_value(features[entry].values(view)) for entry in own.IDS}
        now = Month(view)
        causes.add(label, now, tables, tables.values(label), theirs, compare.TOLERANCE)
        day_number = now.as_of.toordinal()
        for i, key in enumerate(now.keys):
            filings = tables.filings_of(label, key)
            if filings is None or own.is_financial(tables.code_of(label, key)):
                continue
            could_have[label[:4]] += 1
            day, day_before = now.of("assets", "period_end", i), now.of("assets", "before_period_end", i)
            for entry, lines in LINES.items():
                if key not in theirs[entry].index:
                    why[entry][first_cause(now, i, entry)] += 1
                    continue
                values[entry] += 1
                ages[day_number - day.toordinal()] += 1
                used = [("assets", False, entry not in ("WS02-GPA", "WS02-CFOA", "WS02-PACC"))] + [line for line in lines if line[0] != "assets"]
                if entry == "WS02-NOA":
                    debt = now.state("long_term_debt", i, True)
                    debt = debt if debt in ("figure", "zero") else "the total"
                    whole = now.of("equity", "tag", i) == GROUP
                    minority = "not added: the equity is the whole group's" if whole else now.state("minority_interest", i, True)
                    invested = now.state("short_term_investments", i, True)
                    noa[f"debt: {debt}"] += 1
                    noa[f"minority: {minority}"] += 1
                    noa[f"short-term investments: {invested}"] += 1
                    noa[f"equity: {'the whole group' if whole else 'the parent'}"] += 1
                    used += [("long_term_debt" if debt != "the total" else "long_term_debt_total", debt == "zero", False)]
                    used += [] if whole else [("minority_interest", True, False)]
                    for item in ("long_term_debt", "minority_interest", "short_term_investments"):
                        read = {"long_term_debt": debt, "minority_interest": minority, "short_term_investments": invested}[item]
                        zero[entry][item] += read == "zero"
                if entry == "WS02-ACCR":
                    one_line = now.debt_is_one_line(i)
                    accr["debt: one line" if one_line else "debt: its two parts"] += 1
                    parts = () if one_line else ("debt_due_in_a_year", "short_term_borrowings")
                    used += [("current_debt_all", False, True)] if one_line else [(item, True, True) for item in parts]
                    for item in parts:
                        accr[f"{item}: {now.state(item, i, True)}"] += 1
                    accr["depreciation below zero"] += bool(now.of("depreciation", "value", i) < 0)
                    accr["debt due in a year below zero"] += bool(parts and now.state("debt_due_in_a_year", i, True) == "figure" and now.of("debt_due_in_a_year", "value", i) < 0)
                    average = (now.of("assets", "value", i) + now.of("assets", "before", i)) / 2
                    for item in ("short_term_investments", *parts):
                        if now.state(item, i, True) != "zero":
                            continue
                        zero[entry][item] += 1
                        found = before_not_zero[item]
                        found["read_as_zero"] += 1
                        was = a_year_before(tables.company(filings), item, now.as_of, day_before)
                        if was:
                            share = abs(was) / average
                            found["a_figure_other_than_zero_a_year_before"] += 1
                            found["sizes"].append(share)
                            if len(found["first"]) < 8:
                                found["first"].append({"month": label, "key": key, "a_year_before": was, "beside_average_assets": share})
                            for size in SIZES:
                                found[f"over_{size}_of_average_assets"] += share > size
                if entry == "WS02-PACC":
                    pacc["net income nil"] += now.of("net_income", "value", i) == 0
                    pacc["over 100 in size"] += abs(float(theirs[entry][key])) > 100
                if entry in ("WS02-GPA", "WS02-DGPA"):
                    stands_in += bool(now.of("gross_profit", "stands_in", i))
                for item, may_be_zero, before in used:
                    if now.state(item, i, may_be_zero) != "figure":
                        continue
                    known = now.of(item, "known_on", i)
                    public_after += known is not None and known > now.as_of
                    if before:
                        its = now.of(item, "before_period_end", i)
                        apart[(now.of(item, "period_end", i) - its).days] += 1
                        other_day_before += its != day_before
        panel.forget(month.as_of)

    for found in before_not_zero.values():
        sizes = found.pop("sizes")
        found["middle_size_beside_average_assets"] = float(np.median(sizes)) if sizes else None
        found["largest_size_beside_average_assets"] = float(max(sizes)) if sizes else None
    oldest, newest = max(ages), min(ages)
    return {"months": [months[0].label, months[-1].label, len(months)], "no_return_read": True,
            "names_that_could_have_a_value_by_year": dict(sorted(could_have.items())), "values": dict(values),
            "the_day": {"oldest_figure_in_days": oldest, "newest_figure_in_days": newest, "figures_public_after_the_scoring_day": int(public_after),
                        "values_by_age_in_days": {"0 to 60": sum(n for age, n in ages.items() if age <= 60), "61 to 120": sum(n for age, n in ages.items() if 60 < age <= 120),
                                                  "121 to 200": sum(n for age, n in ages.items() if 120 < age <= 200), "over 200": sum(n for age, n in ages.items() if age > 200)}},
            "a_year_before": {"days_apart": {str(days): n for days, n in sorted(apart.items())}, "a_before_of_another_day_than_assets_before": int(other_day_before)},
            "read_as_zero": {entry: dict(found) for entry, found in zero.items()}, "the_year_before_was_not_zero": before_not_zero,
            "how_noa_is_made": dict(sorted(noa.items())), "how_accr_is_made": dict(sorted(accr.items())), "pacc": dict(pacc),
            "gross_profits_that_stand_in_in_a_value": int(stands_in),
            "why_no_value": {entry: dict(found.most_common()) for entry, found in why.items()},
            "the_differences": causes.told(),
            "the_rules": {"1_no_figure_too_old_too_new_or_public_later": oldest <= own.MAX_AGE and newest >= 0 and public_after == 0,
                          "2_no_stand_in_in_a_value": stands_in == 0,
                          "3_every_before_355_to_373_days_earlier": all(355 <= days <= 373 for days in apart)}}


def a_year_before(company, item: str, as_of, day_before) -> float | None:
    """The table's own figure for a line on the day of assets a year before, public by the scoring day: of the item's tags in
    order, the first with a row of that day. None where there is none, or where it has no value."""
    rows = None if company is None or day_before is None else company._figures.get(item)       # the checker's own rows of the table
    if rows is None:
        return None
    here = (rows.public <= as_of.toordinal()) & (rows.end == day_before.toordinal())
    for tag in own.order_of(item):
        mine = np.flatnonzero(here & (rows.tag == tag))
        if len(mine):
            i = int(mine[0])
            return None if rows.kind[i] in own.NO_VALUE else float(rows.value[i])
    return None


def main(index: str, *only: str) -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    got = measure(index, only)
    written = "nothing: a trial on a few months" if only else results.write_new(RESULTS / f"what_is_read_{index}.json", got).name
    print(index, got["months"], "| written to", written)
    for name in ("the_rules", "values", "the_day", "read_as_zero", "the_year_before_was_not_zero", "how_noa_is_made", "how_accr_is_made", "pacc"):
        print(f"  {name}: {got[name]}")
    print("  a year before:", got["a_year_before"])
    for entry, found in got["why_no_value"].items():
        print(f"  no value, {entry}: {dict(list(found.items())[:8])}")
    for entry, found in got["the_differences"].items():
        print(f"  differences, {entry}: {found['differences']} not explained {found['not_explained']}")
        for cause, n in found["by_cause"].items():
            print(f"      {n:5d}  {cause}")


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
