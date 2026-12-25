"""The second known-null feature and its run script (registry phase-1.yaml, P1-KNOWN-NULL-2; the owner, 12 Dec 2026,
session 3: "One new registered harness check, P1-KNOWN-NULL-2: sticky noise, tier A, sign +1, its own id and seeds,
outside the FDR family. Run once on both indexes from a fresh worktree. Bring me its two reports with all ten
metrics filled, and the time. If one evaluation on both indexes takes over 15 minutes, say where the time goes.").

What must hold: the feature is one number a name from the entry's own seed; the run is the skill's step 6 with
nothing passed by hand; the script says, metric by metric, whether a report has all ten of Section 6.2; and its
stopwatch times the harness's larger steps without changing a figure.

Made-up months, names and closes. The script is loaded without being run: nothing here reads a real return."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest
import yaml

from research.lab import calendar, calibration, harness, placebo, registry, returns, stats
from research.lab.features import interface
from tests.research.test_lab_harness import DAYS as WORLD_DAYS, FACTOR_SOURCE, VALIDATION
from tests.research.test_lab_harness_registry import _commit_all, _config, _noise, _small_noise, _the_run, folder, written_by_evaluate  # noqa: F401  (the two fixtures)

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "research" / "workstreams" / "phase-1" / "known_null_2_run.py"

DAYS = list(pd.bdate_range("2022-06-01", "2023-06-30").date)
MONTHS = calendar.month_grid(DAYS, first="2022-09")[:6]
LABELS = [month.label for month in MONTHS]
NAMES = [f"N{i:02d}" for i in range(30)]
MEMBERS = {label: (NAMES if n < 3 else NAMES[:-1]) for n, label in enumerate(LABELS)}      # N29 is a member in the first three months only
FACTOR_DAYS = {day: {"Mkt-RF": 0.1, "SMB": 0.05 * (i % 3)} for i, day in enumerate(WORLD_DAYS)}


@pytest.fixture(scope="module")
def script():
    spec = importlib.util.spec_from_file_location("known_null_2_run", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _entries() -> dict:
    data = yaml.safe_load((registry.FOLDER / "phase-1.yaml").read_text(encoding="utf-8"))
    return {entry["id"]: entry for block in data.values() if isinstance(block, list) for entry in block if isinstance(entry, dict) and "id" in entry}


def _entry() -> dict:
    return _entries()["P1-KNOWN-NULL-2"]


FOUR = ["valuation", "growth", "profitability", "momentum"]          # the lab's four controls, from the control table


def _values(feature, month) -> pd.Series:
    return feature.values(interface.Panel(None, MONTHS, MEMBERS, universe="sp500").at(month.as_of))


EVERYTHING = dict(factor_days=FACTOR_DAYS, factor_source=FACTOR_SOURCE)


def _full(folder, universe: str = "sp500") -> dict:  # noqa: F811
    """A report with everything the skill's call now carries: the four controls from a (made-up) control table, which
    `_config` hands with nothing asked, SPY's closes and a factor table with its date. Since 14 Dec 2026 (6.2) each is
    what the lab's own settings hold (`lab`), on the four holds. The run is made once in a process, and each test gets its
    report and its files as evaluate leaves them (`_the_run`)."""
    return _the_run(folder, "P1-NULL", universe, lab=EVERYTHING, kept_as="with factors")


def _made_here(folder, **changes) -> dict:  # noqa: F811
    """The same run, made for this test alone: `changes` change what the lab's settings hold."""
    return harness.evaluate(_noise("P1-NULL"), _config(VALIDATION, folder, lab={**EVERYTHING, **changes}))


# --- the entry and the feature -----------------------------------------------------------------------------------------

def test_the_entry_is_a_harness_check_at_tier_a_with_a_positive_sign_and_seeds_of_its_own():
    entry, first = _entry(), _entries()["P1-KNOWN-NULL"]

    assert (entry["harness_check"], entry["tier"], entry["predicted_sign"]) == (True, "A", 1)
    assert registry._whole(entry["noise_seed"]) and registry._whole(entry["feature_seed"])
    assert len({entry["noise_seed"], entry["feature_seed"], first["noise_seed"], first["feature_seed"]}) == 4      # none is the first check's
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


def test_its_numbers_are_the_calibrations_sticky_draw_from_its_own_feature_seed_not_the_first_checks(script):
    feature = script.known_null(LABELS, MEMBERS)

    drawn = calibration.draw(_entry()["feature_seed"], 1, LABELS, MEMBERS)
    want = dict(zip(drawn.names, drawn.sticky[0]))
    got = _values(feature, MONTHS[1])
    assert {key: float(value) for key, value in got.items()} == {key: float(want[key]) for key in NAMES}
    other = calibration.draw(_entries()["P1-KNOWN-NULL"]["feature_seed"], 1, LABELS, MEMBERS)
    assert [float(value) for value in other.sticky[0]] != [float(value) for value in drawn.sticky[0]]


def test_its_label_is_the_registry_entrys(script):
    label = script.known_null(LABELS, MEMBERS).label

    assert label.id == script.ENTRY_ID == _entry()["id"] == "P1-KNOWN-NULL-2"
    assert label.expected_sign == _entry()["predicted_sign"] == 1
    assert label.workstream == "phase-1" and label.inputs == ("random numbers",)


# --- the run: the skill's step 6, nothing by hand ----------------------------------------------------------------------

def test_the_run_is_the_skills_step_6_and_passes_nothing_by_hand(script):
    text = " ".join(SCRIPT.read_text(encoding="utf-8").split())

    assert "settings = run_settings.for_index(index)" in text
    assert 'config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source())' in text
    assert "report = harness.evaluate(feature, config)" in text and "harness.write(report," in text
    code = text.split('"""', 2)[2]                                                 # the script without its docstring
    for by_hand in ("noise_seed=", "tier_b=", "noise_blocks=", "noise_block=", "tier_b_blocks=", "controls=", "horizons=", "registry_folder=",
                    "spy_closes=", "factor_days=", "factor_source="):
        assert by_hand not in code, by_hand
    assert "working_copy.require_clean(" in code and "with pull.no_network():" in code and "guard.use_scratch(" in code
    assert "results.write_new(OUT, " in code and script.OUT.name == "known_null_2_run.json"
    assert str(_entry()["noise_seed"]) not in text and str(_entry()["feature_seed"]) not in text    # the seeds are the entry's, read from it


# --- all ten metrics of Section 6.2 ------------------------------------------------------------------------------------

def test_a_report_with_controls_spy_and_factors_has_all_ten_metrics(script, folder):  # noqa: F811
    report = _full(folder)
    got = script.ten_metrics(report)

    assert list(got) == list(script.METRICS) and len(got) == 10
    assert all(one["filled"] for one in got.values()), {name: one for name, one in got.items() if not one["filled"]}
    # the four holds since 14 Dec 2026 (6.2): SPY's return on every month each hold counts
    assert got["4. long-only top quintile, over the universe and over SPY"]["dates_with_spy"] == {
        hold: report["by_horizon"][hold]["months"]["counted"] for hold in (21, 63, 126, 252)}
    assert got["7. incremental value"]["controls"] == FOUR and got["7. incremental value"]["dates"][21] == 8
    assert got["10. exposure to the known factors"]["factors"] == ["Mkt-RF", "SMB"]
    assert got["10. exposure to the known factors"]["downloaded_utc"] == FACTOR_SOURCE["downloaded_utc"]


@pytest.mark.parametrize("without, metric", [(None, "7. incremental value"),
                                             ({"factor_days": None, "factor_source": None}, "10. exposure to the known factors"),
                                             ({"spy_closes": None}, "4. long-only top quintile, over the universe and over SPY")])
def test_a_report_made_without_one_of_the_three_says_which_metric_is_empty(script, folder, without, metric):  # noqa: F811
    if without is None:
        # Since 12 Dec 2026, session 4, the harness refuses a new feature's run with no controls, so no such report can be
        # made. The row is blanked in a whole report, as a report of the first known-null check has it.
        report = _full(folder)
        for part in report["by_horizon"].values():
            part["incremental"] = {"controls": [], "ic": None}
    else:
        report = _made_here(folder, **without)

    got = script.ten_metrics(report)

    assert [name for name, one in got.items() if not one["filled"]] == [metric]


# --- the summary, and the stopwatch ------------------------------------------------------------------------------------

class _Settings:
    not_loaded = {}


def test_the_summary_gives_the_sp500_its_verdict_and_the_sp400_its_clause(script, folder, tmp_path):  # noqa: F811
    for universe in ("sp500", "sp400"):
        report = _full(folder, universe)
        files = written_by_evaluate(report, folder)               # since 20 Dec 2026 evaluate writes a new feature's report (2a)

        got = script.summary(report, _Settings(), 12.34, files, {"seconds_in_evaluate": 10.0})

        assert (got["verdict_at_the_registered_tier"] is None) is (universe == "sp400")
        assert (got["the_sp400s_clause"] is None) is (universe == "sp500")
        assert got["all_ten_metrics_filled"] is True and len(got["ten_metrics"]) == 10
        assert got["incremental_at_21"]["controls"] == FOUR and got["incremental_at_21"]["in_the_predicted_direction"] in (True, False)
        assert got["over_spy_by_hold"][21] is not None and got["factor_exposure"]["computed"] is True
        assert got["report"] == [f"P1-NULL_{universe}.json", f"P1-NULL_{universe}.md"] and got["seconds"] == 12.3
        assert got["where_the_time_went"] == {"seconds_in_evaluate": 10.0}
        json.dumps(harness._plain({"indexes": {universe: got}}))                   # as the script writes it
        assert isinstance(script.headline(universe, got), str) and universe in script.headline(universe, got)


def test_the_stopwatch_times_the_harness_larger_steps_and_changes_no_figure(script, folder):  # noqa: F811
    plain = _full(folder)
    before = (returns.for_members, placebo.sticky_row_ts, placebo.sticky_ts, placebo.ics_of, stats.residual)
    harness._RUNS.clear()           # the two runs stand for two processes: one report per entry (4.5) would refuse the second
    # ... and so would the first run's record, report and noise t values (2a): they are moved aside and committed
    repo = folder.parents[1]
    for path in written_by_evaluate(plain, folder) + (repo / plain["one_report_per_entry"]["record"], repo / plain["noise_t_values"]["file"]):
        path.rename(path.with_name(path.name.replace("_sp500", "_sp500_put_aside")))
    _commit_all(folder)

    with script.Stopwatch() as watch:
        timed = _made_here(folder)
    got = watch.read(total=5.0)

    assert (returns.for_members, placebo.sticky_row_ts, placebo.sticky_ts, placebo.ics_of, stats.residual) == before     # put back
    assert json.dumps(harness._plain(timed["by_horizon"]), sort_keys=True) == json.dumps(harness._plain(plain["by_horizon"]), sort_keys=True)
    assert timed["factor_exposure"] == plain["factor_exposure"]
    top = got["by_step"]
    assert any(name.startswith("returns through the door") for name in top)
    assert any("the rows at 21 trading days" in name for name in top) and any("Tier B" in name for name in top)
    assert any("fixed offset" in name and "63" in name for name in top)
    assert all(seconds >= 0 for seconds in top.values()) and got["seconds_in_evaluate"] == 5.0
    # each step's seconds are rounded to a tenth for the summary, so the rest agrees to a tenth a step
    assert got["the_rest_of_the_harness"] == pytest.approx(5.0 - sum(top.values()), abs=0.1 * (len(top) + 1))
    assert any("beyond the controls" in name for name in got["inside_a_step"])     # the incremental row's noise, inside the rows' step


def test_the_stopwatch_puts_everything_back_when_the_run_stops_with_an_error(script):
    before = (returns.for_members, placebo.sticky_row_ts, placebo.sticky_ts, placebo.ics_of, stats.residual)

    with pytest.raises(RuntimeError, match="stopped"):
        with script.Stopwatch():
            raise RuntimeError("stopped")

    assert (returns.for_members, placebo.sticky_row_ts, placebo.sticky_ts, placebo.ics_of, stats.residual) == before
