"""
Shows, before a workstream's first entry runs, that every member of its combination entry and the combination itself give enough
values in an index (research/plans/combination-entry-design.md, "The order of work", step 2).

THE RULE (the owner, 24 Dec 2026): ""Enough values" means at least 20 names with a value in at least half of the window's months, in
both indexes; a script shows it for every member before the first entry runs." The window is discovery and validation, the months
the harness runs on. Beside it, with no rule taken from it: in how many of those months at least two of the values differ. The
harness needs one such month, and refuses the run without it (TooFewValues).

NO RETURN IS READ. The values are made by the features' own functions on the lab's own panel, as the harness makes them.

    (from the working copy's top, one index a run) RESEARCH_DATA_ROOT=<the data folder> python -m research.lab.enough_values ws_02 sp500

It reads research/lab/features/ws_02/combined.py: FEATURE, made by research.lab.features.combination.of, and TABLES, the names
of the lab's tables that any member reads, or (). A workstream with a table of its own calls `show` with it, from a script of its
own. The result is research/workstreams/ws_02/results/enough_values_<index>.json, written once: to show a changed list, rename
the earlier one (_run1) and commit it.

IT REFUSES (NotYet) a registration the registry check names something in, a feature whose members are not the entry's list,
and a file one of whose entries has run: after the first run no member is taken out for any reason. And, as a run does, a working
copy that is not clean: the result names the commit.

A MEMBER THAT DOES NOT GIVE ENOUGH, in either index, is taken out of the combination by a dated line under taken_out
(research.lab.registry.combination_problems), committed before the first run; then this is run again on the list that is left.
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pandas as pd

from research.lab import registry, stats
from research.lab.features import combination

MIN_NAMES = stats.MIN_NAMES
RULE = f"at least {MIN_NAMES} names with a value in at least half of the window's months, in both indexes (the owner, 24 Dec 2026)"


class NotYet(RuntimeError):
    """The combination is not as registered, or an entry has run. Nothing is shown."""


def file_name(index: str) -> str:
    return f"enough_values_{index}.json"


def _of(labels: list, names: list, different: list) -> dict:
    enough = [n >= MIN_NAMES for n in names]
    there = [label for label, n in zip(labels, names) if n]
    return {"months_with_20_names": sum(enough), "enough": 2 * sum(enough) >= len(labels), "first_month": there[0] if there else None,
            "last_month": there[-1] if there else None, "names_in_the_middle_month": sorted(names)[len(names) // 2],
            "months_with_20_names_and_two_values": sum(ok and n >= 2 for ok, n in zip(enough, different))}


def measured(feature, panel, months) -> dict:
    """{"rule", "months", "entries": {id: what is shown of it}, "not_enough": [ids]} of each member, then of the combination."""
    each = [*feature.members, feature]
    names, different = {one.label.id: [] for one in each}, {one.label.id: [] for one in each}
    for month in months:
        view = panel.at(month.as_of)
        found = {one.label.id: one.values(view) for one in feature.members}
        found[feature.label.id] = combination.combined(found, view.keys())          # as the feature itself does, and each member made once
        for entry_id, values in found.items():
            values = pd.to_numeric(values, errors="coerce")
            names[entry_id].append(int(values.count()))
            different[entry_id].append(int(values.nunique()))
    labels = [month.label for month in months]
    entries = {entry_id: _of(labels, names[entry_id], different[entry_id]) for entry_id in names}
    return {"rule": RULE, "months": len(labels), "first": labels[0], "last": labels[-1], "entries": entries,
            "not_enough": [entry_id for entry_id, got in entries.items() if not got["enough"]]}


def refuse_unless_ready(feature, registry_file) -> None:
    """NotYet unless the feature is its registry entry's combination, as registered, and no entry of the file has run."""
    entry_id, path = feature.label.id, Path(registry_file)
    data, problem = registry._read(path)
    entry = next((entry for _, _, entry in registry.entries(data or {}) if isinstance(entry, dict) and str(entry.get("id")) == entry_id), None)
    if entry is None:
        raise NotYet(f"{problem or f'{path.name}: no entry {entry_id}'}. Register every entry and the combination in one commit first.")
    runs = registry.runs_of(path)
    if runs:
        raise NotYet(f"{entry_id}: an entry of {path.name} has run ({', '.join(name for name, _ in runs[:5])}). This is shown before the first run.")
    wrong = registry.combination_problems(path)
    if wrong:
        raise NotYet("; ".join(wrong))
    mine, listed = [one.label.id for one in feature.members], entry["combines"]
    if mine != listed:
        raise NotYet(f"{entry_id}: the feature averages {', '.join(mine)}, and the entry's list is {', '.join(listed)}, in that order")


def show(feature, index: str, *, lab_tables=(), own_tables: dict | None = None) -> dict:
    """Measures one index and writes its result."""
    from research.lab import paths, results, run_settings, working_copy
    from research.lab0 import guard

    folder = feature.label.workstream.replace("-", "_")
    refuse_unless_ready(feature, registry.FOLDER / f"{folder}.yaml")
    commit = working_copy.require_clean()
    guard.use_scratch(paths.scratch_db())
    settings = run_settings.for_index(index)
    months = settings.months_in()
    tables = {**(settings.lab_tables(*lab_tables) if lab_tables else {}), **(own_tables or {})}
    got = {"what_it_is": "how many names have a value in each month, for each member of the combination and for itself; no return is read",
           "combination": feature.label.id, "index": index, "commit": commit, "lab_tables": list(lab_tables), "own_tables": sorted(own_tables or {}),
           **measured(feature, settings.panel(months, source=settings.source(), tables=tables), months)}
    results.write_new(working_copy.REPO / "research" / "workstreams" / folder / "results" / file_name(index), got)
    return got


def main(folder: str, index: str) -> None:
    made = importlib.import_module(f"research.lab.features.{folder}.combined")
    got = show(made.FEATURE, index, lab_tables=made.TABLES)
    for entry_id, one in got["entries"].items():
        print(f"{entry_id}: 20 names in {one['months_with_20_names']} of {got['months']} months; enough: {'yes' if one['enough'] else 'NO'}")
    print(f"{index}: not enough: {', '.join(got['not_enough']) or 'none'}")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
