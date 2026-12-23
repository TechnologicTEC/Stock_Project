"""
A result file is never written over (the owner, 5 Dec 2026: "make every result file
refuse to overwrite an existing file (fail instead), with a test, like the
snapshot job").

Why: on 5 Dec 2026 the first result of the earlier-numbers run was lost. The
lead's rename of it did nothing, nobody checked, and the second run wrote over
it. The rule "keep every run's result file" then rested on remembering. Now
the second run fails until the first result has been moved aside by hand.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from research.lab import results

SCRIPTS = Path(__file__).resolve().parents[2] / "research" / "workstreams" / "phase-1"


def test_a_new_result_is_written_as_json_with_a_last_newline(tmp_path):
    path = tmp_path / "results" / "check.json"

    got = results.write_new(path, {"passes": True, "rows": [1, 2]})

    assert got == path
    assert path.read_text(encoding="utf-8") == json.dumps({"passes": True, "rows": [1, 2]}, indent=2) + "\n"


def test_a_result_that_is_there_already_is_not_written_over(tmp_path):
    path = tmp_path / "check.json"
    results.write_new(path, {"run": 1})

    with pytest.raises(results.ResultExistsError) as refused:
        results.write_new(path, {"run": 2})

    assert json.loads(path.read_text(encoding="utf-8")) == {"run": 1}
    assert "check.json" in str(refused.value) and "rename" in str(refused.value)


def test_any_file_in_the_way_is_refused_even_an_empty_one(tmp_path):
    path = tmp_path / "check.json"
    path.write_text("", encoding="utf-8")

    with pytest.raises(results.ResultExistsError):
        results.write_new(path, {"run": 2})

    assert path.read_text(encoding="utf-8") == ""


def test_values_json_cannot_write_are_written_as_the_script_says(tmp_path):
    from datetime import date

    path = tmp_path / "check.json"

    results.write_new(path, {"day": date(2026, 12, 5)}, default=str)

    assert json.loads(path.read_text(encoding="utf-8")) == {"day": "2026-12-05"}


def test_a_refused_result_is_a_file_exists_error():
    assert issubclass(results.ResultExistsError, FileExistsError)


# --- a table through the same door (the owner, 12 Dec 2026, session 3: the control table is "written once through the
# results door") ---------------------------------------------------------------------------------------------------

def test_a_new_table_is_written_as_parquet_and_reads_back_the_same(tmp_path):
    import pandas as pd

    frame = pd.DataFrame({"key": ["AAA", "BBB"], "value": [1.5, None], "commit": ["abc", "abc"]})
    path = tmp_path / "panels" / "table.parquet"

    got = results.write_new_table(path, frame)

    assert got == path
    pd.testing.assert_frame_equal(pd.read_parquet(path), frame)


def test_a_table_that_is_there_already_is_not_written_over(tmp_path):
    import pandas as pd

    path = tmp_path / "table.parquet"
    results.write_new_table(path, pd.DataFrame({"run": [1]}))
    before = path.read_bytes()

    with pytest.raises(results.ResultExistsError, match="never written over"):
        results.write_new_table(path, pd.DataFrame({"run": [2]}))

    assert path.read_bytes() == before


def test_any_file_in_the_way_of_a_table_is_refused_even_an_empty_one(tmp_path):
    import pandas as pd

    path = tmp_path / "table.parquet"
    path.write_bytes(b"")

    with pytest.raises(results.ResultExistsError):
        results.write_new_table(path, pd.DataFrame({"run": [2]}))

    assert path.read_bytes() == b""


def _scripts() -> list[Path]:
    found = sorted(SCRIPTS.glob("*.py"))
    assert len(found) >= 30, "the phase-1 scripts were not found"
    return found


@pytest.mark.parametrize("script", _scripts(), ids=lambda path: path.name)
def test_every_phase_1_script_writes_its_result_through_the_refusing_door(script):
    text = script.read_text(encoding="utf-8")

    assert not re.search(r"\bOUT\.write_text\(", text), "writes its result file directly: it could write over an earlier run"
    if re.search(r"^OUT = ", text, flags=re.MULTILINE):
        assert "results.write_new(OUT, " in text, "has a result file and does not write it through results.write_new"
