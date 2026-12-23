"""Gate 1, run 1: the 2021-26 baseline on the code as it stands before the squash (the owner, 22 Dec 2026: "The 2021-26
baseline, as the delta check's part 3 ran it, into a new result file"). Written and committed before it is run.

IT IS PART 3'S OWN RUNNER (part3_rerun.py, unchanged), with one thing different: its results are named gate1_<name>,
beside part 3's in audit2/results/. Its rule is that script's docstring. No call: part 3's main() runs the script inside
research.lab.pull.no_network(), on the lab's scratch database.

    (in a fresh worktree at the commit) RESEARCH_DATA_ROOT=<the data folder>
        python <this working copy>/research/workstreams/phase-1/audit2/gate1_baseline_rerun.py fixes_to_12_dec_baseline_effect
"""
from __future__ import annotations

import sys

import part3_rerun as runner                # its import takes this folder off the module path and puts the worktree first

from research.lab import pull  # noqa: E402

runner.PREFIX = "gate1_"

if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(runner.main(sys.argv[1:]))
