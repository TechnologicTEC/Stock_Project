"""
The checker's own values (own_version.py, committed with the rule of the comparison before the workstream's features were
opened) beside the workstream's (research/lab/features/ws_02/), for every member of an index in every discovery and
validation month. NO RETURN IS COMPUTED OR READ HERE, the harness is not run, and no month from June 2024 on is asked for.

The workstream's values are made as a run makes them: by the features' own functions on the lab's own panel, with the lab's
tables handed over by research.lab.run_settings.for_index. The checker's are made from the tables' files (own_version.py).

THE RULE is in own_version.py: for an entry, an index and a month the two agree when (a) the same names have a value, (b)
every value is within 1e-9 x max(1, |value|) of the other, and (c) every name has the same rank in both among the names
with a value in both. Everything else is counted and shown.

WHAT IS WRITTEN DOWN
  the_same_inputs          the checker's values are those of its committed hash; its files are the ones the lab's tables were
                           read from; each month's scoring day and names are the same in both
  each                     an entry at a time: months, months that agree, name-months with a value in mine, theirs, both, one
                           only (the first five of each), values apart, ranks apart, the largest difference, the lowest month's
                           rank correlation
  the_combination_alone    this file's combination of the WORKSTREAM'S seven beside the workstream's combination
  financial_companies      name-months of a SIC code from 6000 to 6999 with a value in the workstream's, an entry at a time
  equal_values             in the workstream's values: two names of one set of filings (two share classes) whose values are not
                           equal; and pairs of names whose values are closer than 1e-12 x max(1, |value|) and not equal

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_02.compare sp500
    and the same with sp400. A folder as a second word: both versions' values are also left there as one table, for reading
    each difference; that table is not a result and is not committed.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.reviews.ws_02 import own_version as own

TOLERANCE = 1e-9
NEAR = 1e-12
ENTRIES = own.IDS + (own.ALL,)
RESULTS = Path(__file__).resolve().parent / "results"


def the_workstreams() -> dict:
    from research.lab.features.ws_02 import accr, cfoa, combined, dgpa, gpa, invch, noa, pacc

    modules = {"WS02-GPA": gpa, "WS02-NOA": noa, "WS02-INVCH": invch, "WS02-PACC": pacc, "WS02-ACCR": accr, "WS02-CFOA": cfoa, "WS02-DGPA": dgpa,
               "WS02-ALL": combined}
    return {entry: module.FEATURE for entry, module in modules.items()}, tuple(combined.TABLES)


def with_a_value(series: pd.Series) -> pd.Series:
    series = pd.to_numeric(series, errors="coerce").astype("float64")
    return series[np.isfinite(series.to_numpy())]


def rank_correlation(one: np.ndarray, other: np.ndarray) -> float | None:
    if len(one) < 3 or len(set(one.tolist())) < 2 or len(set(other.tolist())) < 2:
        return None
    return float(pd.Series(one).rank().corr(pd.Series(other).rank()))


def beside(mine: pd.Series, theirs: pd.Series) -> dict:
    """One month of one entry: what differs between two {name: value}, each holding only names with a value."""
    only_mine, only_theirs = sorted(set(mine.index) - set(theirs.index)), sorted(set(theirs.index) - set(mine.index))
    both = sorted(set(mine.index) & set(theirs.index))
    a, b = mine.reindex(both).to_numpy(dtype="float64"), theirs.reindex(both).to_numpy(dtype="float64")
    gap = np.abs(a - b)
    apart = gap > TOLERANCE * np.maximum(1.0, np.abs(a))
    ranked = pd.Series(a).rank().to_numpy() != pd.Series(b).rank().to_numpy()
    return {"mine": len(mine), "theirs": len(theirs), "both": len(both), "only_mine": only_mine, "only_theirs": only_theirs,
            "apart": [(both[i], float(a[i]), float(b[i])) for i in np.flatnonzero(apart)],
            "ranks_apart": [both[i] for i in np.flatnonzero(ranked)],
            "largest": float(gap.max()) if len(gap) else None, "equal_to_the_last_digit": int((gap == 0).sum()),
            "rank_correlation": rank_correlation(a, b),
            "agrees": not only_mine and not only_theirs and not apart.any() and not ranked.any()}


class Tally:
    """One entry over all the months."""

    def __init__(self):
        self.months = self.agree = self.mine = self.theirs = self.both = self.last_digit = 0
        self.only_mine, self.only_theirs, self.apart, self.largest, self.lowest = [], [], [], None, None
        self.n_only_mine = self.n_only_theirs = self.n_apart = self.n_ranks = 0

    def add(self, label: str, got: dict) -> None:
        if not got["mine"] and not got["theirs"]:
            return
        self.months += 1
        self.agree += bool(got["agrees"])
        self.mine, self.theirs, self.both = self.mine + got["mine"], self.theirs + got["theirs"], self.both + got["both"]
        self.last_digit += got["equal_to_the_last_digit"]
        self.n_only_mine, self.n_only_theirs = self.n_only_mine + len(got["only_mine"]), self.n_only_theirs + len(got["only_theirs"])
        self.n_apart, self.n_ranks = self.n_apart + len(got["apart"]), self.n_ranks + len(got["ranks_apart"])
        self.only_mine += [f"{label} {key}" for key in got["only_mine"]][:max(0, 5 - len(self.only_mine))]
        self.only_theirs += [f"{label} {key}" for key in got["only_theirs"]][:max(0, 5 - len(self.only_theirs))]
        self.apart += [{"month": label, "key": key, "mine": a, "theirs": b} for key, a, b in got["apart"]][:max(0, 5 - len(self.apart))]
        if got["largest"] is not None:
            self.largest = got["largest"] if self.largest is None else max(self.largest, got["largest"])
        if got["rank_correlation"] is not None:
            self.lowest = got["rank_correlation"] if self.lowest is None else min(self.lowest, got["rank_correlation"])

    def told(self) -> dict:
        return {"months": self.months, "months_that_agree": self.agree,
                "name_months": {"mine": self.mine, "theirs": self.theirs, "both": self.both, "only_mine": self.n_only_mine,
                                "only_theirs": self.n_only_theirs, "first_only_mine": self.only_mine, "first_only_theirs": self.only_theirs},
                "values_apart": self.n_apart, "first_values_apart": self.apart, "ranks_apart": self.n_ranks,
                "equal_to_the_last_digit": self.last_digit, "largest_difference": self.largest, "lowest_rank_correlation": self.lowest,
                "agrees": bool(self.months and self.agree == self.months)}


def equal_values(theirs: pd.Series, filings: dict) -> dict:
    """In one month of one entry of the workstream's: share classes of one company apart, and near values that are not equal."""
    by_company: dict[str, list] = {}
    for key in theirs.index:
        if filings.get(key) is not None:
            by_company.setdefault(filings[key], []).append(key)
    classes_apart = [keys for keys in by_company.values() if len(keys) > 1 and len({float(theirs[key]) for key in keys}) > 1]
    ordered = np.sort(theirs.to_numpy(dtype="float64"))
    step = np.diff(ordered)
    near = int(((step > 0) & (step < NEAR * np.maximum(1.0, np.abs(ordered[1:])))).sum())
    return {"companies_with_two_names": sum(len(keys) > 1 for keys in by_company.values()), "classes_apart": classes_apart, "near_and_not_equal": near}


def measure(index: str, leave_in: str | None = None) -> dict:
    from research.lab import calendar, run_settings

    features, table_names = the_workstreams()
    lab = run_settings.for_index(index)
    months = lab.months_in()
    if any(calendar.split_of_month(month.label) not in ("discovery", "validation") for month in months):
        raise RuntimeError("a month outside discovery and validation was handed over: nothing is measured")
    panel = lab.panel(months, source=lab.source(), tables=lab.lab_tables(*table_names))
    tables, hashes = own.read_tables(index)
    labs_hashes = {lab.lab_table(name).about["file"]: lab.lab_table(name).about["sha256"] for name in table_names}
    tallies = {entry: Tally() for entry in ENTRIES}
    alone, kept, mine_all = Tally(), [], {}
    days, financial = [], {entry: 0 for entry in ENTRIES}
    equal = {entry: {"companies_with_two_names": 0, "classes_apart": 0, "first_classes_apart": [], "near_and_not_equal": 0} for entry in ENTRIES}
    for month in months:
        label, view = month.label, panel.at(month.as_of)
        keys = list(view.keys())
        days.append({"month": label, "same_scoring_day": tables.as_of(label) == month.as_of, "same_names": sorted(keys) == tables.names(label),
                     "names": len(keys)})
        mine = tables.values(label)
        mine_all[label] = mine
        theirs = {entry: with_a_value(feature.values(view)) for entry, feature in features.items()}
        filings = {key: tables.filings_of(label, key) for key in keys}
        banks = {key for key in keys if own.is_financial(tables.code_of(label, key))}
        for entry in ENTRIES:
            tallies[entry].add(label, beside(with_a_value(mine[entry]), theirs[entry]))
            financial[entry] += len(banks & set(theirs[entry].index))
            got = equal_values(theirs[entry], filings)
            equal[entry]["companies_with_two_names"] += got["companies_with_two_names"]
            equal[entry]["classes_apart"] += len(got["classes_apart"])
            equal[entry]["first_classes_apart"] += [f"{label} {' '.join(keys_)}" for keys_ in got["classes_apart"]][:max(0, 5 - len(equal[entry]["first_classes_apart"]))]
            equal[entry]["near_and_not_equal"] += got["near_and_not_equal"]
            if leave_in:
                both = pd.DataFrame({"mine": with_a_value(mine[entry]), "theirs": theirs[entry]})
                kept.append(both.assign(month=label, entry=entry).rename_axis("key").reset_index())
        their_seven = pd.DataFrame({entry: theirs[entry].reindex(sorted(keys)) for entry in own.IDS}, columns=list(own.IDS), dtype="float64")
        alone.add(label, beside(own.combination(their_seven), theirs[own.ALL]))
        panel.forget(month.as_of)
    if leave_in:
        Path(leave_in).mkdir(parents=True, exist_ok=True)
        pd.concat(kept, ignore_index=True).to_parquet(Path(leave_in) / f"both_versions_{index}.parquet", index=False)
    committed = json.loads((RESULTS / f"own_version_{index}.json").read_text(encoding="utf-8"))
    each = {entry: tally.told() for entry, tally in tallies.items()}
    return {"index": index, "months": [months[0].label, months[-1].label, len(months)], "tolerance": TOLERANCE, "no_return_read": True,
            "the_same_inputs": {
                "the_checkers_values_are_those_of_its_committed_hash": own.hash_of(mine_all) == committed["sha256_of_every_value"],
                "the_checkers_files": hashes, "the_labs_tables": labs_hashes,
                "every_file_of_the_labs_is_the_checkers": all(hashes.get(name) == value for name, value in labs_hashes.items()),
                "months_with_another_scoring_day": sum(not one["same_scoring_day"] for one in days),
                "months_with_other_names": sum(not one["same_names"] for one in days), "member_months": sum(one["names"] for one in days)},
            "every_entry_agrees": all(one["agrees"] for one in each.values()), "each": each,
            "the_combination_alone": alone.told(), "financial_companies": {"name_months_with_a_value_in_the_workstreams": financial},
            "equal_values": equal}


def main(index: str, leave_in: str | None = None) -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    got = measure(index, leave_in)
    written = results.write_new(RESULTS / f"compare_{index}.json", got)
    print(index, got["months"], "every entry agrees:", got["every_entry_agrees"], "| written to", written.name)
    print("  the same inputs:", {name: value for name, value in got["the_same_inputs"].items() if not isinstance(value, dict)})
    for entry, one in got["each"].items():
        print(f"  {entry:11s} months {one['months']:3d} agree {one['months_that_agree']:3d} | both {one['name_months']['both']:6d} "
              f"only mine {one['name_months']['only_mine']:5d} only theirs {one['name_months']['only_theirs']:5d} apart {one['values_apart']:5d} "
              f"ranks apart {one['ranks_apart']:6d} largest {one['largest_difference']}")
    one = got["the_combination_alone"]
    print(f"  the combination alone: months {one['months']} agree {one['months_that_agree']} only mine {one['name_months']['only_mine']} "
          f"only theirs {one['name_months']['only_theirs']} apart {one['values_apart']} ranks apart {one['ranks_apart']} largest {one['largest_difference']}")
    print("  financial companies with a value:", got["financial_companies"]["name_months_with_a_value_in_the_workstreams"])
    print("  equal values:", {entry: (found["classes_apart"], found["near_and_not_equal"]) for entry, found in got["equal_values"].items()})


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
