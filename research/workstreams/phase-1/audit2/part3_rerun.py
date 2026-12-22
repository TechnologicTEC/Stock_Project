"""The delta check, part 3: the 2021-26 baseline measured again from its
committed script, as the Phase 1 audit did. This is THE AUDIT'S RUNNER
(research/workstreams/phase-1/audit/part3_rerun.py), its rule kept, with its
own folder (audit2/) as the place results go. Written and committed before it
is run.

THE RULE (the audit's, word for word where it applies).
- The current folder is a separate, clean git worktree of this repository at
  the commit the re-run is made from (the lead names it). Every import comes
  from that folder: the folder and its research/workstreams/phase-1 go first
  on the module path, and this file's own folder is taken off it. The script
  named is that folder's research/workstreams/phase-1/<name>.py.
- The worktree must have no change to a tracked file, or nothing runs.
- research.lab.results.write_new is replaced, for this process only, by one
  that sends every result to THIS FILE's folder's results/ (audit2's), under
  the name part3_<the name the script gave>. It still refuses to write over a
  file. research.lab.harness.write (a harness report: .json and .md) is sent
  to the same folder with the same prefix. Nothing is written anywhere else
  by this runner.
- The script is run as __main__ (runpy), its arguments passed through, inside
  research.lab.pull.no_network(): no call can leave the computer.
- The scratch database is the lab's (guard.use_scratch), as in every script.
- What was run, from which commit, when (NZ time), for how long, its exit
  code and the files it wrote are written to results/part3_runlog_<name>.json
  through the same refusing door.

WHAT DIFFERS FROM THE AUDIT'S RUNNER.
- Results go to audit2/results/, not audit/results/.
- It runs ONE script and refuses any other name: the delta check's part 3
  re-runs fixes_to_12_dec_baseline_effect.py only (ONLY below).
- The run log gives the time taken in seconds (the audit's gave minutes), and
  keeps the lines the script printed ("printed"), so that a count the script
  prints but does not save (the check's number of values) is on file.

No folder on this computer is named here: audit2's folder is found from this
file's own place, the worktree from the current folder.

    (in the worktree at the commit) RESEARCH_DATA_ROOT=<the data folder>
        python <this working copy>/research/workstreams/phase-1/audit2/part3_rerun.py fixes_to_12_dec_baseline_effect
"""
from __future__ import annotations

import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

AUDIT2 = Path(__file__).resolve().parent
AUDIT2_RESULTS = AUDIT2 / "results"
PREFIX = "part3_"
ONLY = ("fixes_to_12_dec_baseline_effect",)
NZ = ZoneInfo("Pacific/Auckland")

WORKTREE = Path.cwd().resolve()
SCRIPTS = WORKTREE / "research" / "workstreams" / "phase-1"

# Every import from the worktree at the commit, none from this working copy.
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != AUDIT2]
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


class Kept:
    """sys.stdout as it was, with every line printed kept for the run log."""

    def __init__(self, inner):
        self.inner, self.text = inner, []

    def write(self, text):
        self.text.append(text)
        return self.inner.write(text)

    def flush(self):
        return self.inner.flush()

    def __getattr__(self, name):
        return getattr(self.inner, name)

    def lines(self) -> list[str]:
        return [line for line in "".join(self.text).splitlines() if line.strip()]


def to_audit2(path, data, *, default=None) -> Path:
    """results.write_new, with the file sent to audit2's results folder under part3_<its name>.
    A path already in that folder is kept as it is (harness.write below hands one over)."""
    path = Path(path)
    target = path if path.resolve().parent == AUDIT2_RESULTS.resolve() else AUDIT2_RESULTS / f"{PREFIX}{path.name}"
    done = _write_new(target, data, default=default)
    WRITTEN.append(f"{done.name} (the script asked for {path.name})")
    print(f"[part3] wrote {done.name} in audit2's results folder (the script asked for {path.name})", flush=True)
    return done


def report_to_audit2(report: dict, folder, name: str):
    """harness.write, with the report sent to audit2's results folder under part3_<its name>."""
    json_path, md_path = _harness_write(report, AUDIT2_RESULTS, f"{PREFIX}{name}")
    WRITTEN.append(f"{md_path.name} (the script asked for {name}.md in {Path(folder).name})")
    return json_path, md_path


def main(argv: list[str]) -> int:
    if not argv:
        print(f"name the script to run: {ONLY[0]}")
        return 2
    name = argv[0][:-3] if argv[0].endswith(".py") else argv[0]
    if name not in ONLY:
        print(f"{name} is not the script this runner re-runs ({', '.join(ONLY)}). Nothing was run.")
        return 2
    script = SCRIPTS / f"{name}.py"
    if not script.is_file():
        print(f"{script.name} is not in the worktree's research/workstreams/phase-1. Nothing was run.")
        return 2
    if WORKTREE == AUDIT2.parents[3]:
        print("The current folder is this working copy, not a separate worktree at the commit. Nothing was run.")
        return 2
    changed = git("status", "--porcelain", "--untracked-files=no")
    if changed:
        print(f"The worktree has changes to tracked files; nothing was run:\n{changed}")
        return 2
    commit = git("rev-parse", "HEAD")

    results.write_new = to_audit2
    harness.write = report_to_audit2
    started, began = datetime.now(NZ), time.time()
    print(f"[part3] {name}.py at {commit[:7]}, started {started:%Y-%m-%d %H:%M:%S} NZ", flush=True)
    sys.argv = [str(script), *argv[1:]]
    kept = Kept(sys.stdout)
    sys.stdout = kept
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
        sys.stdout = kept.inner
        results.write_new = _write_new
        harness.write = _harness_write
    finished = datetime.now(NZ)
    log = {"script": f"research/workstreams/phase-1/{name}.py", "arguments": argv[1:], "commit": commit,
           "started_nz": f"{started:%Y-%m-%d %H:%M:%S}", "finished_nz": f"{finished:%Y-%m-%d %H:%M:%S}",
           "seconds": round(time.time() - began, 1), "exit_code": code, "error": error, "files_written": WRITTEN,
           "printed": kept.lines(), "scratch_database_still_the_lab_s": True}
    guard.assert_scratch(paths.scratch_db())
    _write_new(AUDIT2_RESULTS / f"{PREFIX}runlog_{name}.json", log, default=str)
    print(f"[part3] {name}.py finished {finished:%H:%M:%S} NZ, {log['seconds']} s, exit code {code}, wrote {len(WRITTEN)} file(s)", flush=True)
    return code if isinstance(code, int) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
