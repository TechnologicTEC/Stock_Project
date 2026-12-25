"""One run of one of WS-02's entries (registry ws_02.yaml): ONE ENTRY AND ONE INDEX A RUN, once each, in the order of ENTRIES, the
S&P 500 before the S&P 400, each run's files committed before the next. WS02-ALL last, after both runs of all seven. Written and
committed before any of them is run. The evaluate-factor skill's steps 6 and 7: its lines, nothing passed by hand, on the lab's
scratch database, with no call. evaluate writes the run's record and its report itself, and refuses a second run.

Every entry reads the filed figures, whose filings stand for a name, and the SIC codes. The market caps are asked for with them and
none reads one: the lab hands its three tables on company numbers over together.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_02.run_entry WS02-GPA sp500
"""
from __future__ import annotations

import sys

from research.lab import harness, paths, pull, run_settings
from research.lab.features.ws_02 import combined
from research.lab0 import guard

# {entry: its feature}, in the list's order, and the combination last
ENTRIES = {one.label.id: one for one in (*combined.FEATURE.members, combined.FEATURE)}


def main(entry: str, index: str) -> None:
    feature = ENTRIES[entry]
    guard.use_scratch(paths.scratch_db())
    settings = run_settings.for_index(index)
    config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source(), tables=settings.lab_tables(*combined.TABLES))
    report = harness.evaluate(feature, config)
    print(report["one_report_per_entry"]["report"], "| stamped:", not report["may_be_recorded_as_tested"],
          "| on the pinned engine:", report["run"]["on_pinned_engine"])


if __name__ == "__main__":
    with pull.no_network():
        main(*sys.argv[1:])
