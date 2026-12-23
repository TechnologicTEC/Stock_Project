"""The baseline of baseline_names_rerun.py held against the one accepted earlier the same day, value by value. WRITTEN AND
COMMITTED BEFORE THE NEW FILE EXISTS; the rule is not changed after it does.

THE RULE. Against results/rulings_23_dec_fixes_to_12_dec_baseline_effect.json, every value is equal, exactly, but for
  run/repo_commit                                   the commit stamp
  text that holds the owner's name in the old file  equal once the name reads "the owner"; each is counted
THE PIN'S FIELDS (run/pinned_engine_tree, run/on_pinned_engine) and the engine's (run/engine_tree, run/engine_last_commit)
must be EQUAL: neither the engine nor its pin has moved between the two runs. A path in one file only is a difference.

    (from this working copy's top) RESEARCH_DATA_ROOT=<the data folder>
        python research/workstreams/phase_2/baseline_names_compare.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, ".")
sys.path.insert(0, str(HERE.parent / "phase-1" / "audit2"))

import part3_compare as part3  # noqa: E402  (starts on the lab's scratch database)

from research.lab import pull, results  # noqa: E402

OLD = HERE / "results" / f"rulings_23_dec_{part3.NAME}.json"
NEW = HERE / "results" / f"names_23_dec_{part3.NAME}.json"
RUN_LOG = HERE / "results" / f"names_23_dec_runlog_{part3.NAME}.json"
OUT = HERE / "results" / "names_23_dec_compare.json"


def only_the_name(old, new) -> bool:
    """Whether two texts are the same once one word of the old, wherever it stands, reads "the owner"."""
    if not (isinstance(old, str) and isinstance(new, str)) or not re.search("the owner", new, re.I):
        return False
    parts = [re.escape(part) for part in re.split("the owner", new, flags=re.I)]
    found = re.fullmatch(r"(\w+)".join(parts), old, re.S)
    return bool(found) and len({word.lower() for word in found.groups()}) == 1


def main() -> int:
    got, log = part3.compare(part3.read(OLD), part3.read(NEW)), part3.read(RUN_LOG)
    named = [item["path"] for item in got["differing"] if only_the_name(item["first"], item["second"])]
    differ = [item for item in got["differing"] if item["path"] not in named]
    passes = not differ and len(got["stamp"]) == len(part3.STAMP)
    results.write_new(OUT, {"rule": __doc__, "ran_at_commit": log["commit"], "exit_code": log["exit_code"], "seconds": log["seconds"],
                            "leaves": got["leaves"], "equal": got["equal"], "stamp": got["stamp"], "texts_that_differ_by_the_name_alone": named,
                            "differ": differ, "the_rule_passes": passes, "headline_figures": part3.headline(part3.read(NEW))}, default=str)
    print(f"{got['leaves']} values, {got['equal']} equal; stamp {[item['path'] for item in got['stamp']]}; by the name alone {len(named)}; "
          f"differ {[item['path'] for item in differ]}")
    print(part3.headline(part3.read(NEW))["the_two_the_audit_quoted_with_the_returns_too"])
    print(f"the rule {'PASSES' if passes else 'DOES NOT PASS'} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(main())
