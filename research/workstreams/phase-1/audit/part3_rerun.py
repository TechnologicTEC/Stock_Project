"""Phase 1 audit, part 3 (reproducibility): run ONE committed Phase 1 script
again, as it stood at an earlier commit, without writing over any saved
result. Written before any script is run through it.

THE RULE.
- The current folder is a separate, clean git worktree of this repository at
  the commit the re-run is made from (the audit uses 00f73d9). Every import
  comes from that folder: the folder and its research/workstreams/phase-1 go
  first on the module path, and this file's own folder is taken off it. The
  script named is that folder's research/workstreams/phase-1/<name>.py.
- The worktree must have no change to a tracked file, or nothing runs.
- research.lab.results.write_new is replaced, for this process only, by one
  that sends every result to THIS FILE's folder's results/ (the audit's), under
  the name part3_<the name the script gave>. It still refuses to write over
  a file. research.lab.harness.write (a harness report: .json and .md) is
  sent to the same folder with the same prefix. Nothing is written anywhere
  else by this runner.
- The script is run as __main__ (runpy), its arguments passed through, inside
  research.lab.pull.no_network(): no call can leave the computer.
- The scratch database is the lab's (guard.use_scratch), as in every script.
- What was run, from which commit, when (NZ time), for how long, its exit
  code and the files it wrote are written to results/part3_runlog_<name>.json
  through the same refusing door.

No folder on this computer is named here: the audit's folder is found from
this file's own place, the worktree from the current folder.

    (in the worktree at the commit) RESEARCH_DATA_ROOT=<the data folder>
        python <this working copy>/research/workstreams/phase-1/audit/part3_rerun.py <script name> [its arguments]
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

AUDIT = Path(__file__).resolve().parent
AUDIT_RESULTS = AUDIT / "results"
PREFIX = "part3_"
NZ = ZoneInfo("Pacific/Auckland")

WORKTREE = Path.cwd().resolve()
SCRIPTS = WORKTREE / "research" / "workstreams" / "phase-1"

# Every import from the worktree at the commit, none from this working copy.
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != AUDIT]
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, ".")

from research.lab import paths, pull, results  # noqa: E402  (importing the lab puts the price-source guard in place)
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import runpy  # noqa: E402

from research.lab import harness  # noqa: E402


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=WORKTREE, capture_output=True, text=True, check=True).stdout.strip()


WRITTEN: list[str] = []
_write_new = results.write_new
_harness_write = harness.write


def to_the_audit(path, data, *, default=None) -> Path:
    """results.write_new, with the file sent to the audit's results folder under part3_<its name>.
    A path already in that folder is kept as it is (harness.write below hands one over)."""
    path = Path(path)
    target = path if path.resolve().parent == AUDIT_RESULTS.resolve() else AUDIT_RESULTS / f"{PREFIX}{path.name}"
    done = _write_new(target, data, default=default)
    WRITTEN.append(f"{done.name} (the script asked for {path.name})")
    print(f"[part3] wrote {done.name} in the audit's results folder (the script asked for {path.name})", flush=True)
    return done


def report_to_the_audit(report: dict, folder, name: str):
    """harness.write, with the report sent to the audit's results folder under part3_<its name>."""
    json_path, md_path = _harness_write(report, AUDIT_RESULTS, f"{PREFIX}{name}")
    WRITTEN.append(f"{md_path.name} (the script asked for {name}.md in {Path(folder).name})")
    return json_path, md_path


def main(argv: list[str]) -> int:
    if not argv:
        print("name the script to run (its file name under research/workstreams/phase-1, with or without .py)")
        return 2
    name = argv[0][:-3] if argv[0].endswith(".py") else argv[0]
    script = SCRIPTS / f"{name}.py"
    if not script.is_file():
        print(f"{script.name} is not in the worktree's research/workstreams/phase-1. Nothing was run.")
        return 2
    if WORKTREE == AUDIT.parents[3]:
        print("The current folder is this working copy, not a separate worktree at the commit. Nothing was run.")
        return 2
    changed = git("status", "--porcelain", "--untracked-files=no")
    if changed:
        print(f"The worktree has changes to tracked files; nothing was run:\n{changed}")
        return 2
    commit = git("rev-parse", "HEAD")

    results.write_new = to_the_audit
    harness.write = report_to_the_audit
    started, began = datetime.now(NZ), time.time()
    print(f"[part3] {name}.py at {commit[:7]}, started {started:%Y-%m-%d %H:%M:%S} NZ", flush=True)
    sys.argv = [str(script), *argv[1:]]
    code: object = 0
    error = None
    try:
        with pull.no_network():                  # no call can leave the computer
            runpy.run_path(str(script), run_name="__main__")
    except SystemExit as stop:
        code = stop.code if stop.code is not None else 0
    except Exception as exc:  # noqa: BLE001 - written down in the run log, never swallowed
        code, error = 1, f"{type(exc).__name__}: {exc}"
        print(f"[part3] {name}.py stopped with {error}", flush=True)
    finally:
        results.write_new = _write_new
        harness.write = _harness_write
    finished = datetime.now(NZ)
    log = {"script": f"research/workstreams/phase-1/{name}.py", "arguments": argv[1:], "commit": commit,
           "started_nz": f"{started:%Y-%m-%d %H:%M:%S}", "finished_nz": f"{finished:%Y-%m-%d %H:%M:%S}",
           "minutes": round((time.time() - began) / 60, 2), "exit_code": code, "error": error, "files_written": WRITTEN,
           "scratch_database_still_the_lab_s": True}
    guard.assert_scratch(paths.scratch_db())
    _write_new(AUDIT_RESULTS / f"{PREFIX}runlog_{name}.json", log, default=str)
    print(f"[part3] {name}.py finished {finished:%H:%M:%S} NZ, {log['minutes']} min, exit code {code}, wrote {len(WRITTEN)} file(s)", flush=True)
    return code if isinstance(code, int) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
