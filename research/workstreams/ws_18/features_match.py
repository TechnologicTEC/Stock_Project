"""Do WS-18's features give the values the entries were measured with before registration? On filed figures and market caps only: NO RETURN IS READ HERE, no IC is worked out, and nothing goes through
the harness.

For every member of an index in every discovery and validation month: the value of WS18-RDM, WS18-OCFP and WS18-ALL from research/lab/features/ws_18/, beside the one that values_only.py gives (its
`entries`, and the lab's average of the two). The two are written apart and share only the lab's own helpers.

THE RULE, WRITTEN BEFORE THE RUN (committed before the first run of this script)
  1. THE SAME VALUE, TO THE LAST DIGIT, or blank in both, for all three in every member month. No value is infinite. Each one that is not so is written down by entry, month and name, with both
     values, and the reason is looked for before anything else is done.
  2. THE VALUES BESIDE THEM ARE THE ONES MEASURED. results/values_only_<index>.json holds what was found of them and not the values themselves, so values_only.py makes them again, and what it wrote
     down is worked out again from them. Each must be equal to what the file has: the hashes of the four tables, the months, the member months, the coverage of the three by year and sector, why a value
     is blank, the share from each tag, and how alike the three are, not rounded. values_only.py, the lab outside features/ws_18 and the engine must be as they were at the commit that measured, MEASURED_AT.
If either fails, the script writes what it found and says so, and the work stops.

HOW IT IS MADE QUICK, as values_only.py is: four workers, each handed only the rows its months can use. In the first month of each worker the features are made again from the whole tables, as the
harness hands them over, and the run stops if one value differs.

    (from the working copy's top, one index a run) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_18.features_match sp500
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import numpy as np
import pandas as pd

from research.lab.features import combination, filed
from research.lab.features.ws_18 import combined
from research.workstreams.ws_18 import values_only as vo

NAMES = [one.label.id for one in (*combined.FEATURE.members, combined.FEATURE)]
MEASURED_AT = "6b0fa5a"
UNCHANGED = ("research/workstreams/ws_18/values_only.py", "research/lab", "engine", ":(exclude)research/lab/features/ws_18")


def ours(view) -> pd.DataFrame:
    """The three features' values, as the harness would ask for them."""
    return pd.DataFrame({one.label.id: one.values(view) for one in (*combined.FEATURE.members, combined.FEATURE)}).reindex(view.keys())


def one_month(view, sectors: dict) -> pd.DataFrame:
    """A row a name: ours; the values measured, with "measured " before the name; and why each is blank, the tag and the sector, as values_only.py has them."""
    theirs = vo.entries(view)
    theirs[vo.ALL] = combination.combined({name: theirs[name] for name in vo.ENTRIES}, view.keys())
    out = ours(view).join(theirs[[*NAMES, *(f"{name} blank" for name in vo.ENTRIES), "RDM_tag"]].rename(columns={name: f"measured {name}" for name in NAMES}))
    out["sector"] = [sectors.get((view.month.label, key), "none") for key in out.index]
    return out.rename_axis("key").reset_index().assign(month=view.month.label)


# --- what is written down ----------------------------------------------------------------------------------

def _said(value: float) -> float | None:
    return None if np.isnan(value) else float(value)


def compared(frame: pd.DataFrame) -> dict:
    """Rule 1: each feature beside the values measured, and every one that differs by name."""
    each, differ = {}, []
    for name in NAMES:
        mine, measured = frame[name].to_numpy(dtype=float), frame[f"measured {name}"].to_numpy(dtype=float)
        blank = np.isnan(mine) & np.isnan(measured)
        unlike, infinite = ~blank & (mine != measured), int((np.isinf(mine) | np.isinf(measured)).sum())
        each[name] = {"rows": len(frame), "with_a_value_in_both": int((~np.isnan(mine) & ~np.isnan(measured)).sum()), "blank_in_both": int(blank.sum()), "that_differ": int(unlike.sum()),
                      "infinite": infinite, "the_same": bool(not unlike.any() and not infinite and len(frame) and not blank.all())}
        differ += [{"entry": name, "month": frame["month"].iat[at], "key": frame["key"].iat[at], "feature": _said(mine[at]), "measured": _said(measured[at])} for at in np.flatnonzero(unlike)]
    return {"every_value_is_the_same": all(one["the_same"] for one in each.values()), "each": each, "that_differ": differ}


def summed_up(frame: pd.DataFrame, months: int) -> dict:
    """What values_only.py writes down of the three, worked out again from the values made here by it."""
    values = frame.drop(columns=NAMES).rename(columns={f"measured {name}": name for name in NAMES})
    return {"coverage": {name: vo.covered(values, name, months) for name in NAMES},
            "why_blank": {name: {str(why): int(n) for why, n in values[f"{name} blank"].value_counts().items()} for name in vo.ENTRIES},
            "research_spending_by_tag_pct": filed.share_by_tag([values["RDM_tag"]]), "alike_among_themselves": vo.alike(values, NAMES, NAMES)}


def not_as_recorded(frame: pd.DataFrame, labels: list, tables: dict, said: dict) -> list:
    """Rule 2: the parts of values_only_<index>.json that the values made again do not give back. [] where all are equal."""
    found = {"tables": tables, "months": [labels[0], labels[-1], len(labels)], "member_months": len(frame), **json.loads(json.dumps(summed_up(frame, len(labels))))}
    held = {**said, "tables": {name: said["tables"].get(name) for name in tables}}
    return [part for part, value in found.items() if value != held[part]]


# --- the run -----------------------------------------------------------------------------------------------

def _refuse(key, day, entry):
    raise AssertionError("no feature of WS-18 reads a name's prices")


def some_months(job: tuple) -> pd.DataFrame:
    """The rows of a run of months. The features of the first are made from the whole tables too."""
    from research.lab import run_settings

    index, labels = job
    lab, source = run_settings.for_index(index), SimpleNamespace(name=_refuse)
    months = [month for month in lab.months_in() if month.label in set(labels)]
    whole = lab.lab_tables(*combined.TABLES)
    again = ours(lab.panel(months[:1], source=source, tables=whole).at(months[0].as_of))
    panel = lab.panel(months, source=source, tables={**whole, "filed_figures": vo.trimmed(whole["filed_figures"], months[0].as_of, months[-1].as_of)})
    pd.testing.assert_frame_equal(ours(panel.at(months[0].as_of)), again, check_exact=True)
    parts = []
    for month in months:
        parts.append(one_month(panel.at(month.as_of), lab.sectors))
        panel.forget(month.as_of)
    return pd.concat(parts, ignore_index=True)


def main(index: str) -> None:
    import subprocess
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import paths, run_settings, working_copy
    from research.lab.results import write_new
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    commit = working_copy.require_clean()
    changed = subprocess.run(["git", "diff", "--name-only", MEASURED_AT, "HEAD", "--", *UNCHANGED], cwd=working_copy.REPO, capture_output=True, text=True, check=True).stdout.split()
    lab = run_settings.for_index(index)
    labels = [month.label for month in lab.months_in()]
    size = -(-len(labels) // vo.WORKERS)
    jobs = [(index, labels[at:at + size]) for at in range(0, len(labels), size)]
    with ProcessPoolExecutor(vo.WORKERS, initializer=vo._start) as pool:
        frame = pd.concat(list(pool.map(some_months, jobs)), ignore_index=True)
    tables = {name: lab.lab_table(name).about["sha256"] for name in combined.TABLES}
    said = json.loads((vo.RESULTS / f"values_only_{index}.json").read_text(encoding="utf-8"))
    unlike = not_as_recorded(frame, labels, tables, said)
    got = {"what_it_is": "WS-18's features beside the values measured before registration, by the rule in features_match.py; no return is read", "index": index, "commit": commit, "tables": tables,
           "months": [labels[0], labels[-1], len(labels)], "member_months": len(frame), "measured_at": MEASURED_AT, "changed_since_the_measure": changed,
           "parts_of_the_measure_not_given_back": unlike, "the_values_beside_them_are_those_measured": not unlike and not changed,
           "months_made_from_the_whole_tables_too": [job[1][0] for job in jobs], **compared(frame)}
    print(index, "every value is the same:", got["every_value_is_the_same"], "| they are those measured:", got["the_values_beside_them_are_those_measured"], unlike, changed,
          "| that differ:", len(got["that_differ"]), "| written to", write_new(vo.RESULTS / f"features_match_{index}.json", got).name)


if __name__ == "__main__":
    import sys

    from research.lab import pull

    if len(sys.argv) != 2 or sys.argv[1] not in vo.INDEXES:
        raise SystemExit(__doc__)
    with pull.no_network():
        main(sys.argv[1])
