"""One run of one of the 12 entries registered together on 23 Dec 2026 (registry ws_06.yaml): ONE ENTRY AND ONE INDEX A RUN, once
each, in the order of ENTRIES, the S&P 500 before the S&P 400. Written and committed before any of them is run. The
evaluate-factor skill's steps 5 and 6: its lines, nothing passed by hand, on the lab's scratch database, with no call.
evaluate writes the run's record and its report itself (step 7), and refuses a second run. WS06-REV1M is not here: it has
been run (rev1m_run.py).

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_06.run_entry WS06-LOWVOL sp500
"""
from __future__ import annotations

import sys

from research.lab import harness, paths, pull, run_settings
from research.lab.features.ws_06 import boll, golden, high52, indmom, lowivol, lowvol, macd, resmom, revind, rsi, season, steady
from research.lab0 import guard

ENTRIES = {                                                       # {entry: (its feature, the lab's tables it reads)}, in the list's order
    "WS06-LOWVOL": (lowvol.FEATURE, ()),
    "WS06-SEASON": (season.FEATURE, ()),
    "WS06-HIGH52": (high52.FEATURE, ()),
    "WS06-REVIND": (revind.FEATURE, ("sic_codes",)),
    "WS06-INDMOM": (indmom.FEATURE, ("sic_codes",)),
    "WS06-GOLDEN": (golden.FEATURE, ()),
    "WS06-RSI": (rsi.FEATURE, ()),
    "WS06-MACD": (macd.FEATURE, ()),
    "WS06-BOLL": (boll.FEATURE, ()),
    "WS06-LOWIVOL": (lowivol.FEATURE, ("spy_closes",)),
    "WS06-STEADY": (steady.FEATURE, ()),
    "WS06-RESMOM": (resmom.FEATURE, ("spy_closes",)),
}


def main(entry: str, index: str) -> None:
    feature, tables = ENTRIES[entry]
    guard.use_scratch(paths.scratch_db())
    settings = run_settings.for_index(index)
    config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source(),
                             tables=settings.lab_tables(*tables) if tables else None)
    report = harness.evaluate(feature, config)
    print(report["one_report_per_entry"]["report"], "| stamped:", not report["may_be_recorded_as_tested"],
          "| on the pinned engine:", report["run"]["on_pinned_engine"])


if __name__ == "__main__":
    with pull.no_network():
        main(*sys.argv[1:])
