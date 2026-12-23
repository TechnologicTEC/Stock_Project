"""
The known-null feature and its run script (registry phase-1.yaml,
P1-KNOWN-NULL; the owner, 12 Dec 2026: "one registered known-null feature (pure
noise, registered as a harness check, outside the FDR family), on both
indexes"; "tier A; predicted sign +1; sticky noise").

What must hold: the feature is one number a name, held in every month, and
those numbers are the calibration's own sticky draw from the seed the entry
registers; its Label is the entry's; and the run is the evaluate-factor
skill's step 6, with nothing passed that the harness takes from the
registry.

Made-up months and names. The script is loaded without being run: nothing
here reads a return, and the registry is read as a file, not through git.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pandas as pd
import pytest
import yaml

from research.lab import calendar, calibration, registry
from research.lab.features import interface

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "research" / "workstreams" / "phase-1" / "known_null_run.py"

DAYS = list(pd.bdate_range("2022-06-01", "2023-06-30").date)
MONTHS = calendar.month_grid(DAYS, first="2022-09")[:6]
LABELS = [month.label for month in MONTHS]
NAMES = [f"N{i:02d}" for i in range(30)]
# N29 is a member in the first three months only
MEMBERS = {label: (NAMES if n < 3 else NAMES[:-1]) for n, label in enumerate(LABELS)}


@pytest.fixture(scope="module")
def script():
    spec = importlib.util.spec_from_file_location("known_null_run", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _entry() -> dict:
    data = yaml.safe_load((registry.FOLDER / "phase-1.yaml").read_text(encoding="utf-8"))
    return next(entry for entry in data["harness_checks_added_12_dec_2026"] if entry["id"] == "P1-KNOWN-NULL")


def _values(feature, month) -> pd.Series:
    panel = interface.Panel(None, MONTHS, MEMBERS, universe="sp500")
    return feature.values(panel.at(month.as_of))


def test_the_entry_is_a_harness_check_at_tier_a_with_a_positive_sign_and_seeds_of_its_own():
    entry = _entry()

    assert (entry["harness_check"], entry["tier"], entry["predicted_sign"]) == (True, "A", 1)
    assert registry._whole(entry["noise_seed"]) and registry._whole(entry["feature_seed"]) and entry["noise_seed"] != entry["feature_seed"]
    assert min(entry["noise_seed"], entry["feature_seed"]) > 17_999_999          # above every workstream's range of noise seeds
    paths = sorted(registry.FOLDER.glob("*.yaml"))
    assert registry._held_elsewhere(entry["noise_seed"], entry, paths) == []      # the seed rule of 14 Dec 2026
    assert registry._held_elsewhere(entry["feature_seed"], entry, paths) == []


def test_the_feature_is_one_number_a_name_held_in_every_month(script):
    feature = script.known_null(LABELS, MEMBERS)

    first, later = _values(feature, MONTHS[0]), _values(feature, MONTHS[4])

    assert list(first.index) == NAMES and list(later.index) == NAMES[:-1]          # a name that is no member has no value
    assert first.notna().all() and first.nunique() == len(NAMES)
    assert (later == first[NAMES[:-1]]).all()                                      # sticky: the same number, month after month


def test_its_numbers_are_the_calibrations_sticky_draw_from_the_entrys_feature_seed(script):
    feature = script.known_null(LABELS, MEMBERS)

    drawn = calibration.draw(_entry()["feature_seed"], 1, LABELS, MEMBERS)
    want = dict(zip(drawn.names, drawn.sticky[0]))
    got = _values(feature, MONTHS[1])
    assert {key: float(value) for key, value in got.items()} == {key: float(want[key]) for key in NAMES}


def test_its_label_is_the_registry_entrys(script):
    label = script.known_null(LABELS, MEMBERS).label

    assert label.id == script.ENTRY_ID == _entry()["id"] == "P1-KNOWN-NULL"
    assert label.expected_sign == _entry()["predicted_sign"] == 1
    assert label.workstream == "phase-1" and label.inputs == ("random numbers",)


def test_the_feature_reads_nothing_of_the_panel_but_the_months_names(script):
    """It is handed a panel with no source at all, and gives its values: it reads no price, filing or return."""
    feature = script.known_null(LABELS, MEMBERS)

    assert len(_values(feature, MONTHS[5])) == len(NAMES) - 1


def test_the_run_is_the_skills_step_6_and_passes_nothing_the_harness_takes_from_the_registry():
    text = " ".join(SCRIPT.read_text(encoding="utf-8").split())

    assert "settings = run_settings.for_index(index)" in text
    assert 'config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source())' in text
    assert "report = harness.evaluate(feature, config)" in text and "harness.write(report," in text
    code = text.split('"""', 2)[2]                                                 # the script without its docstring
    for by_hand in ("noise_seed=", "tier_b=", "noise_blocks=", "noise_block=", "tier_b_blocks=", "controls=", "horizons=", "registry_folder="):
        assert by_hand not in code, by_hand
    assert "working_copy.require_clean(" in code and "with pull.no_network():" in code and "guard.use_scratch(" in code
    assert str(_entry()["noise_seed"]) not in text and str(_entry()["feature_seed"]) not in text    # the seeds are the entry's, read from it


# --- the summary the script writes beside the two reports ------------------------------------------------------------
# The script is run ONCE on the real returns, so what it does with a report is tried here first, on a report the harness
# makes under "new_feature" from a made-up registry (the world and the registry of test_lab_harness_registry.py).

from tests.research.test_lab_harness_registry import _config, _noise, _small_noise, folder, written_by_evaluate  # noqa: E402, F401  (the two fixtures)
from tests.research.test_lab_harness import VALIDATION  # noqa: E402


class _Settings:
    not_loaded = {"N99": "FileNotFoundError: made up"}


def test_the_summary_of_a_report_holds_its_verdict_and_can_be_written_as_json(script, folder, tmp_path):  # noqa: F811
    import json

    from research.lab import harness

    report = harness.evaluate(_noise("P1-NULL"), _config(VALIDATION, folder))                # the four holds (6.2)
    files = written_by_evaluate(report, folder)                   # since 20 Dec 2026 evaluate writes a new feature's report (2a)

    got = script.summary(report, _Settings(), 12.34, files)

    assert got["verdict_at_the_registered_tier"] == report["verdict_at_the_registered_tier"] and got["verdict_at_the_registered_tier"]["reads"]
    assert got["registered"]["harness_check"] is True and got["fdr_input"]["outside_the_family"] is True
    assert got["report"] == ["P1-NULL_sp500.json", "P1-NULL_sp500.md"] and got["seconds"] == 12.3
    assert got["headline_at_21_trading_days"]["mean_ic"] == report["by_horizon"][21]["ic"]["mean"]
    assert got["headline_at_21_trading_days"]["tier_b"]["noise_features"] == 20
    assert list(got["sign_rows"]) == ["validation"] and got["sign_rows"]["validation"]["holds"] in (True, False)
    # The first check's own run (12 Dec 2026, session 2) had no controls, as its result file records. Since session 4
    # the harness refuses a new feature's run without the lab's four, so a report made today carries them.
    assert got["incremental"]["controls"] == ["valuation", "growth", "profitability", "momentum"] and got["incremental"]["ic"] is not None
    assert list(got["fixed_offset_verdicts"]) == [63, 126] and got["fixed_offset_verdicts"][63]["clears_both"] in (True, False)
    assert got["names_the_door_refused"] == {"N99": "FileNotFoundError: made up"}
    assert got["stamp"] is None and got["may_be_recorded_as_tested"] is True
    saved = json.loads(json.dumps(harness._plain({"indexes": {"sp500": got}})))    # as the script writes it
    assert saved["indexes"]["sp500"]["verdict_at_the_registered_tier"]["reads"] == got["verdict_at_the_registered_tier"]["reads"]
    assert saved["indexes"]["sp500"]["months"]["21"] == {"counted": 8, "dropped": {}}


@pytest.mark.parametrize("universe", ["sp500", "sp400"])
def test_a_registered_features_run_at_the_labs_four_holds_is_made_written_and_summarised(script, folder, tmp_path, universe):  # noqa: F811
    """The run as the script makes it, on made-up closes: the four holds, no controls, every bar switched on, either
    index. Seventeen months to May 2024, so that the longer holds drop months at the boundary as the real run's do."""
    import json

    from research.lab import harness
    from tests.research.test_lab_harness import _months

    months = _months("2023-01", 17)
    report = harness.evaluate(_noise("P1-NULL"), _config(months, folder, universe=universe))   # the four holds: the lab's own (6.2)
    files = written_by_evaluate(report, folder)                   # named by the harness: P1-NULL_<index> (4.5); written by evaluate (2a)

    got = script.summary(report, _Settings(), 1.0, files)

    assert sorted(report["by_horizon"]) == [21, 63, 126, 252] and sorted(got["mean_ic_by_hold"]) == [21, 63, 126, 252]
    text = files[1].read_text(encoding="utf-8")
    if universe == "sp500":
        assert got["verdict_at_the_registered_tier"]["reads"] in ("not shown", "clears both bars")
        assert "## Registered, and the verdict at the registered tier" in text
    else:
        # SINCE SESSION 3 OF 12 DEC 2026 the S&P 400's report gives the S&P 400's clause and no verdict at the tier (the owner).
        # The script ran before that and is not run again; its summary still carries the report's own key, now empty there.
        assert got["verdict_at_the_registered_tier"] is None and "## Registered, and the S&P 400's clause" in text
    assert set(got["fixed_offset_verdicts"]) <= {63, 126} and 63 in got["fixed_offset_verdicts"]
    assert (got["fdr_input"]["p"] is None) is (universe == "sp400")
    assert got["over_spy_at_21"] is not None and got["factor_exposure_computed"] is False
    assert "### Tier B: both bars at 0.5%" in text
    assert json.loads(files[0].read_text(encoding="utf-8"))["registered"]["id"] == "P1-NULL"
    json.dumps(harness._plain({"indexes": {universe: got}}))
