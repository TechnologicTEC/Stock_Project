"""The controls (PROGRAM.md Section 6.2, item 7; the owner, 12 Dec 2026, session 3): "the four existing factors, scored by
the engine's own code (features/existing), for every month months_in() gives in both indexes, written once through
the results door as a control table, with the commit it was made from inside it. run_settings hands it to every run.
The incremental row regresses out those four."

Made-up names and filings; the engine's own scoring is called as it is (tests/research/test_lab_features.py has the
same names). Nothing here reads a return."""
from __future__ import annotations

import hashlib
from datetime import date

import pandas as pd
import pytest

from research.lab import controls, profiles, results
from research.lab.calendar import Month
from research.lab.features import existing, interface
from tests.research.test_lab_features import _handed
from tests.research.test_rebuild import _pit, _prices, no_fetching  # noqa: F401  (the fixture)

JUNE, JULY = Month("2025-06", date(2025, 6, 2), date(2025, 6, 3)), Month("2025-07", date(2025, 7, 1), date(2025, 7, 2))
MEMBERS = ["AAA", "BBB", "GOOG", "NOPE"]


class _Source:
    """AAA and BBB have a profile; NOPE has none (the engine would put it on the generic curves: it is not scored)."""
    def name(self, key, as_of, entry):
        return {"AAA": _handed("AAA", pit=_pit(1e9, 1.5e8, 1e8), frame=_prices(50, 0.05), raw_times=2.0, as_of=as_of,
                               profile=("Technology / Software", "Software", "Aaa Inc")),
                "BBB": _handed("BBB", pit=_pit(4e9, 2.0e8, 5e8), frame=_prices(20, -0.004), as_of=as_of),
                "NOPE": _handed("NOPE", pit=_pit(2e9, 1.0e8, 2e8), frame=_prices(30, 0.01), as_of=as_of, profile=None)}[key]


def _panel(months=(JUNE, JULY), universe: str = "sp500", members=MEMBERS) -> interface.Panel:
    return interface.Panel(_Source(), list(months), {month.label: list(members) for month in months}, universe=universe)


SOURCES = {"AAA": profiles.PLATFORM, "BBB": profiles.FALLBACK, "NOPE": profiles.NONE}


def _scored(**given) -> pd.DataFrame:
    return controls.score(_panel(**given), profile_source=SOURCES)


# --- scoring: the engine's own code, through features/existing ---------------------------------------------------------

def test_the_control_is_scored_with_the_market_cap_the_existing_score_is_measured_with():
    assert controls.MARKET_CAP == "phase0 fixed" and controls.MARKET_CAP in existing.MARKET_CAPS
    assert controls.FACTORS == ("valuation", "growth", "profitability", "momentum") == existing.FACTORS


def test_every_member_of_every_month_has_one_row_with_the_tables_columns(no_fetching):  # noqa: F811
    table = _scored()

    assert list(table.columns) == list(controls.COLUMNS)
    assert sorted(zip(table["month"], table["key"])) == sorted((month.label, key) for month in (JUNE, JULY) for key in MEMBERS)
    assert set(table["universe"]) == {"sp500"}
    assert dict(zip(table["month"], table["date"])) == {"2025-06": "2025-06-02", "2025-07": "2025-07-01"}      # the day the month is scored on


def test_the_four_values_are_the_existing_scores_own_features_for_that_month(no_fetching):  # noqa: F811
    table = _scored()
    own = existing.features(controls.MARKET_CAP)
    panel = _panel(members=("AAA", "BBB"))                               # the existing score's own features, asked for the two names it scores

    for month in (JUNE, JULY):
        rows = table[table["month"] == month.label].set_index("key")
        for name in controls.FACTORS:
            want = own[name].values(panel.at(month.as_of))
            for key in ("AAA", "BBB"):
                assert rows.loc[key, name] == pytest.approx(want[key]), (month.label, name, key)
    assert table[table["key"].isin(["AAA", "BBB"])][list(controls.FACTORS)].notna().all().all()      # this is not a comparison of blanks


def test_the_engines_own_valuation_is_kept_beside_the_corrected_one_and_differs_where_the_market_cap_does(no_fetching):  # noqa: F811
    rows = _scored(months=(JUNE,)).set_index("key")
    engine = existing.features("engine")["valuation"].values(_panel(months=(JUNE,), members=("AAA", "BBB")).at(JUNE.as_of))

    assert rows.loc["AAA", "valuation_engine"] == pytest.approx(engine["AAA"])
    assert rows.loc["AAA", "valuation_engine"] != rows.loc["AAA", "valuation"]          # AAA's close as traded is twice its adjusted close


def test_a_second_share_class_and_a_name_with_no_profile_have_a_row_and_no_value_and_say_why(no_fetching):  # noqa: F811
    rows = _scored(months=(JUNE,)).set_index("key")

    assert rows.loc["GOOG", "status"] == controls.SECOND_CLASS and rows.loc["NOPE", "status"] == controls.NO_PROFILE
    assert rows.loc[["GOOG", "NOPE"], list(controls.FACTORS)].isna().all().all()
    assert rows.loc["AAA", "status"] == "scored" and rows.loc["AAA", "sector_bucket"] == "Technology / Software"
    assert dict(rows["profile_source"].dropna()) == {"AAA": profiles.PLATFORM, "BBB": profiles.FALLBACK, "NOPE": profiles.NONE}


def test_a_second_share_class_is_never_asked_of_the_source(no_fetching):  # noqa: F811
    asked = []

    class Recording(_Source):
        def name(self, key, as_of, entry):
            asked.append(key)
            return super().name(key, as_of, entry)

    controls.score(interface.Panel(Recording(), [JUNE], {"2025-06": MEMBERS}, universe="sp500"))

    assert sorted(asked) == ["AAA", "BBB", "NOPE"]


def test_progress_is_said_month_by_month(no_fetching):  # noqa: F811
    said = []

    controls.score(_panel(), said=said.append)

    assert len(said) == 2 and "2025-06" in said[0] and "1 of 2" in said[0] and "2 of 2" in said[1]


# --- the table: the commit inside it, written once, read only if it is the file the result names -----------------------

def test_the_commit_it_was_made_from_is_in_every_row(no_fetching):  # noqa: F811
    table = controls.with_commit([_scored(), _scored(universe="sp400")], "abc123")

    assert set(table["commit"]) == {"abc123"} and list(table["universe"].unique()) == ["sp500", "sp400"]
    assert list(table.columns) == [*controls.COLUMNS, "commit"]


def test_the_summary_counts_the_member_months_that_have_all_four_and_each_one(no_fetching):  # noqa: F811
    table = controls.with_commit([_scored()], "abc123")

    got = controls.summary(table)

    assert got["sp500"]["member_months"] == 8 and got["sp500"]["months"] == 2
    assert got["sp500"]["with_all_four"] == 4 and got["sp500"]["share_with_all_four"] == 0.5
    assert got["sp500"]["with_a_value"] == {name: 4 for name in controls.FACTORS}
    assert got["sp500"]["by_status"] == {"scored": 4, controls.SECOND_CLASS: 2, controls.NO_PROFILE: 2}
    assert got["sp500"]["months_where_no_name_has_all_four"] == []
    assert got["sp500"]["first_month"] == "2025-06" and got["sp500"]["last_month"] == "2025-07"


def test_the_table_is_written_once_and_read_back_by_its_hash(no_fetching, tmp_path):  # noqa: F811
    table = controls.with_commit([_scored()], "abc123")
    path = tmp_path / "control_table.parquet"

    written = controls.write(table, path)

    assert written == {"file": "control_table.parquet", "rows": 8, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "commit": "abc123"}
    def plain(frame):                                                   # every blank as None: Parquet hands a blank text back as NaN
        return frame.astype(object).where(frame.notna(), None)

    pd.testing.assert_frame_equal(plain(controls.read(path, sha256=written["sha256"])), plain(table))
    with pytest.raises(results.ResultExistsError):
        controls.write(table, path)


def test_a_table_that_is_not_the_one_the_result_names_is_refused(no_fetching, tmp_path):  # noqa: F811
    path = tmp_path / "control_table.parquet"
    controls.write(controls.with_commit([_scored()], "abc123"), path)

    with pytest.raises(controls.NotTheControlTable, match="is not the file its result names"):
        controls.read(path, sha256="0" * 64)


def test_a_table_that_is_not_there_is_an_error_not_no_controls(tmp_path):
    from research.lab import paths

    with pytest.raises(paths.DataMissingError):
        controls.read(tmp_path / "control_table.parquet", sha256="0" * 64)


# --- the four controls as features ---------------------------------------------------------------------------------------

def test_the_controls_are_four_features_that_give_the_tables_values_for_the_months_names(no_fetching):  # noqa: F811
    table = controls.with_commit([_scored(), _scored(universe="sp400")], "abc123")

    made = controls.features(table, "sp500")

    assert list(made) == list(controls.FACTORS)
    view = _panel().at(JULY.as_of)
    rows = table[(table["universe"] == "sp500") & (table["month"] == "2025-07")].set_index("key")
    for name, feature in made.items():
        got = feature.values(view)
        assert got["AAA"] == pytest.approx(rows.loc["AAA", name]) and got["BBB"] == pytest.approx(rows.loc["BBB", name])
        assert set(got.index) <= set(MEMBERS) and got.reindex(MEMBERS)[["GOOG", "NOPE"]].isna().all()
        assert feature.label.workstream == "phase-1" and name in feature.label.id.lower() and feature.label.inputs == ("the lab's control table",)


def test_a_control_reads_nothing_but_the_table():
    """A control is handed a view and asks it only for the month's names: no name is loaded, so a new feature's run
    pays nothing for scoring the existing factors again."""
    table = pd.DataFrame([{"universe": "sp500", "month": "2025-06", "date": "2025-06-02", "key": "AAA", "valuation": 0.5, "growth": 0.25,
                           "profitability": 0.75, "momentum": float("nan")}])

    class Refusing:
        def name(self, key, as_of, entry):
            raise AssertionError("a control asked the source for a name")

    view = interface.Panel(Refusing(), [JUNE], {"2025-06": ["AAA", "ZZZ"]}, universe="sp500").at(JUNE.as_of)
    made = controls.features(table, "sp500")

    assert made["valuation"].values(view)["AAA"] == 0.5
    assert pd.isna(made["momentum"].values(view)["AAA"])                # a factor with no value stays missing: nothing is filled in
    assert "ZZZ" not in made["valuation"].values(view).index            # a member the table has no row for has no value


def test_a_month_the_table_does_not_hold_is_refused_loudly_not_read_as_no_value(no_fetching):  # noqa: F811
    made = controls.features(controls.with_commit([_scored(months=(JUNE,))], "abc123"), "sp500")

    with pytest.raises(controls.NoControl, match="2025-07-01.*sp500"):
        made["valuation"].values(_panel().at(JULY.as_of))


def test_a_view_of_another_index_is_refused(no_fetching):  # noqa: F811
    made = controls.features(controls.with_commit([_scored()], "abc123"), "sp500")

    with pytest.raises(controls.NoControl, match="sp400"):
        made["growth"].values(_panel(universe="sp400").at(JUNE.as_of))


def test_a_table_with_no_row_of_the_index_gives_no_controls_but_an_error():
    table = pd.DataFrame([{"universe": "sp500", "month": "2025-06", "date": "2025-06-02", "key": "AAA", "valuation": 0.5, "growth": 0.25,
                           "profitability": 0.75, "momentum": 0.1}])

    with pytest.raises(controls.NoControl, match="no row of sp400"):
        controls.features(table, "sp400")


def test_the_labs_own_controls_are_read_from_the_table_the_committed_result_names(no_fetching, tmp_path):  # noqa: F811
    import json

    path = tmp_path / "control_table.parquet"
    written = controls.write(controls.with_commit([_scored()], "abc123"), path)
    result = tmp_path / "control_table.json"
    result.write_text(json.dumps({"table": written}), encoding="utf-8")

    made = controls.from_result(path, result, "sp500")

    assert list(made) == list(controls.FACTORS)
    result.write_text(json.dumps({"table": {**written, "sha256": "1" * 64}}), encoding="utf-8")
    with pytest.raises(controls.NotTheControlTable):
        controls.from_result(path, result, "sp500")
