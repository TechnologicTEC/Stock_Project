"""
The two tables the lab gives a feature (the owner, 23 Dec 2026, his ruling 7 on
WS-06's places): "The lab gives features two ready-made tables, each held to
its hash: SIC codes, and SPY's closes. They need no request. The SIC table
carries limit WS00-L1 into the report. For SPY use the series that WS-06's
candidate_shapes.py used". Made-up files only.
"""
from __future__ import annotations

import hashlib
import json
from datetime import date

import pandas as pd
import pytest

from research.lab import feature_tables, paths
from research.lab.features import interface

AS_OF = {"2022-01": date(2021, 12, 31), "2022-02": date(2022, 1, 31)}


def _universe(tmp_path, rows=(("2022-01", "AAA", "3826"), ("2022-01", "BBB", None), ("2022-02", "AAA", "100"), ("2022-02", "BBB", "6021"))):
    path = tmp_path / "universe_sp500.parquet"
    pd.DataFrame(rows, columns=["month", "ticker", "sic"]).assign(sector="Tech").to_parquet(path)
    return path


def _record(tmp_path, path, **changes):
    result = tmp_path / "feature_tables.json"
    named = {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), **changes}
    result.write_text(json.dumps({"sic_codes": {"sp500": named}}), encoding="utf-8")
    return result


def test_the_sic_table_has_one_row_a_member_month_dated_the_day_the_month_is_scored_on(tmp_path):
    path = _universe(tmp_path)

    got = feature_tables.sic_codes(path, _record(tmp_path, path), "sp500", AS_OF)

    assert got.frame.to_dict("records") == [
        {"date": date(2021, 12, 31), "key": "AAA", "sic": "3826"},
        {"date": date(2022, 1, 31), "key": "AAA", "sic": "0100"},                    # four digits, as SEC writes them
        {"date": date(2022, 1, 31), "key": "BBB", "sic": "6021"}]                    # BBB has no code in January: no row, not a guess


def test_the_sic_table_says_its_file_its_hash_and_limit_ws00_l1(tmp_path):
    path = _universe(tmp_path)

    about = feature_tables.sic_codes(path, _record(tmp_path, path), "sp500", AS_OF).about

    assert (about["name"], about["file"], about["sha256"]) == ("sic_codes", path.name, hashlib.sha256(path.read_bytes()).hexdigest())
    assert about["rows"] == 3 and about["member_months_with_no_code"] == 1
    assert "WS00-L1" in about["limit"] and "today's" in about["limit"] and "applied to the past" in about["limit"]


def test_a_file_that_is_not_the_one_the_record_names_is_refused(tmp_path):
    path = _universe(tmp_path)
    result = _record(tmp_path, path)
    _universe(tmp_path, rows=(("2022-01", "AAA", "9999"),))                         # the file changed after its hash was recorded

    with pytest.raises(feature_tables.NotTheLabsTable, match="universe_sp500.parquet is not the file its record names"):
        feature_tables.sic_codes(path, result, "sp500", AS_OF)


def test_a_file_or_a_record_that_is_not_there_is_an_error_and_so_is_an_index_the_record_lacks(tmp_path):
    path = _universe(tmp_path)
    result = _record(tmp_path, path)

    with pytest.raises(paths.DataMissingError):
        feature_tables.sic_codes(tmp_path / "none.parquet", result, "sp500", AS_OF)
    with pytest.raises(paths.DataMissingError):
        feature_tables.sic_codes(path, tmp_path / "none.json", "sp500", AS_OF)
    with pytest.raises(feature_tables.NotTheLabsTable, match="names no table of SIC codes for the sp400"):
        feature_tables.sic_codes(path, result, "sp400", AS_OF)


def test_a_month_the_index_does_not_have_is_an_error_not_a_row_left_out(tmp_path):
    path = _universe(tmp_path, rows=(("2030-01", "AAA", "3826"),))

    with pytest.raises(feature_tables.NotTheLabsTable, match="2030-01"):
        feature_tables.sic_codes(path, _record(tmp_path, path), "sp500", AS_OF)


def test_spys_table_is_the_series_it_is_handed_and_says_that_dividends_are_in_it(tmp_path):
    closes = pd.Series([400.0, 401.5], index=[date(2021, 12, 30), date(2021, 12, 31)])
    result = tmp_path / "spy_series.json"
    result.write_text(json.dumps({"passes": True, "files": {"all": {"file": "SPY.json", "sha256": "ab" * 32}}}), encoding="utf-8")

    got = feature_tables.spy_closes(closes, result)

    assert got.frame.to_dict("records") == [{"date": date(2021, 12, 30), "close": 400.0}, {"date": date(2021, 12, 31), "close": 401.5}]
    assert (got.about["name"], got.about["file"], got.about["sha256"], got.about["rows"]) == ("spy_closes", "SPY.json", "ab" * 32, 2)
    assert "dividends are in it" in got.about["limit"] and "never its level" in got.about["limit"]


def test_a_view_cuts_both_tables_at_its_day(tmp_path):
    """They come in by the one way new data comes in: nothing of the interface is changed for them."""
    from research.lab import calendar

    path = _universe(tmp_path)
    sic = feature_tables.sic_codes(path, _record(tmp_path, path), "sp500", AS_OF).frame
    result = tmp_path / "spy_series.json"
    result.write_text(json.dumps({"passes": True, "files": {"all": {"file": "SPY.json", "sha256": "ab" * 32}}}), encoding="utf-8")
    spy = feature_tables.spy_closes(pd.Series([400.0, 401.5, 399.0], index=[date(2021, 12, 30), date(2021, 12, 31), date(2022, 1, 3)]), result).frame
    month = calendar.Month("2022-01", date(2021, 12, 31), date(2022, 1, 3))
    panel = interface.Panel(None, [month], {"2022-01": ["AAA", "BBB"]}, universe="sp500", tables={"sic_codes": sic, "spy_closes": spy})

    view = panel.at(month.as_of)

    assert list(view.table("sic_codes")["key"]) == ["AAA"] and list(view.table("spy_closes")["close"]) == [400.0, 401.5]


def test_the_names_of_the_two_tables_and_where_their_record_is_kept():
    assert feature_tables.NAMES == ("sic_codes", "spy_closes")
    assert feature_tables.RESULT.name == "feature_tables.json" and feature_tables.RESULT.parent.name == "results"


def test_the_committed_record_names_both_indexes_files_by_their_hashes():
    named = json.loads(feature_tables.RESULT.read_text(encoding="utf-8"))["sic_codes"]

    assert {index: one["file"] for index, one in named.items()} == {"sp500": "universe_sp500.parquet", "sp400": "universe_sp400.parquet"}
    assert all(len(one["sha256"]) == 64 for one in named.values())
