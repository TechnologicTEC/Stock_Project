"""(b) The first closes of the companies handed out in 15 of the 22 spin-offs
of 2021-26, the engine's factor from each, and its comparison with the step
the fully adjusted series carries. (the owner, 10 Dec 2026: "(b) the 22 spin-offs
of 2021-26 against the engine's factor (dry run with the call count first,
for my go)".) Written and committed before it is run. THE CALLS ARE COUNTED
BY --dry-run AND SHOWN TO HIM; NONE IS MADE BEFORE HIS GO.

THE EVENTS are the rows of spin_off_terms_big_steps.csv: the 15 events whose
rate and symbol are each cited from a saved filing with its sentence, read
as a new listing, with SEC's dated lists carrying the symbol under a name
that agrees (big_steps_terms.py, results/big_steps_terms.json). The other 7
of the 22 have no row and nothing is asked for them: what each lacks is in
that result. If the table's rows are not the 15 named below, STOP.

EVERYTHING ELSE IS spin_off_no_list_first_closes.py's own main(), run on
this table and a pull folder of its own (the same function that fetched
Varex and DT Midstream on 10 Dec, so the dry run counts with the function
that fetches): what is asked of Alpaca (bars as traded, read only, 30 days
before the day to 7 days after, asked as of 7 days after; one call an
answer; every one of these days is from 2021, so SEC's dated ticker lists
stand in the second answer's place and ONE answer an event is asked); the
check (research.lab.spin_off_rules.a_new_listing); the engine's own factor
(research.lab.split_lists.spin_off_factor: parent's close over parent's
close plus rate times the new company's close, closes as traded on the
day); the series' own step beside it; and THE GAP DECIDES NOTHING (the owner, 8
Dec: "Wherever terms and a close are cited and checked, the engine's factor
is used, whatever the gap").

NOTHING IS APPLIED TO ANY SERIES and no table is changed here. Closes on
single days. No return, no score.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/big_steps_first_closes.py --dry-run
    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/big_steps_first_closes.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import spin_off_no_list_first_closes as base  # noqa: E402  (a dry run starts on the scratch database and reads no key; a run starts as a pull)

HERE = Path(__file__).resolve().parent
base.TERMS = HERE / "spin_off_terms_big_steps.csv"
base.OUT = HERE / "results" / "big_steps_first_closes.json"
base.PULL = "phase1_spin_off_closes_big_steps"
base.WHAT_FOR = ("the first closes of the companies handed out in 15 spin-offs of 2021-26 (the owner, 10 and 11 Dec 2026), by "
                 "research/workstreams/phase-1/big_steps_first_closes.py")
base.EXPECTED = (("EHC", "2022-07-01", "EHAB"), ("XPO", "2022-11-01", "RXO"), ("GE", "2023-01-04", "GEHC"), ("LH", "2023-07-03", "FTRE"),
                 ("BWA", "2023-07-05", "PHIN"), ("ARMK", "2023-10-02", "VSTS"), ("WOR", "2023-12-01", "WS"), ("MMM", "2024-04-01", "SOLV"),
                 ("GE", "2024-04-02", "GEV"), ("J", "2024-09-30", "AMTM"), ("WDC", "2025-02-24", "SNDK"), ("FTV", "2025-06-30", "RAL"),
                 ("FDX", "2026-06-01", "FDXF"), ("MIDD", "2026-07-07", "MFP"), ("CTVA", "2026-10-01", "VYLR"))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(base.main())
