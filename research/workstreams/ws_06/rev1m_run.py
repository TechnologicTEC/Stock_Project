"""WS06-REV1M's run, ONE INDEX A RUN, once each (registry ws_06.yaml; the owner, 23 Dec 2026: "register, commit and run WS06-REV1M
only, by the skill to the letter"). Written and committed before it is run. The evaluate-factor skill's steps 5 and 6: its
lines, nothing passed by hand, on the lab's scratch database, with no call. evaluate writes the run's record and its report
itself (step 7).

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_06.rev1m_run sp500
"""
from __future__ import annotations

import sys

from research.lab import harness, paths, pull, run_settings
from research.lab.features.ws_06 import rev1m
from research.lab0 import guard


def main(index: str) -> None:
    guard.use_scratch(paths.scratch_db())
    settings = run_settings.for_index(index)
    config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source())
    report = harness.evaluate(rev1m.FEATURE, config)
    print(report["one_report_per_entry"]["report"], "| stamped:", not report["may_be_recorded_as_tested"],
          "| on the pinned engine:", report["run"]["on_pinned_engine"])


if __name__ == "__main__":
    with pull.no_network():
        main(*sys.argv[1:])
