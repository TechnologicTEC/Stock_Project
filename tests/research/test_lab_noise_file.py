"""
A run's noise t values, saved so that a noise bar can be computed again (the owner, 24 Dec 2026, on issue 12 of the review of
WS-06). The runs here are the made-up ones of test_lab_harness_registry.py, on 10 and 20 noise features in place of 4,000 and
20,000.
"""
from __future__ import annotations

import json

import numpy as np
import pytest

from research.lab import harness, hook_set, noise_file, placebo, registry, working_copy
from tests.research.test_lab_harness import VALIDATION
from tests.research.test_lab_harness_registry import _RESULTS, _commit_all, _config, _noise, _planted, _small_noise, folder  # noqa: F401  (two fixtures)
from tests.research.test_lab_registered import _git

NAME = "WS06-NOISE_sp500_noise1.json"


def _saved(folder, name: str = NAME) -> dict:  # noqa: F811
    return json.loads((folder.parents[1] / _RESULTS / name).read_text(encoding="utf-8"))


def _bars_of(report: dict) -> dict:
    """{(the row, its level): what the report holds of its noise bar}, read by paths of this test's own."""
    short, out = report["by_horizon"][21], {}
    out["21, every month", "5%"], out["21, every month", "0.5%"] = short["ic"]["both_bars"], short["ic"]["tier_b"]
    out["21, by split: validation", "5%"] = short["by_split"]["validation"]["bars_beside"]
    out["21, incremental", "5%"] = short["incremental"]["ic"]["bars_beside"]
    for hold in (63, 126):
        out[f"{hold}, the fixed offset", "5%"] = report["by_horizon"][hold]["ic"]["non_overlapping"]["both_bars"]
    return out


# --- the form ------------------------------------------------------------------------------------------------------

def test_a_line_of_t_values_reads_back_to_four_decimals_in_its_order_with_its_blanks():
    ts = [1.23456, -0.00004, None, -3.9, 0.0]

    assert noise_file.unpacked(noise_file.packed(ts)) == [1.2346, 0.0, None, -3.9, 0.0]
    assert noise_file.packed(ts) == "12346 0 - -39000 0"


def test_a_runs_number_of_t_values_takes_less_than_a_quarter_of_a_megabyte():
    ts = list(np.random.default_rng(1).standard_t(98, 20_000))
    rows = {"21, every month": ts, **{name: ts[:4000] for name in ("a", "b", "c", "d", "e")}}

    assert 200_000 < len(json.dumps(noise_file.content("WS06-X", "sp500", 1, 6000001, rows, first=4000))) < 250_000


def test_a_bar_of_4000_from_the_file_is_the_bar_to_four_decimals():
    ts = list(np.random.default_rng(2).standard_t(98, 20_000))
    again = noise_file.bars_again(noise_file.content("WS06-X", "sp500", 1, 6000001, {"21, every month": ts}, first=4000))["21, every month"]

    assert again["5%"]["noise_bar"] == pytest.approx(placebo.noise_bar(ts[:4000])["noise_bar"], abs=1e-4)
    assert again["0.5%"]["noise_bar"] == pytest.approx(placebo.noise_bar(ts, 0.005)["noise_bar"], abs=1e-4)
    assert abs(again["5%"]["noise_bar"] - again["0.5%"]["noise_bar"]) > 0.5          # the control: the two levels are not one


# --- a run saves it ------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("universe", ["sp500", "sp400"])
def test_every_noise_bar_of_a_report_is_made_again_from_the_file_beside_it(folder, universe):  # noqa: F811
    report = harness.evaluate(_noise(), _config(VALIDATION, folder, universe=universe))
    saved = _saved(folder, f"WS06-NOISE_{universe}_noise1.json")
    again, bars = noise_file.bars_again(saved), _bars_of(report)

    assert {(row, level) for row, found in again.items() for level in found} == set(bars)          # every row with a noise bar, and no other
    for (row, level), held in bars.items():
        got = again[row][level]
        assert got["noise_bar"] == pytest.approx(held["noise_bar"], abs=1e-4), (row, level)
        assert got["interval"] == pytest.approx(held["noise_bar_interval"], abs=1e-4), (row, level)
        assert (got["features"], got["features_with_a_t"]) == (held["noise_features"], held["noise_features_with_a_t"]), (row, level)
        assert placebo.clears_both(held["t"], held["students_bar"], got["noise_bar"]) is held.get("clears_both", placebo.clears_both(
            held["t"], held["students_bar"], held["noise_bar"])), (row, level)
    assert (saved["entry"], saved["index"], saved["run"], saved["noise_seed"]) == ("WS06-NOISE", universe, 1, report["registered"]["noise_seed"])


def test_the_share_the_fdr_step_reads_is_made_again_too(folder):  # noqa: F811
    report = harness.evaluate(_noise(), _config(VALIDATION, folder))
    ts = noise_file.unpacked(_saved(folder)["t_in_ten_thousandths"]["21, every month"])

    assert len(ts) == report["fdr_input"]["noise_features_with_a_t"] == 20
    assert placebo.share_at_or_beyond(ts, report["fdr_input"]["t"]) == report["fdr_input"]["share_of_noise_at_or_beyond_the_t"]


def test_the_report_names_the_file_with_a_digest_that_a_changed_value_breaks(folder):  # noqa: F811
    report = harness.evaluate(_noise(), _config(VALIDATION, folder))
    named, rows = report["noise_t_values"], _saved(folder)["t_in_ten_thousandths"]

    assert named["file"] == (_RESULTS / NAME).as_posix() and noise_file.digest(rows) == named["sha256_of_the_values"]
    changed = {**rows, "21, incremental": "1" + rows["21, incremental"]}
    assert noise_file.digest(changed) != named["sha256_of_the_values"]
    assert NAME in harness.markdown(report)


def test_the_file_is_the_runs_own_and_no_run_of_its_own(folder):  # noqa: F811
    harness.evaluate(_noise(), _config(VALIDATION, folder))
    repo = folder.parents[1]

    assert (_RESULTS / NAME).as_posix() in working_copy.a_runs_new_files(repo)              # to be committed with the run's others
    assert hook_set.RUN_FILE.fullmatch((_RESULTS / NAME).as_posix())                        # by the short set
    _commit_all(folder)
    assert harness._earlier_reports("WS06-NOISE", "sp500")["count"] == 1
    assert [name for name, _ in registry.runs_of(folder / "ws_06.yaml")] == ["WS06-NOISE_sp500.json", "WS06-NOISE_sp500_record1.json"]


def test_a_file_already_at_its_place_is_refused_before_the_run(folder):  # noqa: F811
    place = folder.parents[1] / _RESULTS / NAME
    place.parent.mkdir(parents=True)
    place.write_text("{}", encoding="utf-8")
    _commit_all(folder)

    with pytest.raises(registry.NotRegistered, match=NAME):
        harness.evaluate(_noise(), _config(VALIDATION, folder))
    assert sorted(path.name for path in place.parent.iterdir()) == [NAME]                   # no record: no run was used
    _git(folder.parents[1], "rm", "-q", (_RESULTS / NAME).as_posix())
    _commit_all(folder)
    assert harness.evaluate(_noise(), _config(VALIDATION, folder))["one_report_per_entry"]["this_run"] == 1


def test_a_tier_b_entry_that_clears_saves_the_same_rows(folder):  # noqa: F811
    """The file is of the noise, whatever the feature shows."""
    harness.evaluate(_planted("WS06-PLANTED"), _config(VALIDATION, folder))

    assert set(_saved(folder, "WS06-PLANTED_sp500_noise1.json")["t_in_ten_thousandths"]) == {
        "21, every month", "21, by split: validation", "21, incremental", "63, the fixed offset", "126, the fixed offset"}
