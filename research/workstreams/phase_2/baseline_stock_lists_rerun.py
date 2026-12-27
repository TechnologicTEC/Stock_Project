"""The 2021-26 baseline measured again on the engine of main after pull request 15, with the lab's own copy of the stock lists. Written and committed before it is run.

WHAT OF THIS BRANCH CAN REACH IT, said first (engine_change_reach_28_dec*.json holds the search):
  - The engine's bot code (executor.cushion_for, risk.least_cash_to_leave, risk.MIN_CASH_LEFT), the only code changed: NO. Nothing in research/lab leads to it.
    research/lab0/bot_sim.py calls it, and the baseline does not import that file.
  - The site's new stock lists (engine/data/sp500.txt, sp400.txt): NO. The baseline scores Phase 0's saved panels and asks for no list of today's members.
  - The lab's own copy of the lists, and the sector rule that reads it (stock_lists.py, profiles.py): by import only. The baseline calls neither.
  - The pin has not moved yet, so the run says it is off it.
So no figure should move. The comparison (baseline_stock_lists_compare.py) names the only fields that may.

It is baseline_market_caps_rerun.py's way, on part 3's own runner (phase-1/audit2/part3_rerun.py), with its results named stock_lists_<name>. No call, on the lab's scratch
database; the existing score's returns alone, and no new feature's.

    (in a fresh worktree at the commit) RESEARCH_DATA_ROOT=<the data folder>
        python <this working copy>/research/workstreams/phase_2/baseline_stock_lists_rerun.py fixes_to_12_dec_baseline_effect
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != HERE]
sys.path.insert(0, str(HERE.parent / "phase-1" / "audit2"))

import part3_rerun as runner  # noqa: E402  (its import takes its own folder off the module path and puts the worktree first)

from research.lab import pull  # noqa: E402

runner.PREFIX = "stock_lists_"
runner.AUDIT2_RESULTS = HERE / "results"

if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(runner.main(sys.argv[1:]))
