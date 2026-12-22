"""The audit's part 2, job C (13 Dec 2026): run the price door's level check
again, exactly as committed, without touching its saved result, and say
whether it reads the same.

THE RULE, written before it is run.

- research/workstreams/phase-1/price_door_level_check.py is run as it is
  committed (runpy, as "__main__"), in this one process, inside
  pull.no_network(): it reads stored price files and the committed tables, and
  makes no call. If it tried one, the run stops with an error.
- For this process only, research.lab.results.write_new is replaced by one
  that accepts ONE path, the check's own results/price_door_level_check.json,
  and writes what it is given to audit/results/part2_price_door_level_check.json
  through the original write_new, which refuses to write over a file. Any
  other path is refused with an error and nothing is written. The saved
  result is not opened for writing, moved or renamed.
- Then the new result is compared with the saved one, field by field, the
  "run" block (the commit and engine stamp) apart: the pass line, the failed
  rows, the counts by kind, and every row of every section. What differs is
  written to audit/results/part2_level_check_compare.json, also through the
  refusing door. Nothing is judged beyond "the same" or "differs".

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit/part2_level_check_rerun.py
"""
from __future__ import annotations

import json
import runpy
import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
CHECK = HERE.parent / "price_door_level_check.py"
SAVED = HERE.parent / "results" / "price_door_level_check.json"
NEW = HERE / "results" / "part2_price_door_level_check.json"
COMPARE = HERE / "results" / "part2_level_check_compare.json"


def differences(saved, new, where="") -> list[str]:
    """Every place where two JSON values differ, as a path; the top-level "run" block is left out."""
    if isinstance(saved, dict) and isinstance(new, dict):
        out = []
        for key in sorted(set(saved) | set(new)):
            if where == "" and key == "run":
                continue
            if key not in saved or key not in new:
                out.append(f"{where}/{key}: only in the {'new' if key in new else 'saved'} result")
            else:
                out += differences(saved[key], new[key], f"{where}/{key}")
        return out
    if isinstance(saved, list) and isinstance(new, list):
        out = [] if len(saved) == len(new) else [f"{where}: {len(saved)} items saved, {len(new)} new"]
        for i, (a, b) in enumerate(zip(saved, new)):
            out += differences(a, b, f"{where}[{i}]")
        return out
    return [] if saved == new else [f"{where}: saved {saved!r}, new {new!r}"]


def main() -> int:
    guard.use_scratch(paths.scratch_db())
    original = results.write_new

    def redirected(path, data, *, default=None):
        if Path(path).resolve() != SAVED.resolve():
            raise RuntimeError(f"the audit's runner refuses a write to {path}: only the check's own result is redirected")
        return original(NEW, data, default=default)

    results.write_new = redirected
    try:
        try:
            runpy.run_path(str(CHECK), run_name="__main__")
        except SystemExit as stop:
            print(f"the check exited with {stop.code}")
    finally:
        results.write_new = original
    guard.assert_scratch(paths.scratch_db())

    saved = json.loads(SAVED.read_text(encoding="utf-8"))
    new = json.loads(NEW.read_text(encoding="utf-8"))
    found = differences(saved, new)
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, written before it was run",
           "saved": "research/workstreams/phase-1/results/price_door_level_check.json",
           "saved_ran_at_commit": saved["run"].get("repo_commit"),
           "new": "research/workstreams/phase-1/audit/results/part2_price_door_level_check.json",
           "saved_passes": saved.get("passes"), "new_passes": new.get("passes"),
           "differences_outside_the_run_block": len(found), "the_differences": found[:200]}
    results.write_new(COMPARE, out)
    print(f"saved passes {saved.get('passes')} (ran at {saved['run'].get('repo_commit', '')[:7]}); new passes {new.get('passes')}; "
          f"{len(found)} differences outside the run block | wrote {COMPARE.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
