"""WS18-ALL's run (registry ws_18.yaml): ONE INDEX A RUN, once each, the S&P 500 before the S&P 400, each run's files committed before the next. THE LAST of the workstream's three entries, after both
runs of WS18-RDM and of WS18-OCFP, whatever they show. Written and committed before any of them is run. The evaluate-factor skill's steps 6 and 7: its lines, nothing passed by hand, on the lab's
scratch database, with no call. evaluate writes the run's record and its report itself, and refuses a second run.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_18.all_run sp500
"""
from __future__ import annotations

import sys

from research.lab import harness, paths, pull, run_settings
from research.lab.features.ws_18 import combined
from research.lab0 import guard


def main(index: str) -> None:
    guard.use_scratch(paths.scratch_db())
    settings = run_settings.for_index(index)
    config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source(), tables=settings.lab_tables(*combined.TABLES))
    report = harness.evaluate(combined.FEATURE, config)
    print(report["one_report_per_entry"]["report"], "| stamped:", not report["may_be_recorded_as_tested"], "| on the pinned engine:", report["run"]["on_pinned_engine"])


if __name__ == "__main__":
    with pull.no_network():
        main(*sys.argv[1:])
