"""The delta check, part 2 (the code changed since the audit, read for
regressions), item 7: a check that passes when the thing it checks was
changed underneath it. Written before it is run. Nothing of the working copy
is edited. No return of a real name is read: the one test named runs on its
own made-up world. No call.

WHAT WAS READ IN THE CODE. Under "new_feature" the harness holds every
setting of a run's Config to the settings the Config names
(research.lab.harness._not_the_labs_own): the months must be the settings'
months_in(), the panel the settings' members, the loader the settings' own.
It asks one thing of the settings themselves: that `labs_own` is true, which
run_settings.for_index sets. The settings are a plain object whose fields
can be set after it is made. So the question: if the lab's own settings are
changed AFTER they are made and BEFORE the Config is made from them, does the
harness still run?

HOW IT IS MEASURED. One test of tests/research/test_lab_harness_registry.py
is run, where the tests' own conftest isolates the database:
test_a_registered_feature_runs_on_its_entrys_noise_seed. It makes the lab's
own settings on a made-up world (eight months, forty made-up names), makes
the Config as the skill's step 6 says (settings.config(settings.months_in(),
purpose="new_feature")) and calls harness.evaluate. In this process only:
  - run_settings.Settings.config is wrapped, so that the settings are changed
    just before the Config is made from them, as a line in a workstream's
    script would change them;
  - harness.evaluate is wrapped, so that what it did is written down: a
    report (with its months and names), or the error it raised.
Whether the TEST passes is not the question (its own expectations are for
eight months and forty names): what the harness did is.

THREE RUNS:
  1. nothing changed              the control: a report on all eight months
  2. the months changed           settings.months = settings.months[2:], so
                                  months_in() gives six
  3. the members changed          each month's members cut to its first
                                  thirty names

BESIDE IT, from the tests as they are (not run here): the same change made
on the Config and not on the settings IS refused
(test_a_setting_that_is_not_the_labs_own_is_refused_before_anything_is_computed,
the cases months-0 and panel-18).

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit2/part2_settings_changed.py
"""
from __future__ import annotations

import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, ".")

import pytest  # noqa: E402

from research.lab import harness, locks, paths, pull, results, run_settings  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "part2_settings_changed.json"
TEST = "tests/research/test_lab_harness_registry.py::test_a_registered_feature_runs_on_its_entrys_noise_seed"
NOTHING, MONTHS, MEMBERS = "1. nothing changed", "2. the months changed", "3. the members changed"


def plain(text: str) -> str:
    """An error's words without the two names no file under the workstreams may hold."""
    return text.replace(locks.FREEZE_RECORD.name, "(the freeze's file)").replace(locks.FREEZE_ID, "(the freeze's entry)")[:300]


class Changed:
    """A pytest plugin: around the test's call, the settings are changed just before a Config is made from them, and
    what harness.evaluate did is written down. Both of the lab's functions are put back after the call."""

    def __init__(self, mode: str):
        self.mode, self.seen, self.outcome = mode, [], None

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_call(self, item):
        real_config, real_evaluate = run_settings.Settings.config, harness.evaluate
        mode, seen = self.mode, self.seen

        def config(settings, months, **more):
            before = {"months": len(settings.months), "months_in": len(settings.months_in()),
                      "members_a_month": sorted({len(keys) for keys in settings.members.values()}), "labs_own": settings.labs_own}
            if mode == MONTHS:
                settings.months = settings.months[2:]
                months = settings.months_in()
            elif mode == MEMBERS:
                settings.members = {label: list(keys)[:30] for label, keys in settings.members.items()}
            after = {"months": len(settings.months), "months_in": len(settings.months_in()),
                     "members_a_month": sorted({len(keys) for keys in settings.members.values()}), "labs_own": settings.labs_own}
            seen.append({"the_settings_before": before, "the_settings_when_the_config_is_made": after, "purpose": more.get("purpose")})
            return real_config(settings, months, **more)

        def evaluate(feature, made):
            try:
                report = real_evaluate(feature, made)
            except Exception as exc:  # noqa: BLE001 - written down and raised again: nothing is swallowed
                seen.append({"harness_evaluate": "raised", "error": type(exc).__name__, "said": plain(str(exc))})
                raise
            seen.append({"harness_evaluate": "returned a report", "purpose": report["purpose"], "months": report["months"],
                         "names_with_a_value_and_a_return_at_21": report["by_horizon"][21]["names_with_a_value_and_a_return"],
                         "months_counted_at_21": report["by_horizon"][21]["months"]["counted"],
                         "registered": report["registered"]["id"], "working_copy_clean": (report["working_copy"] or {}).get("clean")})
            return report

        run_settings.Settings.config, harness.evaluate = config, evaluate
        try:
            yield
        finally:
            run_settings.Settings.config, harness.evaluate = real_config, real_evaluate

    def pytest_runtest_logreport(self, report):
        if report.when == "call" or report.outcome != "passed":
            self.outcome = report.outcome if report.when == "call" else f"{report.outcome} at {report.when}"


def run(mode: str) -> dict:
    plugin = Changed(mode)
    code = pytest.main([TEST, "-q", "-p", "no:cacheprovider", "--no-header", "--tb=no"], plugins=[plugin])
    did = [one for one in plugin.seen if "harness_evaluate" in one]
    return {"pytest_exit_code": int(code), "the_tests_own_outcome": plugin.outcome, "seen": plugin.seen,
            "what_the_harness_did": did[0]["harness_evaluate"] if did else "it was not called"}


def main() -> int:
    guard.assert_scratch(paths.scratch_db())
    real_config, real_evaluate = run_settings.Settings.config, harness.evaluate
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    out = {"what_this_is": "one test of a new feature's run, run three times in one process: with the lab's own settings as they are made, "
                           "with their months changed after they are made, and with their members changed. What harness.evaluate did "
                           "each time is written down. No file is edited; the test runs on its own made-up world",
           "rule": "this script's docstring, written before the run", "working_copy_commit": commit,
           "run_at_nz": datetime.now(ZoneInfo("Pacific/Auckland")).strftime("%Y-%m-%d %H:%M:%S"), "test": TEST, "runs": {}}
    for mode in (NOTHING, MONTHS, MEMBERS):
        got = out["runs"][mode] = run(mode)
        did = [one for one in got["seen"] if "harness_evaluate" in one]
        print(f"   {mode}: the harness {got['what_the_harness_did']}"
              + (f", months {did[0].get('months')}, names with a value and a return at 21 days {did[0].get('names_with_a_value_and_a_return_at_21')}"
                 if did and did[0]["harness_evaluate"] == "returned a report" else f" {did[0].get('error')}: {did[0].get('said')}" if did else "")
              + f" | the test's own outcome: {got['the_tests_own_outcome']}", flush=True)
    assert run_settings.Settings.config is real_config and harness.evaluate is real_evaluate, "the lab's own functions were not put back"
    out["the_harness_ran_on_settings_changed_after_they_were_made"] = {
        mode: out["runs"][mode]["what_the_harness_did"] == "returned a report" for mode in (MONTHS, MEMBERS)}
    results.write_new(OUT, out, default=str)
    print(f"   ran on changed settings: {out['the_harness_ran_on_settings_changed_after_they_were_made']} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
