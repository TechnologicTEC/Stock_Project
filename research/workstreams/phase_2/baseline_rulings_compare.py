"""The baseline of baseline_rulings_rerun.py held against the two earlier files, value by value. WRITTEN AND COMMITTED BEFORE
THE NEW FILE EXISTS; the rule is not changed after it does.

THE RULE is Gate 1's (the owner, 22 Dec 2026: "compared value by value with the saved one. Only the commit stamp, and fields the
code has added since, may differ. Name each one."), by its own judge() (phase-1/audit2/gate1_baseline_compare.py):

  against Gate 1's run of 22 Dec (audit2/results/gate1_...)   the same engine, so the rule as it stands: only run/repo_commit
                                                              and added fields may differ
  against the saved file (phase-1/results/...)                 the same, and the three fields that name the engine's version,
                                                              which the owner accepted on 22 Dec ("they name the engine's version,
                                                              and no result moved"): KNOWN_BEFORE there

Every value is compared exactly, leaf by leaf. The rule passes only if it passes against both.

    (from this working copy's top) RESEARCH_DATA_ROOT=<the data folder>
        python research/workstreams/phase_2/baseline_rulings_compare.py
"""
# BESIDE THE RULE, NOT PART OF IT (added after the run). It did not pass as written: run/pinned_engine_tree and
# run/on_pinned_engine differ. The owner, 23 Dec 2026: "The baseline is accepted: no figure moved, and the two fields name the
# engine pin I had moved. The rule stays as written, with this beside it. The next one names the pin's fields."
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, ".")
sys.path.insert(0, str(HERE.parent / "phase-1" / "audit2"))

import gate1_baseline_compare as gate1  # noqa: E402  (starts on the lab's scratch database)

from research.lab import pull, results  # noqa: E402

part3 = gate1.part3
NEW = HERE / "results" / f"rulings_23_dec_{part3.NAME}.json"
RUN_LOG = HERE / "results" / f"rulings_23_dec_runlog_{part3.NAME}.json"
OUT = HERE / "results" / "rulings_23_dec_compare.json"
AGAINST = {"gate_1s_run_of_22_dec": gate1.NEW, "the_saved_file": part3.FILES["saved"]}


def main() -> int:
    new, log = part3.read(NEW), part3.read(RUN_LOG)
    found = {name: gate1.judge(part3.read(path), new) for name, path in AGAINST.items()}
    passes = {"gate_1s_run_of_22_dec": found["gate_1s_run_of_22_dec"]["the_rule_passes"],
              "the_saved_file": not found["the_saved_file"]["differ_not_known_before_the_run"] and len(found["the_saved_file"]["the_commit_stamp"]) == 1}
    out = {"rule": __doc__, "ran_at_commit": log["commit"], "exit_code": log["exit_code"], "seconds": log["seconds"], "passes": passes,
           "against": found, "headline_figures": {**{name: part3.headline(part3.read(path)) for name, path in AGAINST.items()},
                                                  "new": part3.headline(new)}}
    results.write_new(OUT, out, default=str)
    for name, got in found.items():
        print(f"{name}: {got['leaves']} values, {got['equal']} equal; stamp {[item['path'] for item in got['the_commit_stamp']]}; added since "
              f"{[item['path'] for item in got['added_since']]}; differ {[item['path'] for item in got['differ']]}: "
              f"{'PASSES' if passes[name] else 'DOES NOT PASS'}")
    for name, head in out["headline_figures"].items():
        print(f"   {name}: {head['the_two_the_audit_quoted_with_the_returns_too']}")
    print(f"the rule {'PASSES' if all(passes.values()) else 'DOES NOT PASS'} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(main())
