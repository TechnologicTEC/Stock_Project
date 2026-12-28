"""The 2021-26 baseline after the returns were put right (28 Dec 2026): its two runs' own days and the rule they are held to, on made-up figures."""
import copy
from datetime import date

import pytest

from research.workstreams.phase_2 import baseline_returns_compare as compare
from research.workstreams.phase_2 import baseline_returns_rerun as rerun

D = date.fromisoformat
OLD_PIN, NEW_PIN = "975364f597707249bfc24e90b3e765cb16a8a561", "403f7325f99b6344da2c9d42b1da165e32e178b1"
RUN = {"repo_commit": "a", "engine_tree": NEW_PIN, "engine_last_commit": "x", "engine_uncommitted_changes": False, "lab_uncommitted_changes": False, "pinned_engine_tree": OLD_PIN,
       "on_pinned_engine": False, "sector_classification": "unchanged"}
OLD = {"run": RUN, "tables": {"sp500": {"saved_panel": {"composite": {"mean_ic": 0.02, "t": 1.8}}}}}
NEW = {**copy.deepcopy(OLD), "run": {**RUN, "repo_commit": "b", "pinned_engine_tree": NEW_PIN, "on_pinned_engine": True}}
LOG = {"commit": "b", "exit_code": 0}


def changed(**run):
    return {**copy.deepcopy(NEW), "run": {**NEW["run"], **run}}


def test_the_three_named_fields_alone_may_differ():
    assert compare.judge(OLD, NEW, LOG)["the_rule_passes"] is True


@pytest.mark.parametrize("new, log", [(changed(engine_tree="other"), LOG), (changed(pinned_engine_tree=OLD_PIN), LOG), (changed(on_pinned_engine=False), LOG), (changed(lab_uncommitted_changes=True), LOG),
                                      (NEW, {**LOG, "commit": "c"}), (NEW, {**LOG, "exit_code": 1})])
def test_any_other_run_field_stops_it(new, log):
    assert compare.judge(OLD, new, log)["the_rule_passes"] is False


def test_the_smallest_change_of_a_figure_stops_it():
    new = copy.deepcopy(NEW)
    new["tables"]["sp500"]["saved_panel"]["composite"]["mean_ic"] = 0.0201
    got = compare.judge(OLD, new, LOG)
    assert got["the_rule_passes"] is False and "tables/sp500/saved_panel/composite/mean_ic" in got["differ_against_the_rule"]


def test_the_months_whose_ic_moved_are_named_by_factor_and_a_month_on_one_side_alone_is_one():
    one, two = {"composite": {"2022-01-31": 0.1, "2022-02-28": 0.2}, "growth": {"2022-01-31": 0.3}}, {"composite": {"2022-01-31": 0.1, "2022-02-28": 0.21}, "growth": {}}
    assert compare.months_moved(one, two) == [("2022-01-31", ["growth"]), ("2022-02-28", ["composite"])]


def test_a_moved_month_needs_a_member_whose_hold_or_look_back_crosses_a_ruled_day():
    rows = {"2022-01-31": [("A", D("2022-02-01"))], "2022-02-28": [("A", D("2022-03-01"))], "2022-03-31": [("B", D("2022-04-01"))]}

    def left(day):
        return compare.without_a_ruled_day(list(rows), rows, {"A": [D(day)]}, look_back_days=30, last_day_of=lambda entry: D("2022-02-20") if entry == D("2022-02-01") else D("2022-03-20"))

    assert left("2022-02-10") == ["2022-03-31"]                              # January's hold crosses it and February looks back over it; B has no ruled day
    assert left("2022-02-01") == ["2022-01-31", "2022-03-31"]                # the entry day itself is not in the hold
    assert left("2021-01-01") == ["2022-01-31", "2022-02-28", "2022-03-31"]


def test_the_other_ruled_days_are_handed_to_the_baselines_script_with_what_part_b_did_to_the_closes():
    def one(key, day, before, after):
        return {"key": key, "day": day, "momentum_before": before, "momentum_after": after}

    changes = [one("CBSH", "2021-12-01", 0.95, 0.9975), one("WTW", "2021-12-30", 0.99, 0.99), one("IP", "2021-10-01", 0.95, 1.0), one("YUM", "2016-11-01", 0.7, 1.0)]
    got = rerun.more_days(changes, {("IP", D("2021-10-01"))}, 400)
    assert set(got) == {"CBSH", "WTW"} and got["CBSH"][D("2021-12-01")] == pytest.approx(1 / 1.05) and got["WTW"] == {D("2021-12-30"): None}
