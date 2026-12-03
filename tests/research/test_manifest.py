"""
Raw-data manifests (PROGRAM.md Section 9: every raw download is cached once with
its source, date pulled, query and row count). A number in a report has to be
traceable to a file that provably has not changed since it was pulled.
"""
from __future__ import annotations

import json
from datetime import date, datetime, timezone
from decimal import Decimal

import pytest

from research.lab0 import manifest

PULLED = datetime(2026, 12, 2, 5, 30, 0, tzinfo=timezone.utc)


def test_rows_are_written_one_json_object_per_line_and_read_back_the_same(tmp_path):
    rows = [{"cache_key": "leaderboard:sp500", "value_json": '{"rows": []}'},
            {"cache_key": "leaderboard:sp400", "value_json": '{"rows": [1]}'}]

    entry = manifest.write_rows(tmp_path, "leaderboard", rows, query="select ... like 'leaderboard:%'")

    assert entry == {"file": "leaderboard.jsonl", "rows": 2,
                     "query": "select ... like 'leaderboard:%'"}
    lines = (tmp_path / "leaderboard.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(line) for line in lines] == rows
    assert manifest.read_rows(tmp_path, "leaderboard") == rows


def test_database_types_survive_as_text_rather_than_failing_the_copy(tmp_path):
    rows = [{"decided_at": datetime(2026, 9, 1, 21, 45, 3), "date": date(2026, 9, 1),
             "notional": Decimal("633.33"), "qty": None}]

    manifest.write_rows(tmp_path, "bot_decisions", rows, query="q")

    assert manifest.read_rows(tmp_path, "bot_decisions") == [
        {"decided_at": "2026-09-01T21:45:03", "date": "2026-09-01", "notional": "633.33", "qty": None}]


def test_the_manifest_records_source_time_query_rows_size_and_hash(tmp_path):
    (tmp_path / "a.jsonl").write_bytes(b'{"x": 1}\n')
    entries = [{"file": "a.jsonl", "rows": 1, "query": "select x from t"}]

    path = manifest.record(tmp_path, source="production api_cache (read-only)",
                           entries=entries, pulled_at=PULLED)

    assert path == tmp_path / "MANIFEST.json"
    assert json.loads(path.read_text(encoding="utf-8")) == {
        "source": "production api_cache (read-only)",
        "pulled_at": "2026-12-02T05:30:00+00:00",
        "files": [{
            "file": "a.jsonl", "rows": 1, "query": "select x from t", "bytes": 9,
            # sha256 of the 9 bytes b'{"x": 1}\n', from hashlib in a separate shell
            "sha256": "936353965b4ba9180e3acb781d81aa634390ac95fd2874a9cbc4c4846b49fbd4",
        }],
    }


def test_a_listed_file_that_is_missing_stops_the_manifest(tmp_path):
    with pytest.raises(manifest.ManifestError):
        manifest.record(tmp_path, source="s", pulled_at=PULLED,
                        entries=[{"file": "never_written.jsonl", "rows": 0, "query": "q"}])


def test_a_data_file_nobody_listed_stops_the_manifest(tmp_path):
    """An unlisted file is data with no recorded source: exactly what a manifest
    is there to prevent."""
    (tmp_path / "a.jsonl").write_bytes(b"{}\n")
    (tmp_path / "stray.jsonl").write_bytes(b"{}\n")

    with pytest.raises(manifest.ManifestError) as stopped:
        manifest.record(tmp_path, source="s", pulled_at=PULLED,
                        entries=[{"file": "a.jsonl", "rows": 1, "query": "q"}])

    assert "stray.jsonl" in str(stopped.value)


def test_verify_is_clean_for_untouched_files(tmp_path):
    entry = manifest.write_rows(tmp_path, "a", [{"x": 1}], query="q")
    manifest.record(tmp_path, source="s", entries=[entry], pulled_at=PULLED)

    assert manifest.verify(tmp_path) == []


def test_verify_names_a_file_changed_after_it_was_recorded(tmp_path):
    entry = manifest.write_rows(tmp_path, "a", [{"x": 1}], query="q")
    manifest.record(tmp_path, source="s", entries=[entry], pulled_at=PULLED)
    (tmp_path / "a.jsonl").write_text('{"x": 2}\n', encoding="utf-8")

    problems = manifest.verify(tmp_path)

    assert len(problems) == 1 and "a.jsonl" in problems[0]


def test_verify_names_a_file_that_has_gone_and_one_that_appeared(tmp_path):
    entry = manifest.write_rows(tmp_path, "a", [{"x": 1}], query="q")
    manifest.record(tmp_path, source="s", entries=[entry], pulled_at=PULLED)
    (tmp_path / "a.jsonl").unlink()
    (tmp_path / "b.jsonl").write_text("{}\n", encoding="utf-8")

    problems = manifest.verify(tmp_path)

    assert any("a.jsonl" in p for p in problems)
    assert any("b.jsonl" in p for p in problems)


def test_a_folder_with_no_manifest_is_a_problem_not_a_pass(tmp_path):
    (tmp_path / "a.jsonl").write_text("{}\n", encoding="utf-8")

    assert manifest.verify(tmp_path) != []
