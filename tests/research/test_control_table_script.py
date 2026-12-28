"""The script that makes the control table (research/workstreams/phase-1/control_table.py; the owner, 12 Dec 2026, session
3). It is run once on the real tables, so what it does with a table is tried here first, on made-up rows. The script
is loaded without being run; nothing here reads a return or a real score."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest

from research.lab import controls

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "research" / "workstreams" / "phase-1" / "control_table.py"


@pytest.fixture(scope="module")
def script():
    spec = importlib.util.spec_from_file_location("control_table", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _row(month: str, key: str, bucket: str = "Utilities", status: str = "scored", **values) -> dict:
    factors = {"valuation": 0.5, "growth": 0.25, "profitability": 0.75, "momentum": 0.1, "valuation_engine": 0.5}
    factors.update(values)
    return {"universe": "sp500", "month": month, "date": f"{month}-01", "key": key, "ticker": key, "status": status, "sector_bucket": bucket,
            "profile_source": "made up", **factors}


def _stage_1(month: str, key: str, bucket: str = "Utilities", member: bool = True, **values) -> dict:
    factors = {"f_valuation_corrected": 0.5, "f_growth": 0.25, "f_profitability": 0.75, "f_momentum": 0.1}
    factors.update(values)
    return {"month": month, "key": key, "sector_bucket": bucket, "status": "scored", "member": member, **factors}


def test_the_script_writes_the_labs_own_table_and_result_and_nothing_else(script):
    text = " ".join(SCRIPT.read_text(encoding="utf-8").split())
    code = text.split('"""', 2)[2]

    assert script.OUT == controls.RESULT
    assert "controls.write(table, controls.table_path())" in code and "results.write_new(OUT, " in code
    assert "working_copy.require_clean(" in code and "with pull.no_network():" in code and "guard.use_scratch(" in code
    assert "settings.months_in()" in code and "settings.scoring_source()" in code      # the months a run is handed, and the profile rule
    for never in ("returns.", "harness.evaluate", "ws00_h2016_run", "stats."):
        assert never not in code, never                                               # no return, no IC, and the run script of WS00-H2016 is not imported


def test_every_name_is_scored_in_one_group_alone_and_the_rows_come_back_in_order(script):
    members = {"2016-02": ["D", "A", "C"], "2016-03": ["B", "C", "E"]}
    groups = [script.group_of(members, part, 3) for part in range(3)]
    for label, keys in members.items():
        assert sorted(key for group in groups for key in group[label]) == sorted(keys)
    names = [{key for keys in group.values() for key in keys} for group in groups]
    assert not (names[0] & names[1] or names[0] & names[2] or names[1] & names[2])
    rows = [pd.DataFrame([{"month": label, "key": key} for label, keys in group.items() for key in keys]) for group in groups]
    assert list(script.in_order(rows).itertuples(index=False, name=None)) == [("2016-02", "A"), ("2016-02", "C"), ("2016-02", "D"), ("2016-03", "B"), ("2016-03", "C"), ("2016-03", "E")]


def _pair(tmp_path, *, body=b"the table", named=None, copy=None):
    table, out = tmp_path / "control_table.parquet", tmp_path / "control_table.json"
    table.write_bytes(body)
    out.write_text(json.dumps({"table": {"sha256": named or hashlib.sha256(body).hexdigest()}}), encoding="utf-8")
    (tmp_path / "control_table_run1.json").write_bytes(copy or out.read_bytes())
    return table, out


def test_the_old_table_is_set_aside_under_its_new_name_and_nothing_is_lost(script, tmp_path):
    table, out = _pair(tmp_path)
    script.set_aside(table, out)
    assert not table.exists() and not out.exists()
    assert (tmp_path / "control_table_run1.parquet").read_bytes() == b"the table" and (tmp_path / "control_table_run1.json").is_file()


@pytest.mark.parametrize("wrong", [{"named": "ab" * 32}, {"copy": b"another result"}])
def test_a_table_that_is_not_the_one_its_result_names_or_a_result_with_no_true_copy_is_not_moved(script, tmp_path, wrong):
    table, out = _pair(tmp_path, **wrong)
    with pytest.raises(SystemExit):
        script.set_aside(table, out)
    assert table.is_file() and out.is_file()


def test_a_table_set_aside_before_is_not_written_over(script, tmp_path):
    table, out = _pair(tmp_path)
    (tmp_path / "control_table_run1.parquet").write_bytes(b"the first")
    with pytest.raises(SystemExit):
        script.set_aside(table, out)
    assert (tmp_path / "control_table_run1.parquet").read_bytes() == b"the first" and table.is_file() and out.is_file()


def test_the_same_sector_bucket_for_every_key_in_both_files_passes(script):
    table = pd.DataFrame([_row("2016-02", "AAA"), _row("2016-03", "AAA"), _row("2016-02", "BBB", bucket="Energy"), _row("2022-01", "CCC")])
    stage_1 = pd.DataFrame([_stage_1("2016-02", "AAA"), _stage_1("2016-02", "BBB", bucket="Energy"), _stage_1("2016-02", "ZZZ", member=False)])

    got = script.against_stage_1(table, stage_1)

    assert got["keys_scored_in_both"] == 2 and got["keys_with_another_sector_bucket"] == [] and got["passes"] is True


def test_a_key_scored_on_another_bucket_than_stage_1_fails_and_is_named(script):
    table = pd.DataFrame([_row("2016-02", "AAA", bucket="Energy"), _row("2016-02", "BBB")])
    stage_1 = pd.DataFrame([_stage_1("2016-02", "AAA"), _stage_1("2016-02", "BBB")])

    got = script.against_stage_1(table, stage_1)

    assert got["passes"] is False
    assert got["keys_with_another_sector_bucket"] == [{"key": "AAA", "here": ["Energy"], "stage_1": ["Utilities"]}]


def test_the_scores_that_differ_from_stage_1_are_counted_with_no_pass_mark(script):
    table = pd.DataFrame([_row("2016-02", "AAA"), _row("2016-02", "BBB", momentum=0.9), _row("2016-03", "BBB", valuation=float("nan")),
                          _row("2016-04", "AAA")])
    stage_1 = pd.DataFrame([_stage_1("2016-02", "AAA"), _stage_1("2016-02", "BBB"), _stage_1("2016-03", "BBB", f_valuation_corrected=float("nan")),
                            _stage_1("2016-02", "TODAY", member=False)])

    got = script.against_stage_1(table, stage_1)

    scores = got["member_months_in_both_no_pass_mark"]
    assert scores["member_months"] == 3                                   # April is not in stage 1's file; TODAY is not a member row
    assert scores["differing"] == {"valuation": 0, "growth": 0, "profitability": 0, "momentum": 1}      # a blank in both is the same
    assert scores["member_months_with_any_difference"] == 1 and scores["keys_with_any_difference"] == ["BBB"]
    assert got["passes"] is True                                          # a score that moved is not a failure: the tables were fixed after stage 1


def test_the_share_with_all_four_is_given_year_by_year(script):
    table = pd.DataFrame([_row("2016-01", "AAA", momentum=float("nan")), _row("2016-02", "AAA", momentum=float("nan")), _row("2017-01", "AAA"),
                          _row("2017-01", "BBB", valuation=float("nan"))])

    got = script.by_year(table)

    assert got == {"2016": {"member_months": 2, "with_all_four": 0, "share": 0.0, "months_with_no_name": 2},
                   "2017": {"member_months": 2, "with_all_four": 1, "share": 0.5, "months_with_no_name": 0}}
