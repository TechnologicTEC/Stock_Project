"""The red team's reading of the order of WS-18's commits and of each run's record (research/reviews/ws_18/process_order.py),
on made-up records. No git history, report or return is read here."""
from research.reviews.ws_18 import process_order as order


def test_an_entry_may_change_only_in_the_three_fields_a_run_fills():
    first = {"id": "WS18-ONE", "tier": "A", "definition": "a over b", "status": "pre-registered", "noise_seed": 18000002}
    later = {**first, "status": "tested (29 Dec 2026)", "result": "not shown (t 0.02)", "report_path": ["a.json"]}
    assert order.changed_outside(first, later) == []
    assert order.changed_outside(first, {**later, "tier": "B"}) == ["tier"]
    assert order.changed_outside(first, {**later, "definition": "a over c"}) == ["definition"]
    gone = {key: value for key, value in later.items() if key != "noise_seed"}
    assert order.changed_outside(first, gone) == ["noise_seed"]
    assert order.changed_outside(first, {**later, "extra": 1}) == ["extra"]


def test_every_day_written_in_a_report_is_found_wherever_it_is_a_key_or_a_value():
    report = {"by_date": {"2016-02-01": 0.1, "2024-05-01": 0.2}, "dates": ["2021-11-01", "2024-06-03"], "deep": [{"first_month": "2016-01", "day": "2019-07-01"}], "n": 100}
    assert order.days_in(report) == {"2016-02-01", "2024-05-01", "2021-11-01", "2024-06-03", "2019-07-01"}


def test_a_day_from_june_2024_on_is_named_and_one_in_may_is_not():
    assert order.lockbox_days({"2016-02-01", "2024-05-01", "2024-05-31"}) == []
    assert order.lockbox_days({"2024-05-31", "2024-06-03", "2026-12-01"}) == ["2024-06-03", "2026-12-01"]


def test_times_are_in_order_only_when_each_is_later_than_the_one_before():
    assert order.in_order([1, 2, 3]) and not order.in_order([1, 3, 2]) and not order.in_order([1, 1])


def test_the_hashes_of_a_text_are_its_words_of_64_hex_digits():
    one, two = "a" * 64, "0123456789abcdef" * 4
    assert order.hashes_in(f'{{"sha256": "{one}", "other": "{two}", "short": "abc123", "commit": "{"b" * 40}"}}') == {one, two}


def test_a_run_record_is_held_to_its_report_field_by_field():
    report = {"purpose": "new_feature", "stamp": None, "may_be_recorded_as_tested": True, "alarm": {"tripped": False},
              "run": {"repo_commit": "c1", "engine_tree": "e1", "pinned_engine_tree": "e1", "on_pinned_engine": True, "engine_uncommitted_changes": False, "lab_uncommitted_changes": False},
              "working_copy": {"commit": "c1", "clean": True}, "registered": {"status": "pre-registered", "commit": "c1"},
              "one_report_per_entry": {"earlier_reports": 0, "runs_again_recorded": [], "this_run": 1}}
    record = {"commit": "c1", "run": 1}
    assert order.record_problems(report, record, engine_tree_in_git="e1") == []
    assert order.record_problems(report, record, engine_tree_in_git="e2") == ["the engine's tree in git is not the report's"]
    off = {**report, "run": {**report["run"], "on_pinned_engine": False, "pinned_engine_tree": "e9"}}
    assert order.record_problems(off, record, engine_tree_in_git="e1") == ["the run was not on the pinned engine"]
    dirty = {**report, "working_copy": {"commit": "c1", "clean": False}}
    assert order.record_problems(dirty, record, engine_tree_in_git="e1") == ["the working copy was not clean"]
    again = {**report, "one_report_per_entry": {"earlier_reports": 1, "runs_again_recorded": [], "this_run": 2}}
    assert order.record_problems(again, {"commit": "c1", "run": 2}, engine_tree_in_git="e1") == ["not the first and only run"]
    assert order.record_problems({**report, "stamp": "suspect"}, record, engine_tree_in_git="e1") == ["stamped, or an alarm tripped, or not to be recorded as tested"]
    assert order.record_problems(report, {"commit": "c2", "run": 1}, engine_tree_in_git="e1") == ["the record, the report and the working copy do not name one commit"]
