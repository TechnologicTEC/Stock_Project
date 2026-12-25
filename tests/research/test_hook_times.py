"""
The measure of the commit hook's time (research/workstreams/phase_2/hook_times.py): how pytest's own file of seconds is
summed by test file and by test, and how the other programs' work beside the run is counted. The run itself is not made here.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from research.workstreams.phase_2 import hook_times

XML = """<?xml version="1.0" encoding="utf-8"?><testsuites><testsuite name="pytest" tests="4">
<testcase classname="tests.research.test_a" name="test_one" time="1.000" />
<testcase classname="tests.research.test_a" name="test_two[x.y]" time="2.000"><failure message="no">no</failure></testcase>
<testcase classname="tests.research.ws_06.test_b.TestInAClass" name="test_three" time="6.500" />
<testcase classname="tests.research.test_a" name="test_four" time="0.500" />
</testsuite></testsuites>"""


def test_each_test_is_put_down_to_its_file_a_failed_one_and_one_inside_a_class_too():
    assert hook_times.by_test(XML) == [("tests/research/test_a.py", "test_one", 1.0), ("tests/research/test_a.py", "test_two[x.y]", 2.0),
                                       ("tests/research/ws_06/test_b.py", "test_three", 6.5), ("tests/research/test_a.py", "test_four", 0.5)]


def test_the_files_are_summed_with_the_most_work_first_and_the_slowest_tests_named():
    got = hook_times.summed(hook_times.by_test(XML))

    assert (got["work_seconds"], got["tests"]) == (10.0, 4)
    assert got["files"] == [{"file": "tests/research/ws_06/test_b.py", "tests": 1, "seconds": 6.5, "pct_of_the_work": 65.0},
                            {"file": "tests/research/test_a.py", "tests": 3, "seconds": 3.5, "pct_of_the_work": 35.0}]
    assert [one["test"] for one in got["slowest_tests"]] == ["test_three", "test_two[x.y]", "test_one", "test_four"]


def test_only_the_thirty_slowest_are_named():
    got = hook_times.summed([("a.py", f"t{n}", float(n)) for n in range(40)])

    assert [one["test"] for one in got["slowest_tests"]] == [f"t{n}" for n in range(39, 9, -1)]


def test_what_ran_beside_it_leaves_out_the_measure_itself_and_counts_a_program_that_started_since():
    before = {(1, 0.0): ("other.exe", 10.0), (2, 0.0): ("python.exe", 5.0), (9, 0.0): ("python.exe", 1.0)}
    after = {(1, 0.0): ("other.exe", 14.0), (3, 7.0): ("new.exe", 2.5), (9, 0.0): ("python.exe", 90.0)}      # 2 has ended; 9 is the measure

    assert hook_times.beside(before, after, own=9) == {"measured": True, "processor_seconds_of_other_programs": 6.5,
                                                       "other_pythons_at_the_start_or_the_end": 1}
    assert hook_times.beside({}, after, own=9)["measured"] is False


def test_it_makes_the_run_the_hook_makes():
    said = (Path(hook_times.REPO) / "research" / "lab" / "pre-commit.sh").read_text(encoding="utf-8")

    assert f"python -m pytest $tests {' '.join(hook_times.AS_THE_HOOK[1:])} >" in said and hook_times.AS_THE_HOOK[0] == "tests/research"


def test_a_name_already_measured_is_refused_before_the_run(monkeypatch, tmp_path):
    monkeypatch.setattr(hook_times, "OUT", tmp_path)
    monkeypatch.setattr(hook_times.subprocess, "run", lambda *args, **more: pytest.fail("it was run"))
    (tmp_path / "hook_times_before_1.json").write_text("{}", encoding="utf-8")

    with pytest.raises(FileExistsError, match="hook_times_before_1.json"):
        hook_times.main("before_1")
