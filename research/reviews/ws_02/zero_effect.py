"""
How far do the zero readings move the rankings of WS02-NOA and WS02-ACCR? zero_readings.py counts the lines read as zero
for which SEC's facts hold a figure under a tag outside the lab's list. This puts those figures into the entry's own formula
and sets the value that comes out beside the registered one, a month at a time. NO RETURN IS COMPUTED OR READ HERE, the
harness is not run, no call is made, and no month from June 2024 on is asked for.

IT IS A MEASURE OF AN ERROR'S SIZE, NOT A DEFINITION. Nothing here is registered, run or proposed as an entry, and no value
of it is kept: only how many values move, by how much, and how alike the two rankings are. The tags are those of
zero_readings.py, fixed before its run. Where several of a line's tags have a figure the LARGEST in size is taken, never
their sum, so that a figure filed under two names is not counted twice: the true figure is then that or more.
  WS02-NOA    registered + -(debt + minority - investments) / assets a year before, each the other tags' figure for a line
              that was read as zero. Debt: a tag that says long-term; with none, a total of debt that may hold a part due
              within a year (shown apart, as `with_the_totals`)
  WS02-ACCR   registered + (the year's change in investments - the year's change in debt) / the average of assets, each
              the change in one other tag, the one that changed most, for a line read as zero
WHAT IS WRITTEN DOWN for each entry: the values; how many move at all, and by over 0.01, 0.05, 0.10 and 0.25; the rank
correlation of the registered values with the moved ones, month by month (the middle month and the lowest); and the share of
the registered top fifth and bottom fifth of names that is not in the moved one's (the mean over the months).

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_02.zero_effect sp500
    and the same with sp400
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from research.reviews.ws_02 import compare, zero_readings
from research.reviews.ws_02 import own_version as own

RESULTS = Path(__file__).resolve().parent / "results"
STEPS = (0.01, 0.05, 0.10, 0.25)
GROUP_LESS_PARENT = "the whole group's equity less the parent's"


def largest(found: dict) -> float:
    return max(found.values(), key=abs) if found else 0.0


def other_amount(item: str, facts, day, as_of, cash, totals: bool = False) -> float:
    """The other tags' figure for a line read as zero: the largest in size, or nil."""
    found = zero_readings.other_figure(item, facts, day, as_of, cash)
    if item == "minority_interest" and GROUP_LESS_PARENT in found:
        return found[GROUP_LESS_PARENT]
    if item == "long_term_debt" and not found and totals:
        found = {tag: value for tag in zero_readings.ALL_DEBT if (value := facts.on(tag, day, as_of))}
    return largest(found)


def other_change(item: str, facts, day, day_before, as_of) -> float:
    """The year's change in the other tag that changed most, for a line read as zero; nil where none changed."""
    now, before = (zero_readings.other_figure(item, facts, when, as_of, None) for when in (day, day_before))
    return largest({tag: now.get(tag, 0.0) - before.get(tag, 0.0) for tag in set(now) | set(before)})


def fifth_changed(registered: pd.Series, moved: pd.Series, top: bool) -> float:
    """The share of the registered top (or bottom) fifth of names that is not in the moved one's."""
    size = len(registered) // 5
    if size == 0:
        return float("nan")
    pick = (lambda values: set(values.sort_values(kind="mergesort").index[-size:])) if top else (lambda values: set(values.sort_values(kind="mergesort").index[:size]))
    return len(pick(registered) - pick(moved)) / size


class Entry:
    def __init__(self):
        self.values = self.moved = 0
        self.over = {step: 0 for step in STEPS}
        self.alike, self.top, self.bottom = [], [], []

    def add(self, registered: pd.Series, shift: pd.Series) -> None:
        shift = shift.reindex(registered.index).fillna(0.0)
        moved = registered + shift
        size = shift.abs()
        self.values += len(registered)
        self.moved += int((size > 0).sum())
        for step in STEPS:
            self.over[step] += int((size > step).sum())
        self.alike.append(float(registered.rank().corr(moved.rank())))
        self.top.append(fifth_changed(registered, moved, True))
        self.bottom.append(fifth_changed(registered, moved, False))

    def told(self) -> dict:
        return {"values": self.values, "values_that_move": self.moved, **{f"by_over_{step}": n for step, n in self.over.items()},
                "rank_correlation_with_the_registered": {"middle_month": float(np.median(self.alike)), "lowest_month": float(np.min(self.alike)),
                                                         "mean": float(np.mean(self.alike))},
                "share_of_the_top_fifth_not_in_the_moved_ones": float(np.nanmean(self.top)),
                "share_of_the_bottom_fifth_not_in_the_moved_ones": float(np.nanmean(self.bottom))}


def read(months: list, panel, tables, features: dict, facts_of=zero_readings.read_facts) -> dict:
    from research.reviews.ws_02.what_is_read import Month

    names = ("WS02-NOA", "WS02-NOA with_the_totals", "WS02-NOA debt alone", "WS02-NOA investments alone", "WS02-NOA minority alone", "WS02-ACCR",
             "WS02-ACCR investments alone", "WS02-ACCR debt alone")
    entries = {name: Entry() for name in names}
    kept: dict = {}
    for month in months:
        label, view = month.label, panel.at(month.as_of)
        theirs = {entry: compare.with_a_value(features[entry].values(view)) for entry in ("WS02-NOA", "WS02-ACCR")}
        now = Month(view)
        shift = {name: {} for name in names}
        for i, key in enumerate(now.keys):
            if key not in theirs["WS02-NOA"].index and key not in theirs["WS02-ACCR"].index:
                continue
            filings = tables.filings_of(label, key)
            if filings not in kept:
                kept[filings] = facts_of(filings)
            facts = kept[filings]
            if facts is None:
                continue
            day, day_before = now.of("assets", "period_end", i), now.of("assets", "before_period_end", i)
            assets, assets_before = now.of("assets", "value", i), now.of("assets", "before", i)
            if key in theirs["WS02-NOA"].index:
                cash = now.of("cash", "value", i) if now.state("cash", i) == "figure" else None
                zero = {item: now.state(item, i, True) == "zero" for item in ("long_term_debt", "minority_interest", "short_term_investments")}
                zero["minority_interest"] = zero["minority_interest"] and now.of("equity", "tag", i) != own.GROUP_EQUITY
                debt = other_amount("long_term_debt", facts, day, now.as_of, None) if zero["long_term_debt"] else 0.0
                with_totals = other_amount("long_term_debt", facts, day, now.as_of, None, totals=True) if zero["long_term_debt"] else 0.0
                minority = other_amount("minority_interest", facts, day, now.as_of, None) if zero["minority_interest"] else 0.0
                invested = other_amount("short_term_investments", facts, day, now.as_of, cash) if zero["short_term_investments"] else 0.0
                shift["WS02-NOA"][key] = -(debt + minority - invested) / assets_before
                shift["WS02-NOA with_the_totals"][key] = -(with_totals + minority - invested) / assets_before
                shift["WS02-NOA debt alone"][key] = -with_totals / assets_before
                shift["WS02-NOA investments alone"][key] = invested / assets_before
                shift["WS02-NOA minority alone"][key] = -minority / assets_before
            if key in theirs["WS02-ACCR"].index:
                average = (assets + assets_before) / 2
                invested = other_change("short_term_investments", facts, day, day_before, now.as_of) if now.state("short_term_investments", i, True) == "zero" else 0.0
                lines = () if now.debt_is_one_line(i) else ("debt_due_in_a_year", "short_term_borrowings")
                debt = other_change("short_term_borrowings", facts, day, day_before, now.as_of) if any(now.state(item, i, True) == "zero" for item in lines) else 0.0
                shift["WS02-ACCR"][key] = (invested - debt) / average
                shift["WS02-ACCR investments alone"][key] = invested / average
                shift["WS02-ACCR debt alone"][key] = -debt / average
        for name in names:
            entries[name].add(theirs[name.split(" ")[0]], pd.Series(shift[name], dtype="float64"))
        panel.forget(month.as_of)
    return {"months": [months[0].label, months[-1].label, len(months)], "no_return_read": True, "what_it_is": "the size of an error, not a definition",
            "each": {name: entry.told() for name, entry in entries.items()}}


def measure(index: str, only: tuple = ()) -> dict:
    from research.lab import calendar, run_settings

    features, table_names = compare.the_workstreams()
    lab = run_settings.for_index(index)
    months = [month for month in lab.months_in() if not only or month.label in only]
    if any(calendar.split_of_month(month.label) not in ("discovery", "validation") for month in months):
        raise RuntimeError("a month outside discovery and validation was handed over: nothing is measured")
    panel = lab.panel(months, source=lab.source(), tables=lab.lab_tables(*table_names))
    tables, _ = own.read_tables(index)
    return {"index": index, **read(months, panel, tables, features)}


def main(index: str, *only: str) -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    got = measure(index, only)
    written = "nothing: a trial on a few months" if only else results.write_new(RESULTS / f"zero_effect_{index}.json", got).name
    print(index, got["months"], "| written to", written)
    for name, one in got["each"].items():
        alike = one["rank_correlation_with_the_registered"]
        print(f"  {name:28s} values {one['values']:6d} move {one['values_that_move']:5d} | over 0.01 {one['by_over_0.01']:5d}  0.05 {one['by_over_0.05']:5d}  "
              f"0.10 {one['by_over_0.1']:5d}  0.25 {one['by_over_0.25']:5d} | rank correlation: middle {alike['middle_month']:.4f} lowest {alike['lowest_month']:.4f} | "
              f"top fifth changed {one['share_of_the_top_fifth_not_in_the_moved_ones']:.3f} bottom {one['share_of_the_bottom_fifth_not_in_the_moved_ones']:.3f}")


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
