"""The 2021-26 baseline measured again after the lab's code changed for the owner's rulings on WS-06's places (23 Dec 2026: "Lab
code changes here, so run the 2021-26 baseline at the end and compare it value by value. No entry is run again."). Written and
committed before it is run.

IT IS PART 3'S OWN RUNNER (phase-1/audit2/part3_rerun.py, unchanged; its rule is its docstring), as Gate 1's run of 22 Dec
was. Two things differ: the results go to this folder's results/, and are named rulings_23_dec_<name>. No call: it runs inside
research.lab.pull.no_network(), on the lab's scratch database. It reads the existing score's returns, and no new feature's.

    (in a fresh worktree at the commit) RESEARCH_DATA_ROOT=<the data folder>
        python <this working copy>/research/workstreams/phase_2/baseline_rulings_rerun.py fixes_to_12_dec_baseline_effect
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != HERE]
sys.path.insert(0, str(HERE.parent / "phase-1" / "audit2"))

import part3_rerun as runner  # noqa: E402  (its import takes its own folder off the module path and puts the worktree first)

from research.lab import pull  # noqa: E402

runner.PREFIX = "rulings_23_dec_"
runner.AUDIT2_RESULTS = HERE / "results"

if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(runner.main(sys.argv[1:]))
