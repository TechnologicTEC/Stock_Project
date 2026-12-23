"""The 2021-26 baseline measured again after the owner's ruling on a figure below zero was built (24 Dec 2026, the last round on the filed
figures): the table, its helper and nothing else of the lab changed. Written and committed before it is run.

It is baseline_points_rerun.py's way, on part 3's own runner (phase-1/audit2/part3_rerun.py), with its results named
filed_24_dec_2_<name>. No call, on the lab's scratch database; the existing score's returns alone, and no new feature's.

    (in a fresh worktree at the commit) RESEARCH_DATA_ROOT=<the data folder>
        python <this working copy>/research/workstreams/phase_2/baseline_below_zero_rerun.py fixes_to_12_dec_baseline_effect
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != HERE]
sys.path.insert(0, str(HERE.parent / "phase-1" / "audit2"))

import part3_rerun as runner  # noqa: E402  (its import takes its own folder off the module path and puts the worktree first)

from research.lab import pull  # noqa: E402

runner.PREFIX = "filed_24_dec_2_"
runner.AUDIT2_RESULTS = HERE / "results"

if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(runner.main(sys.argv[1:]))
