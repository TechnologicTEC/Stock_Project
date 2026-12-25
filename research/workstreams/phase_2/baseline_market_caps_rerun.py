"""The 2021-26 baseline measured again after the work on the market caps, 25 and 26 Dec 2026. Written and committed before it is run.

WHAT OF THIS BRANCH CAN REACH IT, said first (the owner, 25 Dec 2026). Looked for in what the baseline's scripts import and open:
  - The new universe table: NO. The baseline scores Phase 0's saved panels, with a market cap made from the engine's own share count (research/lab0/market_cap.py). It opens
    neither universe_<index>.parquet nor feature_tables.json.
  - The new rules for a share count (share_counts, share_classes, deals, market_cap in research/lab): NO. None of the modules it runs on asks them for a count.
  - Under Armour's class A closes (price_pieces.csv, the only price changed): IT IS THE ONE FILE CHANGED THAT THE BASELINE READS, by the lab's price door. The rows that changed cover the
    bars of 8 Apr to 6 Dec 2016. Scores and returns are read from 1 September 2021 on, and momentum looks back about a year, so no figure should move.
  - The words, the reports, the checks and the hook's list of closed workstreams: NO.
  - The engine and its pin have not moved.

It is baseline_faster_hook_rerun.py's way, on part 3's own runner (phase-1/audit2/part3_rerun.py), with its results named market_caps_<name>. No call, on the lab's scratch
database; the existing score's returns alone, and no new feature's.

    (in a fresh worktree at the commit) RESEARCH_DATA_ROOT=<the data folder>
        python <this working copy>/research/workstreams/phase_2/baseline_market_caps_rerun.py fixes_to_12_dec_baseline_effect
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != HERE]
sys.path.insert(0, str(HERE.parent / "phase-1" / "audit2"))

import part3_rerun as runner  # noqa: E402  (its import takes its own folder off the module path and puts the worktree first)

from research.lab import pull  # noqa: E402

runner.PREFIX = "market_caps_"
runner.AUDIT2_RESULTS = HERE / "results"

if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(runner.main(sys.argv[1:]))
