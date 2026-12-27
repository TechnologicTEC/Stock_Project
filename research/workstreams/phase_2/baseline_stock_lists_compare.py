"""The baseline of baseline_stock_lists_rerun.py held against the latest one, value by value. WRITTEN AND COMMITTED BEFORE THE NEW FILE EXISTS; the rule is not
changed after it does.

THE RULE. Against results/market_caps_fixes_to_12_dec_baseline_effect.json every value is equal, exactly, but for FOUR FIELDS. Each of the four must differ, and
must hold what is written here, since the engine's files changed and the pin has not moved yet:
  run/repo_commit           the commit it was run at: the one its run log names
  run/engine_tree           975364f5... before, 403f7325... now (engine/ as main has it at 48050fa, after pull request 15)
  run/engine_last_commit    953466bf... before, 48050fac... now (the merge of pull request 15, the last commit that touched engine/)
  run/on_pinned_engine      true before, false now
THE OTHER FOUR THAT DESCRIBE THE ENGINE AND ITS PIN MUST BE EQUAL, like any figure: run/pinned_engine_tree, run/engine_uncommitted_changes,
run/lab_uncommitted_changes, run/sector_classification. A path in one file only is a difference. The run must have ended with exit code 0.

IF IT PASSES, the pin moves to 403f7325, on the owner's word of 27 Dec 2026. If anything else differs, the pin stays and the work stops there.

    (from this working copy's top) RESEARCH_DATA_ROOT=<the data folder>
        python research/workstreams/phase_2/baseline_stock_lists_compare.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, ".")
sys.path.insert(0, str(HERE.parent / "phase-1" / "audit2"))

import part3_compare as part3  # noqa: E402  (starts on the lab's scratch database)

from research.lab import pull, results  # noqa: E402

OLD = HERE / "results" / f"market_caps_{part3.NAME}.json"
NEW = HERE / "results" / f"stock_lists_{part3.NAME}.json"
RUN_LOG = HERE / "results" / f"stock_lists_runlog_{part3.NAME}.json"
OUT = HERE / "results" / "stock_lists_baseline_compare.json"
MUST_DIFFER = {"run/engine_tree": ["975364f597707249bfc24e90b3e765cb16a8a561", "403f7325f99b6344da2c9d42b1da165e32e178b1"],
               "run/engine_last_commit": ["953466bf01e51ddd3f0a4495f7ab970500645372", "48050fac274f200c382840f1c4a8d60f07d96930"],
               "run/on_pinned_engine": [True, False]}
MUST_BE_EQUAL = ("pinned_engine_tree", "engine_uncommitted_changes", "lab_uncommitted_changes", "sector_classification")


def judge(old: dict, new: dict, log: dict) -> dict:
    """The two files held to the rule."""
    got = part3.compare(old, new)
    differ = {item["path"]: [item["first"], item["second"]] for item in got["differing"]}
    against = {path: values for path, values in differ.items() if values != MUST_DIFFER.get(path)}
    against.update({path: "it was to differ, and does not" for path in MUST_DIFFER if path not in differ})
    commit = [[item["first"], item["second"]] for item in got["stamp"] if not item["equal"]]
    if len(commit) != 1 or commit[0][1] != log["commit"]:
        against["run/repo_commit"] = commit or "it was to differ, and does not"
    against.update({f"run/{name}": "not in both files" for name in MUST_BE_EQUAL if old["run"].get(name) is None or new["run"].get(name) is None})
    if log["exit_code"] != 0:
        against["the run's exit code"] = log["exit_code"]
    return {"leaves": got["leaves"], "equal": got["equal"], "commit": commit, "differ_as_the_rule_says": {p: v for p, v in differ.items() if p not in against},
            "differ_against_the_rule": against, "the_rule_passes": not against}


def main() -> int:
    old, new, log = part3.read(OLD), part3.read(NEW), part3.read(RUN_LOG)
    got = judge(old, new, log)
    results.write_new(OUT, {"rule": __doc__, "ran_at_commit": log["commit"], "exit_code": log["exit_code"], "seconds": log["seconds"], **got,
                            "must_be_equal_and_what_they_hold": {name: [old["run"].get(name), new["run"].get(name)] for name in MUST_BE_EQUAL},
                            "headline_figures": part3.headline(new)}, default=str)
    print(f"{got['leaves']} values, {got['equal']} equal | the commit {got['commit']}")
    print(f"differ as the rule says: {got['differ_as_the_rule_says']}")
    print(f"differ against the rule: {got['differ_against_the_rule'] or 'none'}")
    print(f"the rule {'PASSES' if got['the_rule_passes'] else 'DOES NOT PASS'} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(main())
