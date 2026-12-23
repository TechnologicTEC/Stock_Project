"""The baseline of baseline_engine_words_rerun.py held against the one before it, value by value. WRITTEN AND COMMITTED BEFORE
THE ENGINE IS CHANGED; the rule is not changed after.

THE RULE. Against results/names_23_dec_fixes_to_12_dec_baseline_effect.json, every value is equal, exactly, but for FOUR
FIELDS, and each of the four MUST differ, since the engine's files changed and the pin has not moved yet:
  run/repo_commit           the commit stamp
  run/engine_tree           the engine's version
  run/engine_last_commit    the last commit that touched it
  run/on_pinned_engine      true before, false now
run/pinned_engine_tree must be EQUAL. A path in one file only is a difference.

If it passes, and results_words_compare.py shows that no code of the engine moved, the pin moves to the new engine_tree, on the
owner's word of 23 Dec 2026.

    (from this working copy's top) RESEARCH_DATA_ROOT=<the data folder>
        python research/workstreams/phase_2/baseline_engine_words_compare.py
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
NEW = HERE / "results" / f"engine_words_23_dec_{part3.NAME}.json"
RUN_LOG = HERE / "results" / f"engine_words_23_dec_runlog_{part3.NAME}.json"
OUT = HERE / "results" / "engine_words_23_dec_compare.json"
MUST_DIFFER = {"run/engine_tree", "run/engine_last_commit", "run/on_pinned_engine"}


def main() -> int:
    got, log = part3.compare(part3.read(OLD), part3.read(NEW)), part3.read(RUN_LOG)
    differ = {item["path"]: [item["first"], item["second"]] for item in got["differing"]}
    stamp = [item for item in got["stamp"] if not item["equal"]]
    passes = set(differ) == MUST_DIFFER and differ["run/on_pinned_engine"] == [True, False] and len(stamp) == len(part3.STAMP)
    results.write_new(OUT, {"rule": __doc__, "ran_at_commit": log["commit"], "exit_code": log["exit_code"], "seconds": log["seconds"],
                            "leaves": got["leaves"], "equal": got["equal"], "stamp": stamp, "differ": differ, "the_rule_passes": passes,
                            "headline_figures": part3.headline(part3.read(NEW))}, default=str)
    print(f"{got['leaves']} values, {got['equal']} equal; stamp {[item['path'] for item in stamp]}; differ {differ}")
    print(part3.headline(part3.read(NEW))["the_two_the_audit_quoted_with_the_returns_too"])
    print(f"the rule {'PASSES' if passes else 'DOES NOT PASS'} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(main())
