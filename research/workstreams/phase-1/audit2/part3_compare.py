"""The delta check, part 3: the 2021-26 baseline's new re-run held against its
saved result and the audit's re-run, value by value. WRITTEN AND COMMITTED
BEFORE THE NEW RE-RUN EXISTS; the rule below is not changed after it does.

THE THREE FILES.
  saved   research/workstreams/phase-1/results/fixes_to_12_dec_baseline_effect.json
          (the run of 99b62a7), as it stands in this working copy
  audit   research/workstreams/phase-1/audit/results/part3_fixes_to_12_dec_baseline_effect.json
          (the audit's re-run, made at 00f73d9)
  new     research/workstreams/phase-1/audit2/results/part3_fixes_to_12_dec_baseline_effect.json
          (this check's re-run, made by audit2/part3_rerun.py)
They are compared pairwise: saved and audit, saved and new, audit and new.

THE RULE. Every value in one file must equal the other file's value EXACTLY,
with no tolerance, leaf by leaf, over the whole file. A leaf is any value
that is not a dict or a list with something in it (an empty dict or list is a
leaf of its own); its path is the keys and list positions that lead to it.
Two leaves are equal when they are of the same JSON type and equal (1 and 1.0
are NOT equal; two NaN are equal, as the same written value). A path in one
file only is a difference. The only leaves that may differ are THE RUN'S OWN
STAMP, named one by one in STAMP below; each is listed in the result with
both values, equal or not. A stamp path missing from either file is a
difference, not a stamp. The rule passes for a pair when no leaf outside the
stamp differs.

THE STAMP, chosen by reading the saved file's structure and the audit's
comparison (audit/part3_compare.py and its result, part3_compare.json):
  run/repo_commit   the commit the run was made from (the worktree's HEAD).
The saved file holds no time it ran, no date and no duration, so nothing else
is the run's own. The other seven fields under "run" (engine_tree,
engine_last_commit, engine_uncommitted_changes, lab_uncommitted_changes,
pinned_engine_tree, on_pinned_engine, sector_classification) say what code
and state the measurement ran on, so they must match like any figure. The
audit took the whole "run" key as stamps; on its pair only run/repo_commit
differed.

WHAT IT WRITES, for each pair: the count of leaves (the paths in either
file), the count equal, the count differing outside the stamp, every
differing path with both values, the largest absolute difference among the
differing numbers (None if no two numbers differ), the stamp fields with
both values, and whether the rule passes. For each file, the headline
figures it finds: the rows of part 1 (name_dates and the length of each),
the check's values that differ from the saved panel, and every table's
composite mean IC, t and months for each index (the two the audit quoted are
the tables "with_the_returns_too": S&P 500 +0.0275, t 1.81; S&P 400 +0.0203,
t 1.49). The check's count of values (the audit's 2,079) is printed by the
script, not saved; it is taken from the new run's log ("printed") where that
holds it. The result goes to audit2/results/part3_compare.json through
research.lab.results.write_new. The screen gets a summary only.

    (from this working copy) RESEARCH_DATA_ROOT=<the data folder>
        python research/workstreams/phase-1/audit2/part3_compare.py

    --saved-against-the-audit   compares the saved file and the audit's re-run
                                only, prints the counts and writes nothing
                                (a check of this script before the new
                                re-run exists).
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths, pull, results  # noqa: E402  (importing the lab puts the price-source guard in place)
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
import math  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
PHASE_1 = HERE.parent
NAME = "fixes_to_12_dec_baseline_effect"
FILES = {"saved": PHASE_1 / "results" / f"{NAME}.json",
         "audit": PHASE_1 / "audit" / "results" / f"part3_{NAME}.json",
         "new": HERE / "results" / f"part3_{NAME}.json"}
NEW_RUN_LOG = HERE / "results" / f"part3_runlog_{NAME}.json"
OUT = HERE / "results" / "part3_compare.json"
STAMP = (("run", "repo_commit"),)
MISSING = "(not in this file)"
THE_CHECK = "THE CHECK"


def leaves(value, path: tuple = ()) -> dict:
    """{path: leaf} over the whole value."""
    found = {}
    if isinstance(value, dict) and value:
        for key, inner in value.items():
            found.update(leaves(inner, path + (key,)))
    elif isinstance(value, list) and value:
        for i, inner in enumerate(value):
            found.update(leaves(inner, path + (i,)))
    else:
        found[path] = value
    return found


def shown(path: tuple) -> str:
    return "/".join(f"[{part}]" if isinstance(part, int) else str(part) for part in path)


def same(a, b) -> bool:
    if type(a) is not type(b):
        return False
    if isinstance(a, float) and math.isnan(a) and math.isnan(b):
        return True
    return a == b


def is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def compare(a: dict, b: dict) -> dict:
    left, right = leaves(a), leaves(b)
    every = list(left) + [path for path in right if path not in left]
    equal, differing, stamp = 0, [], []
    for path in every:
        x, y = left.get(path, MISSING), right.get(path, MISSING)
        if path in STAMP and path in left and path in right:
            stamp.append({"path": shown(path), "first": x, "second": y, "equal": same(x, y)})
            if same(x, y):
                equal += 1
            continue
        if path in left and path in right and same(x, y):
            equal += 1
            continue
        item = {"path": shown(path), "first": x, "second": y}
        if is_number(x) and is_number(y):
            item["absolute_difference"] = abs(y - x)
        differing.append(item)
    gaps = [item["absolute_difference"] for item in differing if "absolute_difference" in item]
    return {"leaves": len(every), "equal": equal, "differing_outside_the_stamp": len(differing),
            "stamp_fields_that_differ": sum(not item["equal"] for item in stamp),
            "largest_absolute_difference_among_numbers": max(gaps) if gaps else None,
            "the_rule_passes": not differing, "stamp": stamp, "differing": differing}


def headline(data: dict) -> dict:
    part_1 = data.get("part_1", {})
    tables = data.get("tables", {})
    composite = {index: {table: {key: (figures.get("composite") or {}).get(key) for key in ("mean_ic", "t", "months")}
                         for table, figures in by_table.items()} for index, by_table in tables.items()}
    quoted = {index: composite.get(index, {}).get("with_the_returns_too") for index in ("sp500", "sp400")}
    return {"rows_part_1_name_dates": part_1.get("name_dates"), "rows_part_1_each": len(part_1.get("each", [])),
            "the_check_values_that_differ_from_the_saved_panel": part_1.get("the_check_values_that_differ_from_the_saved_panel"),
            "the_two_the_audit_quoted_with_the_returns_too": quoted, "composite_every_table": composite}


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def summary(first: str, second: str, got: dict) -> str:
    return (f"{first} against {second}: {got['leaves']} leaves, {got['equal']} equal, {got['differing_outside_the_stamp']} differ outside "
            f"the stamp, largest gap {got['largest_absolute_difference_among_numbers']}, stamp fields that differ "
            f"{got['stamp_fields_that_differ']} | the rule {'PASSES' if got['the_rule_passes'] else 'DOES NOT PASS'}")


def main(argv: list[str]) -> int:
    only_two = "--saved-against-the-audit" in argv
    names = ("saved", "audit") if only_two else ("saved", "audit", "new")
    for name in names:
        if not FILES[name].is_file():
            print(f"STOP: the {name} file is not there ({FILES[name].name}). Nothing was compared and nothing was written.")
            return 2
    data = {name: read(FILES[name]) for name in names}
    pairs = [("saved", "audit")] if only_two else [("saved", "audit"), ("saved", "new"), ("audit", "new")]
    out_pairs = {}
    for first, second in pairs:
        got = compare(data[first], data[second])
        out_pairs[f"{first}_against_{second}"] = got
        print(summary(first, second, got))
        for item in got["stamp"]:
            print(f"   stamp {item['path']}: {item['first']} | {item['second']}")
    heads = {name: headline(data[name]) for name in names}
    for name, head in heads.items():
        quoted = head["the_two_the_audit_quoted_with_the_returns_too"]
        print(f"{name}: part 1 rows {head['rows_part_1_name_dates']} ({head['rows_part_1_each']} listed), check values that differ "
              f"{head['the_check_values_that_differ_from_the_saved_panel']} | S&P 500 {quoted['sp500']} | S&P 400 {quoted['sp400']}")
    if only_two:
        print("--saved-against-the-audit: nothing was written.")
        guard.assert_scratch(paths.scratch_db())
        return 0
    printed = read(NEW_RUN_LOG).get("printed", []) if NEW_RUN_LOG.is_file() else []
    check_lines = [line for line in printed if THE_CHECK in line]
    out = {"rule": "this script's docstring, written and committed before the new re-run existed",
           "files": {name: str(path.relative_to(PHASE_1.parents[2])).replace("\\", "/") for name, path in FILES.items()},
           "stamp": [shown(path) for path in STAMP], "pairs": out_pairs, "headline_figures": heads,
           "the_check_as_the_new_run_printed_it": check_lines or "not in the new run's log",
           "every_pair_passes": all(got["the_rule_passes"] for got in out_pairs.values())}
    results.write_new(OUT, out, default=str)
    print(f"the check as the new run printed it: {check_lines or 'not in the new run log'}")
    print(f"every pair passes the rule: {out['every_pair_passes']} | wrote {OUT.name}")
    guard.assert_scratch(paths.scratch_db())
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main(sys.argv[1:]))
