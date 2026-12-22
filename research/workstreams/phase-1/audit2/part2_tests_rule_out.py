"""The delta check, part 2 (the code changed since the audit, read for
regressions), item 8: can the tests of "a new feature's settings are the
lab's own" fail? Written before it is run. Nothing of the working copy is
edited: a rule is taken out IN THIS PROCESS ONLY, the named tests are run,
and whether each still passes is written down. No return of a real name is
read: the tests run on their own made-up world. No call.

THE RULE UNDER TEST. research.lab.harness._not_the_labs_own gives the list
of a new feature's settings that are not the lab's own, one entry a setting
("months (...)", "horizons (...)", ...). The harness refuses the run where
the list is not empty (NotTheLabsSettings). Each setting has a line of its
own in that function, and each line adds its entry on its own: taking an
entry out of the answer is what taking that line out of the code would do.
(Not so for "settings": the function comes back early with that one entry,
so taking it out takes every check out. Its two cases are read apart.)

THE TESTS, in tests/research/test_lab_harness_registry.py, run where the
tests' own conftest isolates the database:
  test_a_setting_that_is_not_the_labs_own_is_refused_before_anything_is_computed
      22 cases, each naming a setting and passing it by hand; each expects
      NotTheLabsSettings whose message matches the setting's name
  test_the_lockbox_is_still_refused_for_a_registered_feature
      a run handed a lockbox month; it expects NotTheLabsSettings matching
      "months" (read here as the setting "months")

THREE RUNS OF THE SAME TESTS, one after another in this process:
  1. as the code is                nothing taken out. Every test should pass.
  2. the setting's own rule out    for each test, the entry of the setting it
                                   names is taken out of the function's
                                   answer; every other entry stays.
                                   A TEST THAT STILL PASSES CANNOT FAIL WHEN
                                   THE RULE IT NAMES IS REMOVED: another rule
                                   refuses the run first, and the message
                                   still matches.
  3. every rule out                the function answers "nothing is wrong".
                                   The control: every test should FAIL here,
                                   which shows the tests do reach the rule
                                   set and that taking a rule out in this
                                   process works.

WHAT IS WRITTEN: each test's outcome in each run, and the tests that pass in
run 2. Nothing is judged beyond that.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit2/part2_tests_rule_out.py
"""
from __future__ import annotations

import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, ".")

import pytest  # noqa: E402

from research.lab import harness, paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "part2_tests_rule_out.json"
FILE = "tests/research/test_lab_harness_registry.py"
TESTS = [f"{FILE}::test_a_setting_that_is_not_the_labs_own_is_refused_before_anything_is_computed",
         f"{FILE}::test_the_lockbox_is_still_refused_for_a_registered_feature"]
AS_IT_IS, OWN_RULE_OUT, EVERY_RULE_OUT = "1. as the code is", "2. the setting's own rule out", "3. every rule out"
EARLY = "settings"                               # the entry the function comes back early with


def setting_of(item) -> str:
    """The setting a test names: the parametrized case's own, or "months" for the lockbox test."""
    spec = getattr(item, "callspec", None)
    return spec.params["setting"] if spec is not None and "setting" in spec.params else "months"


class RuleOut:
    """A pytest plugin: around each test's call, the harness's list of settings that are not the lab's own is made
    without the entries this run takes out; the real function is put back after the call."""

    def __init__(self, mode: str):
        self.mode, self.outcomes, self.settings = mode, {}, {}

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_call(self, item):
        real = harness._not_the_labs_own
        name = setting_of(item)
        self.settings[item.nodeid] = name
        if self.mode == OWN_RULE_OUT:
            harness._not_the_labs_own = lambda config: [one for one in real(config) if not one.startswith(f"{name} (")]
        elif self.mode == EVERY_RULE_OUT:
            harness._not_the_labs_own = lambda config: []
        try:
            yield
        finally:
            harness._not_the_labs_own = real

    def pytest_runtest_logreport(self, report):
        if report.when == "call" or report.outcome != "passed":
            self.outcomes[report.nodeid] = report.outcome if report.when == "call" else f"{report.outcome} at {report.when}"


def run(mode: str) -> dict:
    plugin = RuleOut(mode)
    code = pytest.main([*TESTS, "-q", "-p", "no:cacheprovider", "--no-header", "--tb=no"], plugins=[plugin])
    short = {nodeid.split("::", 1)[1]: outcome for nodeid, outcome in plugin.outcomes.items()}
    settings = {nodeid.split("::", 1)[1]: name for nodeid, name in plugin.settings.items()}
    return {"pytest_exit_code": int(code), "tests": len(short), "passed": sum(outcome == "passed" for outcome in short.values()),
            "failed": sum(outcome != "passed" for outcome in short.values()), "outcomes": short, "setting_of_each_test": settings}


def main() -> int:
    guard.assert_scratch(paths.scratch_db())
    real = harness._not_the_labs_own
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    out = {"what_this_is": "the tests of a new feature's settings run three times in one process: as the code is, with the entry of the "
                           "setting each test names taken out of the harness's answer, and with every entry taken out (the control). "
                           "No file is edited; the tests run on their own made-up world",
           "rule": "this script's docstring, written before the run", "working_copy_commit": commit,
           "run_at_nz": datetime.now(ZoneInfo("Pacific/Auckland")).strftime("%Y-%m-%d %H:%M:%S"), "tests_asked": TESTS, "runs": {}}
    for mode in (AS_IT_IS, OWN_RULE_OUT, EVERY_RULE_OUT):
        out["runs"][mode] = run(mode)
        print(f"   {mode}: {out['runs'][mode]['passed']} passed, {out['runs'][mode]['failed']} failed of {out['runs'][mode]['tests']}", flush=True)
    assert harness._not_the_labs_own is real, "the harness's own function was not put back"
    own_out = out["runs"][OWN_RULE_OUT]
    still_pass = sorted(name for name, outcome in own_out["outcomes"].items() if outcome == "passed")
    out["tests_that_pass_with_their_own_rule_out"] = {
        "of_a_setting_with_a_line_of_its_own": [name for name in still_pass if own_out["setting_of_each_test"].get(name) != EARLY],
        "of_the_setting_the_function_comes_back_early_with": [name for name in still_pass if own_out["setting_of_each_test"].get(name) == EARLY]}
    out["the_control_fails_every_test"] = out["runs"][EVERY_RULE_OUT]["passed"] == 0 and out["runs"][EVERY_RULE_OUT]["tests"] > 0
    out["as_the_code_is_every_test_passes"] = out["runs"][AS_IT_IS]["failed"] == 0 and out["runs"][AS_IT_IS]["tests"] > 0
    results.write_new(OUT, out, default=str)
    print(f"   pass with their own rule out: {out['tests_that_pass_with_their_own_rule_out']}")
    print(f"   as the code is, every test passes: {out['as_the_code_is_every_test_passes']} | the control fails every test: "
          f"{out['the_control_fails_every_test']} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
