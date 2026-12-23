"""The baseline of baseline_filed_rerun.py held against the last accepted one, value by value. WRITTEN AND COMMITTED BEFORE THE NEW
FILE EXISTS; the rule is not changed after it does.

THE RULE. Against results/names_23_dec_fixes_to_12_dec_baseline_effect.json every value is equal, exactly, but for run/repo_commit, the
commit stamp. The pin's fields and the engine's must be EQUAL. A path in one file only is a difference.

    (from this working copy's top) RESEARCH_DATA_ROOT=<the data folder>
        python research/workstreams/phase_2/baseline_filed_compare.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, ".")
sys.path.insert(0, str(HERE.parent / "phase-1" / "audit2"))

import part3_compare as part3  # noqa: E402  (starts on the lab's scratch database)

from research.lab import pull, results  # noqa: E402

OLD = HERE / "results" / f"names_23_dec_{part3.NAME}.json"
NEW = HERE / "results" / f"filed_23_dec_{part3.NAME}.json"
RUN_LOG = HERE / "results" / f"filed_23_dec_runlog_{part3.NAME}.json"
OUT = HERE / "results" / "filed_23_dec_compare.json"


def main() -> int:
    got, log = part3.compare(part3.read(OLD), part3.read(NEW)), part3.read(RUN_LOG)
    passes = not got["differing"] and len(got["stamp"]) == len(part3.STAMP)
    results.write_new(OUT, {"rule": __doc__, "ran_at_commit": log["commit"], "exit_code": log["exit_code"], "seconds": log["seconds"],
                            "leaves": got["leaves"], "equal": got["equal"], "stamp": got["stamp"], "differ": got["differing"], "the_rule_passes": passes,
                            "headline_figures": part3.headline(part3.read(NEW))}, default=str)
    print(f"{got['leaves']} values, {got['equal']} equal; stamp {[item['path'] for item in got['stamp']]}; differ {[item['path'] for item in got['differing']]}")
    print(f"the rule {'PASSES' if passes else 'DOES NOT PASS'} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(main())
