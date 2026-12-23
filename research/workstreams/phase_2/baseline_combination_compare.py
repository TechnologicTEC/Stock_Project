"""The baseline of baseline_combination_rerun.py held against the one before it, value by value. WRITTEN AND COMMITTED BEFORE THE NEW FILE
EXISTS; the rule is not changed after it does. It is the rule of baseline_below_zero_compare.py, on the newest file.

THE RULE. Against results/filed_24_dec_2_fixes_to_12_dec_baseline_effect.json every value is equal, exactly, but for ONE FIELD THAT MAY DIFFER:
  run/repo_commit            the commit it was run at
THESE FOUR NAME THE ENGINE AND ITS PIN, AND MUST BE EQUAL, since neither has moved since that file was made:
  run/engine_tree, run/engine_last_commit, run/pinned_engine_tree, run/on_pinned_engine
A path in one file only is a difference.

    (from this working copy's top) RESEARCH_DATA_ROOT=<the data folder>
        python research/workstreams/phase_2/baseline_combination_compare.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, ".")
sys.path.insert(0, str(HERE.parent / "phase-1" / "audit2"))

import part3_compare as part3  # noqa: E402  (starts on the lab's scratch database)

from research.lab import pull, results  # noqa: E402

OLD = HERE / "results" / f"filed_24_dec_2_{part3.NAME}.json"
NEW = HERE / "results" / f"combination_24_dec_{part3.NAME}.json"
RUN_LOG = HERE / "results" / f"combination_24_dec_runlog_{part3.NAME}.json"
OUT = HERE / "results" / "combination_24_dec_compare.json"
MAY_DIFFER = {"run/repo_commit"}
MUST_BE_EQUAL = ("engine_tree", "engine_last_commit", "pinned_engine_tree", "on_pinned_engine")


def main() -> int:
    old, new, log = part3.read(OLD), part3.read(NEW), part3.read(RUN_LOG)
    got = part3.compare(old, new)
    differ = {item["path"] for item in got["differing"]} | {item["path"] for item in got["stamp"] if not item["equal"]}
    pins = {name: [old["run"].get(name), new["run"].get(name)] for name in MUST_BE_EQUAL}
    passes = differ <= MAY_DIFFER and len(got["stamp"]) == len(part3.STAMP) and all(one == other and one is not None for one, other in pins.values())
    results.write_new(OUT, {"rule": __doc__, "ran_at_commit": log["commit"], "exit_code": log["exit_code"], "seconds": log["seconds"], "leaves": got["leaves"],
                            "equal": got["equal"], "stamp": got["stamp"], "differ": got["differing"], "the_engine_and_its_pin": pins, "the_rule_passes": passes,
                            "headline_figures": part3.headline(new)}, default=str)
    print(f"{got['leaves']} values, {got['equal']} equal; may differ and does: {sorted(differ & MAY_DIFFER)}; differ against the rule: {sorted(differ - MAY_DIFFER)}")
    print(f"the rule {'PASSES' if passes else 'DOES NOT PASS'} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(main())
