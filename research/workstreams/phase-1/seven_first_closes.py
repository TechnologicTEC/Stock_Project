"""The first closes of the three NEW LISTINGS among the 7 spin-offs read
further on 11 Dec 2026 (Loyalty Ventures, Constellation Energy, Veralto), the
engine's factor from each, and its comparison with the step the fully
adjusted series carries. (the owner, 12 Dec 2026: "The nine Alpaca calls: go. Dry
runs with their counts first.") Written and committed before it is run. THE
CALLS ARE COUNTED BY --dry-run AND WRITTEN DOWN BEFORE ANY IS MADE.

THE EVENTS are the rows of spin_off_terms_seven_new.csv: the three events
whose rate and symbol are each cited from a saved filing with its sentence,
read as a new listing, with SEC's dated lists carrying the symbol under a
name that agrees (seven_spin_offs_terms.py, results/seven_spin_offs_terms
.json). If the table's rows are not the three named below, STOP.
  BFH  8 November 2021   Loyalty Ventures (LYLT), one share for every two and a half
  EXC  2 February 2022   Constellation Energy (CEG), one for every three
  DHR  2 October 2023    Veralto (VLTO), one for every three

EVERYTHING ELSE IS spin_off_no_list_first_closes.py's own main(), run on
this table and a pull folder of its own (the function that fetched Varex and
DT Midstream on 10 Dec and the 15 first closes on 11 Dec, so the dry run
counts with the function that fetches): what is asked of Alpaca (bars as
traded, read only, 30 days before the day to 7 days after, asked as of 7
days after; one call an answer; every one of these days is from 2021, so
SEC's dated ticker lists stand in the second answer's place and ONE answer
an event is asked: 3 CALLS); the check (research.lab.spin_off_rules
.a_new_listing); the engine's own factor (research.lab.split_lists
.spin_off_factor: parent's close over parent's close plus rate times the new
company's close, closes as traded on the day); the series' own step beside
it; and THE GAP DECIDES NOTHING (the owner, 8 Dec: "Wherever terms and a close
are cited and checked, the engine's factor is used, whatever the gap").

NOTHING IS APPLIED TO ANY SERIES and no table is changed here. Closes on
single days. No return, no score.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/seven_first_closes.py --dry-run
    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/seven_first_closes.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import spin_off_no_list_first_closes as base  # noqa: E402  (a dry run starts on the scratch database and reads no key; a run starts as a pull)

HERE = Path(__file__).resolve().parent
base.TERMS = HERE / "spin_off_terms_seven_new.csv"
base.OUT = HERE / "results" / "seven_first_closes.json"
base.PULL = "phase1_spin_off_closes_seven_new"
base.WHAT_FOR = ("the first closes of the companies handed out in 3 spin-offs of 2021-26 read further on 11 Dec 2026 (the owner, 12 Dec 2026), by "
                 "research/workstreams/phase-1/seven_first_closes.py")
base.EXPECTED = (("BFH", "2021-11-08", "LYLT"), ("EXC", "2022-02-02", "CEG"), ("DHR", "2023-10-02", "VLTO"))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(base.main())
