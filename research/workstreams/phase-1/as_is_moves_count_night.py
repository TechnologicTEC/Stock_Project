"""WHAT MOVES when seven more spin-off rows take the engine's factor: a count
FROM DAYS ALONE, made before any row of the table of fixes is changed. (the owner,
8 Dec 2026, that night: "Move CUZ, XRX, AIV, DELL and PKY to the engine's
factor ... Wherever terms and a close are cited and checked, the engine's
factor is used, whatever the gap"; and "Dow and Brighthouse use the listed
day's close".) Written and committed before it is run.

THE ROWS THAT MOVE, 7, each from "as is" to "spin-off factor": CUZ 7 Oct 2016
(New Parkway) and DELL 2 Nov 2021 (VMware), their factors in
results/spin_off_closes_by_rule.json; XRX 3 Jan 2017 (Conduent) and AIV 15
Dec 2020 (Apartment Income REIT), in results/spin_off_as_is_first_closes
.json; MET 7 Aug 2017 (Brighthouse), DD and DWDP 2 Apr 2019 (Dow), in
results/spin_off_closes_by_changed_rule.json. Each must be in the table in
the state named and must have the engine's factor in the file named, or STOP.

THE COUNT is as_is_moves_count.py's own, by its own functions (this script
runs that one's `main` on these rows): member months whose hold of 21, 63,
126 or 252 trading days contains the day, and member months whose
twelve-month momentum looks back over it, each split at 1 September 2021.

No price is read and no return. No call: the whole run is inside
research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/as_is_moves_count_night.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from research.lab import pull  # noqa: E402

import as_is_moves_count as count  # noqa: E402  (starts on the scratch database; its MOVES and OUT are set below)

HERE = Path(__file__).resolve().parent
CHANGED_RULE = HERE / "results" / "spin_off_closes_by_changed_rule.json"

count.OUT = HERE / "results" / "as_is_moves_count_night.json"
count.MOVES = (
    ("CUZ", "2016-10-07", "as is", count.BY_RULE), ("XRX", "2017-01-03", "as is", count.AS_IS), ("MET", "2017-08-07", "as is", CHANGED_RULE),
    ("DD", "2019-04-02", "as is", CHANGED_RULE), ("DWDP", "2019-04-02", "as is", CHANGED_RULE), ("AIV", "2020-12-15", "as is", count.AS_IS),
    ("DELL", "2021-11-02", "as is", count.BY_RULE),
)
count.FACTOR_FILES = (count.AS_IS, count.BY_RULE, CHANGED_RULE)


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(count.main())
