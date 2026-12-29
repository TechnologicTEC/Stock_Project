"""
The checking session's own values of WS-18's three entries beside the features' own, for every member month of an index.

THE RULE is the one in the opening text of own_values.py, committed at f9c0dd9 before this file was written and before
any value of the features was read: the same names have a value, every value is close to the other (1e-12 of the larger
for WS18-RDM and WS18-OCFP, 1.5e-12 for WS18-ALL), and every name has the same rank in both. Anything else is a
difference, counted by kind and named. How many values are the same to the last digit is given too. WS18-ALL is compared
twice: the own version's combination of its own two, and the own version's combination of the FEATURES' two, each beside
the features' own combination.

THE FEATURES' OWN VALUES are made here by the features' own functions (research.lab.features.ws_18: rdm.FEATURE,
ocfp.FEATURE and combined.FEATURE) on the lab's own panel, month by month, as the harness and research.lab.enough_values
make them. THE OWN VERSION'S are read from the file own_values.py wrote, held to the two hashes in its committed result:
they are not made again here. Beside the values, the figure behind each is compared: the tag, the period's last day and
the day it became public, as research.lab.features.filed gives them for the feature and as the own version found them.

NOTHING HERE COMPUTES OR READS A RETURN, nothing runs the harness, and nothing makes a call. Nothing is changed in either
version to make them agree.

    (from the working copy's top, one index a run) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_18.compare_values sp500
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

from research.reviews.ws_18 import own_values as own

KEPT = 200                                                # differences written out in full for each comparison; the count is of all
KINDS = ("a value here only", "a value in the features only", "values apart", "ranks apart")


class NotTheValuesCommitted(RuntimeError):
    """The own version's file of values is not the one its committed result names. Nothing was compared."""


def own_values_held(path, result: dict) -> pd.DataFrame:
    """The own version's values, only if the file and the values in it are the ones the committed result names by their hashes."""
    body = Path(path).read_bytes()
    found = hashlib.sha256(body).hexdigest()
    if found != result["values_file"]["sha256"]:
        raise NotTheValuesCommitted(f"{Path(path).name} is not the file its result names (its hash is {found[:12]}..., the result's {str(result['values_file']['sha256'])[:12]}...)")
    frame = pd.read_parquet(path)
    if own.hash_of(frame) != result["sha256_of_every_value"]:
        raise NotTheValuesCommitted(f"the values in {Path(path).name} do not have the hash its result gives")
    return frame


def of_the_features(panel, months) -> tuple[dict, dict]:
    """({entry: {month: {name: value}}} as the features' own functions give them, {item: {month: {name: (tag, period end, day public)}}} of the figures behind)."""
    from research.lab.features import filed
    from research.lab.features.ws_18 import combined, ocfp, rdm

    features = {own.RDM: rdm.FEATURE, own.OCFP: ocfp.FEATURE, own.ALL: combined.FEATURE}
    theirs, behind = {entry: {} for entry in features}, {item: {} for item in own.TAGS}
    for month in months:
        view = panel.at(month.as_of)
        for entry, feature in features.items():
            values = pd.to_numeric(feature.values(view), errors="raise")
            theirs[entry][month.label] = {str(key): float(value) for key, value in values.items() if value == value}
        for item in own.TAGS:
            got = filed.figures(view, item)
            behind[item][month.label] = {str(row.Index): (row.tag, row.period_end, row.known_on) for row in got.itertuples() if row.value == row.value}
        panel.forget(month.as_of)
    return theirs, behind


def _one(entry: str, months: list, mine_of, theirs: dict, member_months: int) -> dict:
    counts, found, both, exact, same_months = {kind: 0 for kind in KINDS}, [], 0, 0, 0
    for month in months:
        mine, other = mine_of(month), theirs.get(month, {})
        apart = own.differences(mine, other, close=own.CLOSE[entry], relative=entry != own.ALL)
        shared = set(mine) & set(other)
        both += len(shared)
        exact += sum(mine[name] == other[name] for name in shared)
        same_months += not apart
        for name, kind, here, there in apart:
            counts[kind] += 1
            found.append({"month": month, "key": name, "kind": kind, "here": here, "the_features": there})
    return {"member_months": member_months, "with_a_value_in_both": both, "the_same_to_the_last_digit": exact, **counts, "months": len(months),
            "months_the_same": same_months, "differences_in_all": len(found), "differences": found[:KEPT]}


def _figures(item: str, short: str, by_month: dict, behind: dict) -> dict:
    both, same, found = 0, 0, []
    for month, rows in by_month.items():
        has = rows[rows[f"{short}_state"] == "value"]
        mine = {key: (tag, end, public) for key, tag, end, public in zip(has["key"], has[f"{short}_tag"], has[f"{short}_period_end"], has[f"{short}_public"])}
        other = behind.get(month, {})
        for key in sorted(set(mine) | set(other)):
            here, there = mine.get(key), other.get(key)
            if here is not None and there is not None:
                both += 1
                same += tuple(here) == tuple(there)
            if here is None or there is None or tuple(here) != tuple(there):
                kind = "a figure here only" if there is None else "a figure in the features only" if here is None else "another tag, period or day"
                found.append({"month": month, "key": key, "kind": kind, "here": None if here is None else [str(part) for part in here],
                              "the_features": None if there is None else [str(part) for part in there]})
    out = {"with_a_figure_in_both": both, "the_same_tag_period_and_day": same, "differences": found[:KEPT]}
    return out if len(found) <= KEPT else {**out, "differences_in_all": len(found)}


def hash_of_the_features(theirs: dict, mine: pd.DataFrame) -> str:
    """The features' values hashed as own_values.hash_of hashes the own version's: equal hashes mean every member month the same to the last digit."""
    frame = mine[["month", "key"]].copy()
    for entry in own.ENTRIES:
        frame[entry] = [theirs[entry].get(month, {}).get(key, float("nan")) for month, key in zip(frame["month"], frame["key"])]
    return own.hash_of(frame)


def compared(mine: pd.DataFrame, theirs: dict, behind: dict) -> dict:
    """The comparison of every entry, of the combination made here from the features' two, and of the figures behind the two."""
    by_month = {month: rows for month, rows in mine.groupby("month", sort=True)}
    months = list(by_month)

    def side(entry):
        return lambda month: {key: value for key, value in zip(by_month[month]["key"], by_month[month][entry]) if value == value}

    each = {entry: _one(entry, months, side(entry), theirs[entry], len(mine)) for entry in own.ENTRIES}
    again = {month: own.combine([theirs[entry].get(month, {}) for entry in own.COMBINES]) for month in months}
    isolated = _one(own.ALL, months, lambda month: again[month], theirs[own.ALL], len(mine))
    figures = {item: _figures(item, short, by_month, behind[item]) for item, short in own.SHORT.items()}
    the_same = (all(not one["differences_in_all"] for one in (*each.values(), isolated)) and all(not one["differences"] for one in figures.values()))
    return {"the_same": the_same, "each": each, "the_combination_of_the_features_two": isolated, "figures_behind": figures,
            "sha256_of_every_value_of_the_features": hash_of_the_features(theirs, mine)}


def main(index: str) -> None:
    from research.lab import paths, results, run_settings, working_copy
    from research.lab.features.ws_18 import combined
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    commit = working_copy.require_clean()
    result = json.loads((own.RESULTS / f"own_values_{index}.json").read_text(encoding="utf-8"))
    mine = own_values_held(own.values_file(index), result)
    settings = run_settings.for_index(index)
    months = settings.months_in()
    tables = settings.lab_tables(*combined.TABLES)
    about = {name: {part: settings.lab_table(name).about[part] for part in ("file", "sha256", "rows")} for name in combined.TABLES}
    if about != result["tables"]:
        raise NotTheValuesCommitted("the lab's tables are not the ones the own version was made from")
    theirs, behind = of_the_features(settings.panel(months, source=settings.source(), tables=tables), months)
    got = {"what": "the checking session's own values of WS-18's entries beside the features' own, every member month; no return is read",
           "index": index, "commit": commit, "the_rule": "the opening text of research/reviews/ws_18/own_values.py, committed at f9c0dd9",
           "own_values": {"result": f"own_values_{index}.json", "made_from_commit": result["made_from_commit"], "sha256_of_every_value": result["sha256_of_every_value"]},
           "tables": about, **compared(mine, theirs, behind)}
    written = results.write_new(own.RESULTS / f"compare_values_{index}.json", got)
    print(index, "the same:", got["the_same"], "| written to", written.name)
    for entry, one in {**got["each"], "ALL of the features' two": got["the_combination_of_the_features_two"]}.items():
        print(f"  {entry:25s} in both {one['with_a_value_in_both']:6d}  to the last digit {one['the_same_to_the_last_digit']:6d}  "
              + "  ".join(f"{kind}: {one[kind]}" for kind in KINDS))
    for item, one in got["figures_behind"].items():
        print(f"  {item:25s} figures in both {one['with_a_figure_in_both']:6d}  the same tag, period and day {one['the_same_tag_period_and_day']:6d}  differences {one.get('differences_in_all', len(one['differences']))}")
    print("  the two hashes are equal:", got["sha256_of_every_value_of_the_features"] == result["sha256_of_every_value"])


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
