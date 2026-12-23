"""The new harness check of session C2, P1-KNOWN-NULL-3: a third known-null feature through the FINISHED harness, once,
on both indexes, to see the finished report (registry phase-1.yaml, harness_checks_added_14_dec_2026_session_c2).
The owner's words, 14 Dec 2026, for session C2: "the new harness check, registered, then run once from a fresh worktree on
the finished code".

What must hold: the entry is a harness check with seeds of its own, written nowhere else in the registry files and
outside every workstream's range (his word of 14 Dec: it does not use 20,261,202); the feature is one number a name
from the entry's own feature seed; the run is the skill's steps 6 and 7 with nothing passed by hand and no name given to
harness.write; and the script says, part by part, whether a report holds what the fixes of 14 Dec built.

Made-up months, names and closes. The script is loaded without being run: nothing here reads a real return."""
from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path

import pytest
import yaml

from research.lab import calibration, harness, registry, working_copy
from tests.research.test_known_null_2_run import LABELS, MEMBERS, MONTHS, NAMES, _full, _values
from tests.research.test_lab_harness_registry import _small_noise, folder, written_by_evaluate  # noqa: F401  (the two fixtures)
from tests.research.test_lab_registered import _git

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "research" / "workstreams" / "phase-1" / "known_null_3_run.py"
ENTRY_ID = "P1-KNOWN-NULL-3"


@pytest.fixture(scope="module")
def script():
    spec = importlib.util.spec_from_file_location("known_null_3_run", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _entries() -> dict:
    data = yaml.safe_load((registry.FOLDER / "phase-1.yaml").read_text(encoding="utf-8"))
    return {entry["id"]: entry for block in data.values() if isinstance(block, list) for entry in block if isinstance(entry, dict) and "id" in entry}


def _entry() -> dict:
    return _entries()[ENTRY_ID]


# --- the entry ---------------------------------------------------------------------------------------------------------

def test_the_entry_is_a_harness_check_at_tier_a_with_a_positive_sign():
    entry = _entry()

    assert (entry["harness_check"], entry["tier"], entry["predicted_sign"]) == (True, "A", 1)


def test_its_seeds_are_its_own_and_outside_every_workstreams_range():
    entry = _entry()
    seeds = (entry["noise_seed"], entry["feature_seed"])

    assert all(registry._whole(seed) for seed in seeds) and len(set(seeds)) == 2
    # ws_XX.yaml gives XX,000,001 to XX,999,999 for XX from 00 to 99: every workstream's range is under 100,000,000
    assert min(seeds) > 99_999_999
    assert 20_261_202 not in seeds                                                   # his word of 14 Dec 2026
    paths = sorted(registry.FOLDER.glob("*.yaml"))
    for seed in seeds:
        assert registry._held_elsewhere(seed, entry, paths) == []                    # the seed rule of 14 Dec 2026
        written = sum(path.read_text(encoding="utf-8").count(str(seed)) + path.read_text(encoding="utf-8").count(f"{seed:,}") for path in paths)
        assert written == 1, f"{seed} is written {written} times in the registry files: once, in its own field"


def test_it_was_registered_before_the_run_and_reads_so():
    entry = _entry()

    assert entry["status"] == "pre-registered" or entry["status"].startswith("tested (")
    assert entry["n_variants_tried"] == 1


# --- the feature ---------------------------------------------------------------------------------------------------------

def test_the_feature_is_the_sticky_draw_from_its_own_feature_seed(script):
    feature = script.known_null(LABELS, MEMBERS)

    drawn = calibration.draw(_entry()["feature_seed"], 1, LABELS, MEMBERS)
    want = dict(zip(drawn.names, drawn.sticky[0]))
    first, later = _values(feature, MONTHS[0]), _values(feature, MONTHS[4])
    assert {key: float(value) for key, value in first.items()} == {key: float(want[key]) for key in NAMES}
    assert (later == first[NAMES[:-1]]).all()                                       # one number a name, month after month


def test_its_label_is_the_registry_entrys(script):
    label = script.known_null(LABELS, MEMBERS).label

    assert label.id == script.ENTRY_ID == ENTRY_ID
    assert label.expected_sign == _entry()["predicted_sign"] == 1
    assert label.workstream == "phase-1" and label.inputs == ("random numbers",)


# --- the run: the skill's steps 6 and 7, nothing by hand ------------------------------------------------------------------

def test_the_run_is_the_skills_steps_6_and_7_and_passes_nothing_by_hand(script):
    text = " ".join(SCRIPT.read_text(encoding="utf-8").split())
    code = text.split('"""', 2)[2]                                                  # the script without its docstring

    assert "settings = run_settings.for_index(index)" in code
    assert 'config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source())' in code
    assert "report = harness.evaluate(feature, config)" in code
    assert "harness.write(report, RESULTS)" in code                               # no name: the harness names it (4.5)
    for by_hand in ("noise_seed=", "tier_b=", "noise_blocks=", "noise_block=", "tier_b_blocks=", "controls=", "horizons=", "registry_folder=",
                    "spy_closes=", "factor_days=", "factor_source=", "run=", "dataclasses", "harness.Config("):
        assert by_hand not in code, by_hand
    assert "working_copy.require_clean(" in code and "with pull.no_network():" in code and "guard.use_scratch(" in code
    assert "results.write_new(out_path, " in code and script.out_for("sp400").name == "known_null_3_run_sp400.json"
    assert str(_entry()["noise_seed"]) not in text and str(_entry()["feature_seed"]) not in text    # the seeds are the entry's


# --- each index a run of its own (the owner, 14 Dec 2026, session C3: "The run script takes the index; the session runs it
# for the S&P 500, commits that report (the hook is the check), then runs it for the S&P 400 and commits that.") ----------

def test_the_run_script_takes_one_index_and_runs_no_loop_over_both(script):
    code = " ".join(SCRIPT.read_text(encoding="utf-8").split()).split('"""', 2)[2]

    assert "for index in run_settings.INDEXES" not in code
    assert script.index_from(["sp400"]) == "sp400" and script.index_from(["sp500"]) == "sp500"
    for wrong in ([], ["sp600"], ["sp500", "sp400"]):
        with pytest.raises(SystemExit, match="one index"):
            script.index_from(wrong)


def test_each_index_has_its_own_summary_file(script):
    assert script.out_for("sp500").name == "known_null_3_run_sp500.json" and script.out_for("sp400").parent == script.RESULTS


# --- the finished report, part by part --------------------------------------------------------------------------------------

PARTS = ("4.4 the commit of a clean working copy", "4.5 its own name, run 1", "1.2 the price-only figure beside the headline",
         "4.6 the names the price door refused", "6.4 the incremental row's coverage beside the headline's",
         "6.2 the four controls from the lab's control table", "6.2 the months with too few names", "Tier B's bar, made in the run",
         "the verdict at the registered tier, or the S&P 400's clause", "the engine's stamp")


def _written(report, folder) -> tuple:  # noqa: F811
    """(the JSON, the Markdown) evaluate wrote (since 20 Dec 2026, 2a), with the Markdown's text."""
    files = written_by_evaluate(report, folder)
    return files, files[1].read_text(encoding="utf-8")


@pytest.mark.parametrize("universe", ["sp500", "sp400"])
def test_a_finished_report_holds_every_part(script, folder, tmp_path, universe):  # noqa: F811
    report = _full(folder, universe)
    files, text = _written(report, folder)
    commit = _git(folder.parents[1], "rev-parse", "HEAD")          # the commit the run stood on (its files are not committed)

    got = script.finished_parts(report, text, commit, files)

    assert tuple(got) == PARTS == script.PARTS
    assert all(one["holds"] for one in got.values()), {name: one for name, one in got.items() if not one["holds"]}
    json.dumps(harness._plain(got))                                                 # as the script writes it


def _without(report, part):
    report = copy.deepcopy(report)
    if part == "4.4 the commit of a clean working copy":
        report["working_copy"] = None
    elif part == "4.5 its own name, run 1":
        report["one_report_per_entry"]["this_run"] = 2
    elif part == "1.2 the price-only figure beside the headline":
        report["price_only_headline"] = {**report["price_only_headline"], "computed": False, "mean": None}
    elif part == "4.6 the names the price door refused":
        report["names_the_door_refused"] = {"names": None, "why": harness.NO_RECORD_OF_REFUSED_NAMES}
    elif part == "6.4 the incremental row's coverage beside the headline's":
        report["by_horizon"][21]["incremental"]["measured_on"] = None
    elif part == "6.2 the four controls from the lab's control table":
        report["controls"]["from_the_labs_control_table"] = False
    elif part == "6.2 the months with too few names":
        del report["coverage"]["too_few_names"]
    elif part == "Tier B's bar, made in the run":
        report["calibration"]["tier_b"]["asked"] = False
    elif part == "the verdict at the registered tier, or the S&P 400's clause":
        report["verdict_at_the_registered_tier"] = None
    elif part == "the engine's stamp":
        report["run"] = None
    return report


@pytest.mark.parametrize("part", PARTS)
def test_a_report_that_lacks_a_part_says_which(script, folder, tmp_path, part):  # noqa: F811
    report = _full(folder)
    files, text = _written(report, folder)
    commit = _git(folder.parents[1], "rev-parse", "HEAD")          # the commit the run stood on (its files are not committed)

    got = script.finished_parts(_without(report, part), text, commit, files)

    assert [name for name, one in got.items() if not one["holds"]] == [part]


def test_a_markdown_that_lacks_the_price_only_line_or_the_commit_is_named(script, folder, tmp_path):  # noqa: F811
    report = _full(folder)
    files, text = _written(report, folder)
    commit = _git(folder.parents[1], "rev-parse", "HEAD")          # the commit the run stood on (its files are not committed)

    got = script.finished_parts(report, text.replace("Price-only, beside", "Beside").replace(f"Run from commit {commit}", "Run"), commit, files)

    assert [name for name, one in got.items() if not one["holds"]] == ["4.4 the commit of a clean working copy",
                                                                       "1.2 the price-only figure beside the headline"]


def test_another_commit_than_the_runs_is_named(script, folder, tmp_path):  # noqa: F811
    report = _full(folder)
    files, text = _written(report, folder)

    got = script.finished_parts(report, text, "0" * 40, files)

    assert [name for name, one in got.items() if not one["holds"]] == ["4.4 the commit of a clean working copy"]
