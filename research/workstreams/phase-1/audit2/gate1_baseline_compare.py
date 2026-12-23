"""Gate 1, run 1: the new baseline file held against the saved one, value by value. WRITTEN AND COMMITTED BEFORE THE NEW
FILE EXISTS; the rule is not changed after it does.

THE RULE, his words (the owner, 22 Dec 2026): "compared value by value with the saved one. Only the commit stamp, and fields
the code has added since, may differ. Name each one."

  the commit stamp        run/repo_commit, and nothing else: part 3's own STAMP (part3_compare.py)
  a field added since     a path the new file has and the saved file has not
  anything else           a path in the saved file with another value or type in the new one, or gone from it, DIFFERS, and
                          the rule does not pass

Every value is compared exactly, leaf by leaf, by part 3's own compare().

SAID BEFORE THE RUN. Merging main into the branch (1e14583) changed two files of engine/ (data_sources/alpaca_client.py
and snapshot.py). So three fields of the `run` block must differ from the saved file: KNOWN_BEFORE below. They are neither
the commit stamp nor added fields, so THE RULE DOES NOT EXCUSE THEM, and this script does not. It says apart whether
anything else differs.

    (from this working copy) RESEARCH_DATA_ROOT=<the data folder>
        python research/workstreams/phase-1/audit2/gate1_baseline_compare.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

import part3_compare as part3  # noqa: E402  (starts on the lab's scratch database)

from research.lab import pull, results  # noqa: E402

NEW = part3.HERE / "results" / f"gate1_{part3.NAME}.json"
RUN_LOG = part3.HERE / "results" / f"gate1_runlog_{part3.NAME}.json"
OUT = part3.HERE / "results" / "gate1_compare.json"
KNOWN_BEFORE = ("run/engine_tree", "run/engine_last_commit", "run/on_pinned_engine")


def judge(saved: dict, new: dict) -> dict:
    """The rule on two files: what is stamp, what was added, and what differs."""
    got = part3.compare(saved, new)
    added = [item for item in got["differing"] if item["first"] == part3.MISSING]
    differ = [item for item in got["differing"] if item["first"] != part3.MISSING]
    return {"leaves": got["leaves"], "equal": got["equal"], "the_commit_stamp": got["stamp"], "added_since": added, "differ": differ,
            "differ_known_before_the_run": [item["path"] for item in differ if item["path"] in KNOWN_BEFORE],
            "differ_not_known_before_the_run": [item["path"] for item in differ if item["path"] not in KNOWN_BEFORE],
            "the_rule_passes": not differ and len(got["stamp"]) == len(part3.STAMP)}


def main() -> int:
    saved, new, log = part3.read(part3.FILES["saved"]), part3.read(NEW), part3.read(RUN_LOG)
    got = judge(saved, new)
    out = {"rule": "this script's docstring, written and committed before the new file existed", "ran_at_commit": log["commit"],
           "exit_code": log["exit_code"], "seconds": log["seconds"], **got,
           "headline_figures": {"saved": part3.headline(saved), "new": part3.headline(new)},
           "the_check_as_the_new_run_printed_it": [line for line in log["printed"] if part3.THE_CHECK in line]}
    results.write_new(OUT, out, default=str)
    print(f"{got['leaves']} values, {got['equal']} equal; stamp {[item['path'] for item in got['the_commit_stamp']]}; added since "
          f"{[item['path'] for item in got['added_since']]}")
    for item in got["differ"]:
        print(f"   DIFFERS {item['path']}: {item['first']} | {item['second']}")
    print(f"differ and not known before the run: {got['differ_not_known_before_the_run'] or 'none'}")
    for name, head in out["headline_figures"].items():
        print(f"   {name}: {head['the_two_the_audit_quoted_with_the_returns_too']}")
    print(f"the rule {'PASSES' if got['the_rule_passes'] else 'DOES NOT PASS'} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(main())
