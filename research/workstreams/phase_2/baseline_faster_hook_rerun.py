"""The 2021-26 baseline measured again after the lab's code changes of 25 Dec 2026: how the registry check reads a merge that is not finished
(research/lab/registry.py), and a red team's result files in the hook's short set (research/lab/hook_set.py). Nothing of the engine, the prices, the
tables, the controls or the score changed, so nothing in the baseline should. Written and committed before it is run.

It is baseline_review_rerun.py's way, on part 3's own runner (phase-1/audit2/part3_rerun.py), with its results named faster_hook_<name>. No
call, on the lab's scratch database; the existing score's returns alone, and no new feature's.

    (in a fresh worktree at the commit) RESEARCH_DATA_ROOT=<the data folder>
        python <this working copy>/research/workstreams/phase_2/baseline_faster_hook_rerun.py fixes_to_12_dec_baseline_effect
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != HERE]
sys.path.insert(0, str(HERE.parent / "phase-1" / "audit2"))

import part3_rerun as runner  # noqa: E402  (its import takes its own folder off the module path and puts the worktree first)

from research.lab import pull  # noqa: E402

runner.PREFIX = "faster_hook_"
runner.AUDIT2_RESULTS = HERE / "results"

if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(runner.main(sys.argv[1:]))
