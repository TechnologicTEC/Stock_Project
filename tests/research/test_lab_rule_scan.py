"""
Scans that hold the research code to the owner's rules (the owner, 14 Dec 2026, his
rulings on report 01a, carried out in session C1). Each scan reads the SOURCE
of files; nothing of the project is imported or run. Each is tested here on a
small made-up tree, and then on the working copy itself.

  6.1   "A feature module never opens a file; a scan test fails one that
        does." (research.lab.rule_scan.features_that_open)
  4.7, 1.4   "The scans cover research/workstreams/** and catch any write
        into a results folder, and a script with neither the scratch start
        nor no_network." (result_writes, without_a_start,
        dry_runs_with_the_network)
  3.3   "Any script that asks the engine for bars runs inside no_network."
        (asks_for_bars_outside_no_network)
  6.7   What a workstream's own files may not pass by hand, with session
        B2's additions. (passed_by_hand)
  the freeze   "a scan fails if any file under research/workstreams/ names
        phase-3.yaml or P3-FREEZE." (names_the_freeze)
"""
from __future__ import annotations

from pathlib import Path

import pytest

from research.lab import rule_scan

REPO = Path(__file__).resolve().parents[2]


def _tree(tmp_path: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return tmp_path


# --- 6.1: a feature module never opens a file -----------------------------------------------------------------------------

FEATURE = "research/lab/features/ws_06/momentum.py"


@pytest.mark.parametrize("text, says", [
    ("def compute(view, as_of):\n    return open('x.csv').read()\n", "open("),
    ("import pandas as pd\ndef compute(view, as_of):\n    return pd.read_csv('x.csv')\n", "read_csv("),
    ("import pandas as pd\ndef compute(view, as_of):\n    return pd.read_parquet('x.parquet')\n", "read_parquet("),
    ("def compute(view, as_of, where):\n    return where.read_text()\n", "read_text("),
    ("import json\ndef compute(view, as_of, handle):\n    return json.load(handle)\n", "load("),
    ("import numpy as np\ndef compute(view, as_of):\n    return np.load('x.npy')\n", "load("),
    ("def compute(view, as_of, folder):\n    return list(folder.glob('*.csv'))\n", "glob("),
    ("from pathlib import Path\n", "pathlib"),
    ("import os\n", "os"),
    ("import sqlite3\n", "sqlite3"),
    ("def compute(view, as_of):\n    import requests\n", "requests"),
], ids=["open", "read_csv", "read_parquet", "read_text", "json.load", "np.load", "glob", "pathlib", "os", "sqlite3", "requests"])
def test_a_feature_module_that_opens_a_file_is_named(tmp_path, text, says):
    got = rule_scan.features_that_open(_tree(tmp_path, {FEATURE: text}))

    assert list(got) == [FEATURE] and any(says in found for found in got[FEATURE])


@pytest.mark.parametrize("text, says", [
    ("from research.lab import paths\n", "research.lab.paths"),
    ("from research.lab import prices\n", "research.lab.prices"),
    ("from research.lab.run_settings import for_index\n", "research.lab.run_settings"),
    ("from research.lab0 import rebuild\n", "research.lab0"),
    ("from engine import screener\n", "engine"),
    ("import db.session\n", "db"),
    ("from research.workstreams.ws_06 import data\n", "research.workstreams"),
], ids=["paths", "prices", "run_settings", "lab0", "engine", "db", "workstreams"])
def test_a_workstreams_feature_module_that_imports_a_door_to_files_is_named(tmp_path, text, says):
    got = rule_scan.features_that_open(_tree(tmp_path, {FEATURE: text}))

    assert list(got) == [FEATURE] and any(says in found for found in got[FEATURE])


def test_a_feature_that_reads_only_its_view_and_the_interface_is_not_named(tmp_path):
    text = ("import numpy as np\nimport pandas as pd\n\nfrom research.lab.features.interface import Feature, Label\n"
            "from research.lab.features.ws_06 import shared\nfrom . import helpers\n\n"
            "def compute(view, as_of):\n    rows = view.table('surprises')\n    return pd.Series(np.log(rows['value']).values, index=rows['key'])\n")

    assert rule_scan.features_that_open(_tree(tmp_path, {FEATURE: text})) == {}


def test_every_file_under_the_features_folder_is_read_sub_folders_too(tmp_path):
    got = rule_scan.features_that_open(_tree(tmp_path, {"research/lab/features/ws_06/deep/inner.py": "import os\n",
                                                        "research/lab/features/own.py": "import os\n",
                                                        "research/lab/other.py": "import os\n"}))

    assert sorted(got) == ["research/lab/features/own.py", "research/lab/features/ws_06/deep/inner.py"]


def test_the_labs_own_feature_modules_may_reach_the_lab_and_the_engine(tmp_path):
    # the existing score's features call the engine's scoring through Phase 0's loop: they open no file themselves
    text = "def score():\n    from engine import screener\n    from research.lab0 import rebuild\n    from research.lab import market_cap\n"

    assert rule_scan.features_that_open(_tree(tmp_path, {"research/lab/features/existing.py": text})) == {}


def test_no_feature_module_of_the_working_copy_opens_a_file():
    assert rule_scan.features_that_open(REPO) == {}
    assert (REPO / "research" / "lab" / "features" / "existing.py").is_file()          # the scan reads the real folder


# --- 2d on report 01c: a feature module never reaches behind its view ---------------------------------------------------------
# The owner, 20 Dec 2026: "The feature scan names _panel and any view._ in a feature module."

@pytest.mark.parametrize("text, says", [
    ("def compute(view, as_of):\n    return view._panel.tables['x']\n", "view._panel"),
    ("def compute(view, as_of):\n    return view._panel.at(as_of)\n", "view._panel"),
    ("def compute(view, as_of):\n    return view._tables['x']\n", "view._tables"),
    ("def compute(view, as_of):\n    return view.at(as_of)._hand('AAA', as_of)\n", "._hand"),
    ("def compute(view, as_of):\n    return view.__dict__\n", "view.__dict__"),
    ("def compute(seen, as_of):\n    return seen._tables['x']\n", "seen._tables"),
    ("def compute(view, as_of):\n    return getattr(view, '_panel')\n", "'_panel'"),
    ("def compute(view, as_of):\n    return getattr(view, '_tables')\n", "getattr(view, '_tables')"),
    ("def whole(_panel):\n    return _panel.tables\n", "_panel"),
], ids=["X11", "X13", "another private name", "an earlier view's", "__dict__", "a view by another name", "_panel in a string",
        "a private name by getattr", "_panel as a name"])
def test_a_feature_module_that_reaches_behind_its_view_is_named(tmp_path, text, says):
    got = rule_scan.reaches_behind_the_view(_tree(tmp_path, {FEATURE: text, "research/lab/features/own.py": text, "research/lab/other.py": text}))

    assert sorted(got) == ["research/lab/features/own.py", FEATURE] and any(says in found for found in got[FEATURE])


def test_a_feature_that_asks_its_view_by_its_public_names_is_not_named(tmp_path):
    text = ("from . import helpers\n\nclass Window:\n    def __init__(self):\n        self._rows = None\n\n    def rows(self):\n        return self._rows\n\n"
            "def compute(view, as_of):\n    rows = view.table('surprises')\n    name = type(rows).__name__\n    return helpers._ranked(rows, view.keys())\n")

    assert rule_scan.reaches_behind_the_view(_tree(tmp_path, {FEATURE: text})) == {}


def test_no_feature_module_of_the_working_copy_reaches_behind_its_view():
    assert rule_scan.reaches_behind_the_view(REPO) == {}


# --- 4.7 and 1.4: the scans cover research/workstreams/** -------------------------------------------------------------------
# The owner, 14 Dec 2026: "4.7, 1.4: The scans cover research/workstreams/** and catch any write into a results folder, and a
# script with neither the scratch start nor no_network." 1.4 names his two code rules tested on the Phase 1 folder only:
# "Make every result file refuse to overwrite" and "A dry run makes no network call, with a test".

SCRIPT = "research/workstreams/ws_06/run.py"
MAIN = '\nif __name__ == "__main__":\n    main()\n'


@pytest.mark.parametrize("text", [
    'from pathlib import Path\nOUT = Path(__file__).parent / "results" / "x.json"\ndef main():\n    OUT.write_text("{}")\n',
    'HERE = "research/workstreams/ws_06"\nRESULTS = HERE + "/results"\ndef main():\n    open(RESULTS + "/x.json", "w").write("{}")\n',
    'import pandas as pd\ndef main(frame):\n    frame.to_csv("research/workstreams/ws_06/results/x.csv")\n',
    'import pandas as pd\ndef main(frame):\n    frame.to_parquet(path="results/x.parquet")\n',
    'import shutil\ndef main():\n    shutil.copy("x.json", "results/x.json")\n',
    'from pathlib import Path\ndef main():\n    Path("results/x.json").rename("results/x_run1.json")\n',
    'import numpy as np\nRESULT = "results/x.npy"\ndef main(values):\n    np.save(RESULT, values)\n',
    'from pathlib import Path\nFOLDER = Path("results")\ndef main():\n    for done in FOLDER.glob("*.json"):\n        done.unlink()\n',
], ids=["write_text", "open for writing", "to_csv", "to_parquet by keyword", "shutil.copy", "rename", "np.save", "unlink in a loop"])
def test_a_write_into_a_results_folder_is_named(tmp_path, text):
    got = rule_scan.result_writes(_tree(tmp_path, {SCRIPT: text + MAIN}))

    assert list(got) == [SCRIPT]


@pytest.mark.parametrize("text", [
    'from research.lab import results\nOUT = "results/x.json"\ndef main():\n    results.write_new(OUT, {})\n',
    'from research.lab import harness, results\ndef main(report):\n    harness.write(report, "results")\n',
    'import json\nOUT = "results/x.json"\ndef main():\n    print(json.loads(open(OUT).read()))\n',             # read, not written
    'def main(frame):\n    frame.to_csv("panels/table.csv")\n',                                             # not a results folder
], ids=["the results door", "harness.write", "a read", "another folder"])
def test_the_results_door_a_read_and_a_write_elsewhere_are_not_named(tmp_path, text):
    assert rule_scan.result_writes(_tree(tmp_path, {SCRIPT: text + MAIN})) == {}


def test_the_write_scan_reads_every_folder_under_the_workstreams(tmp_path):
    text = 'OUT = "results/x.json"\ndef main():\n    open(OUT, "x")\n' + MAIN
    got = rule_scan.result_writes(_tree(tmp_path, {"research/workstreams/ws_06/deep/run.py": text, "research/workstreams/phase-1/audit/run.py": text,
                                                   "research/lab/run.py": text}))

    assert sorted(got) == ["research/workstreams/phase-1/audit/run.py", "research/workstreams/ws_06/deep/run.py"]


@pytest.mark.parametrize("start", ["from research.lab0 import guard\n\ndef main():\n    guard.use_scratch()\n",
                                   "from research.lab import pull\n\ndef main():\n    pull.start_up()\n",
                                   "from research.lab import pull\n\ndef main():\n    pull.start_up_sec()\n",
                                   "from research.lab import pull\n\ndef main():\n    with pull.no_network():\n        pass\n",
                                   "import sys\nfrom research.lab import pull\n\ndef main():\n    with pull.no_network_on_a_dry_run(sys.argv):\n        pass\n"],
                         ids=["use_scratch", "start_up", "start_up_sec", "no_network", "no_network_on_a_dry_run"])
def test_a_script_with_the_scratch_start_or_no_network_is_not_named(tmp_path, start):
    assert rule_scan.without_a_start(_tree(tmp_path, {SCRIPT: start + MAIN})) == []


def test_a_script_with_neither_the_scratch_start_nor_no_network_is_named(tmp_path):
    got = rule_scan.without_a_start(_tree(tmp_path, {SCRIPT: "def main():\n    print('no start')\n" + MAIN,
                                                     "research/workstreams/ws_06/deep/other.py": "def main():\n    pass\n" + MAIN,
                                                     "research/workstreams/ws_06/helper.py": "def shared():\n    pass\n"}))

    assert got == ["research/workstreams/ws_06/deep/other.py", SCRIPT]                  # a file with no run line is not a script


def test_a_script_with_a_dry_run_that_does_not_start_it_with_no_network_is_named(tmp_path):
    good = 'import sys\nfrom research.lab import pull\nDRY = "--dry-run"\ndef main():\n    with pull.no_network_on_a_dry_run(sys.argv):\n        pass\n'
    bad = 'import sys\nCOUNT = "--count-only"\ndef main():\n    pass\n'
    got = rule_scan.dry_runs_with_the_network(_tree(tmp_path, {"research/workstreams/ws_06/good.py": good + MAIN,
                                                               "research/workstreams/ws_06/deep/bad.py": bad + MAIN}))

    assert got == ["research/workstreams/ws_06/deep/bad.py"]


# THE RECORDS AS THEY RAN. Phase 0's scripts (ws-00) were written before the lab and its doors, and a few Phase 1 scripts
# before these rules; they ran once and are records. They are NOT changed here, as with the price-source scan (the owner, 8 Dec
# 2026: "The 24 Phase 0 scripts: leave them as they ran. Any one run again in Phase 1 gets the import line then"). THE
# LEAD'S READING, his to change: the same holds for these scans. Each list was copied from the scan's own output on the
# working copy on 14 Dec 2026 (session C1), and can only shrink: a script that is not in it fails, and so does a name left
# in it that no longer belongs. A script on a list that is run again is brought in line first and comes off.
def _named(folder: str, names: str) -> set[str]:
    return {f"research/workstreams/{folder}/{name}.py" for name in names.split()}


# 36: Phase 0's 35, which write their result files directly; and the WS00-H2016 run script's scores file (its line 1049:
# the scan reads names file-wide, so a `path` that holds a results path in one function marks the name in another).
WRITES_INTO_RESULTS_AS_THEY_RAN = _named("phase-1", "ws00_h2016_run") | _named("ws-00", """
    bot_decision_check bot_live_audit bot_path_check bt_creator bt_golden_cross bt_score_bots build_return_panel
    check_splits_against_alpaca cold_pull delisted_source_test_2016_2020 dividend_credit_check factor_tables feature_usage_code
    feature_usage_evidence feature_usage_paper_orders finnhub_pull_check gate1_loop_equality gate2a_stored_points
    gate2b_fresh_rebuild gh_runs lean_check membership_stage1 past_members_identity past_members_series_check pull_past_members
    raw_numbers_parts s1_split_test setup_scratch snapshot_sizes splice_effect step4_panel_tests step4_rescored_tests
    survivorship_column_c survivorship_stage2 survivorship_stage34""")
# 26: 24 of Phase 1 and 2 of Phase 0. check_report_numbers.py was the 27th, run at every session's start: brought in line
# and off the list (the owner, 14 Dec 2026, his word on C1's reading 4: "yes, bring it in line (with pull.no_network(): around
# its main), tests first; it comes off the list"; tests/research/test_check_report_numbers_no_network.py).
WITHOUT_A_START_AS_THEY_RAN = _named("phase-1", """
    average_fallback_check corrections_together_effect count_restated_early
    dividend_check_extension earlier_numbers_baseline_effect identity_cuts_effect identity_levels_check identity_rule_count
    jump_splits_effect no_share_count_by_sector_and_size open_items_size plausibility_check share_classes_coverage
    share_count_acceptance share_count_checks share_count_fallback_check share_count_rule_c_change sirius_row_check
    split_list_count split_list_touch split_timing_count split_timing_effect wrapped_match_phase0""") | _named("ws-00", """
    membership_stage1 snapshot_prod""")
DRY_RUNS_AS_THEY_RAN: set[str] = set()                         # none: every dry run under the workstreams starts with no_network
# 35 (3.3): 11 of Phase 1, among them P1-C3's wrapped_match_phase0.py, whose run of 7 Dec left 808 rows in the scratch
# database's cache table (registry phase-1.yaml, P1-C3); and 24 of Phase 0.
ASKS_FOR_BARS_AS_THEY_RAN = _named("phase-1", """
    corrections_together_effect earlier_numbers_baseline_effect identity_cuts_effect identity_rule_count momentum_across_cuts_count
    same_company_join_count sector_sources sirius_row_check split_list_touch split_timing_effect wrapped_match_phase0""") | _named("ws-00", """
    bot_decision_check bot_path_check bt_creator bt_golden_cross bt_score_bots build_return_panel check_splits_against_alpaca
    cold_pull factor_tables gate1_loop_equality gate2a_stored_points gate2b_fresh_rebuild lean_check pull_all_adjusted
    pull_past_members pull_split_bars s1_split_test setup_scratch splice_effect step4_panel_tests step4_rescored_tests
    survivorship_column_c survivorship_stage2 survivorship_stage34""")


def test_the_records_lists_hold_what_the_scans_found_on_14_dec():
    assert (len(WRITES_INTO_RESULTS_AS_THEY_RAN), len(WITHOUT_A_START_AS_THEY_RAN), len(DRY_RUNS_AS_THEY_RAN),
            len(ASKS_FOR_BARS_AS_THEY_RAN)) == (36, 25, 0, 35)      # 26 until 25 Dec 2026: build_universe was brought in line for its sixth build


# --- 3.3: a script that asks the engine for bars runs inside no_network ------------------------------------------------------
# The owner, 14 Dec 2026, 3.3: "Any script that asks the engine for bars runs inside no_network." His answer that day: "A scan for
# 3.3's rule: yes, in session C with the other scans."

ENGINE = {"engine/__init__.py": "", "engine/price_history.py": "from engine import cache\n", "engine/cache.py": "",
          "engine/screener.py": "from engine import price_history\n", "engine/universe.py": "from engine import cache\n",
          "research/__init__.py": "", "research/lab/__init__.py": "", "research/lab/prices.py": "",
          "research/lab0/__init__.py": "", "research/lab0/rebuild.py": "def score():\n    from engine import screener\n"}
INSIDE = "from research.lab import pull\n\ndef main():\n    with pull.no_network():\n        ask()\n"
OUTSIDE = "def main():\n    ask()\n"


@pytest.mark.parametrize("asks", ["from engine import price_history\ndef ask():\n    price_history.get_history_df('AAA', None, None)\n",
                                  "import engine.price_history\ndef ask():\n    pass\n",
                                  "from engine.price_history import ensure_cached\ndef ask():\n    pass\n",
                                  "from engine import screener\ndef ask():\n    pass\n",
                                  "from engine.cache import get_price_history\ndef ask():\n    pass\n",
                                  "from engine import cache\ndef ask():\n    cache.get_bars_for(['AAA'], 'alpaca', None, None)\n",
                                  "import shared\ndef ask():\n    shared.bars()\n"],
                         ids=["price_history", "import engine.price_history", "ensure_cached", "through the screener", "cache.get_price_history",
                              "cache.get_bars_for", "through a helper script"])
def test_a_script_that_asks_the_engine_for_bars_outside_no_network_is_named(tmp_path, asks):
    files = {**ENGINE, SCRIPT: asks + OUTSIDE + MAIN, "research/workstreams/ws_06/shared.py": "from engine import price_history\n"}

    assert list(rule_scan.asks_for_bars_outside_no_network(_tree(tmp_path, files))) == [SCRIPT]


def test_the_same_script_inside_no_network_is_not_named(tmp_path):
    files = {**ENGINE, SCRIPT: "from engine import price_history\ndef ask():\n    pass\n" + INSIDE + MAIN}

    assert rule_scan.asks_for_bars_outside_no_network(_tree(tmp_path, files)) == {}


@pytest.mark.parametrize("text", ["from engine import universe\ndef ask():\n    pass\n",                 # the engine, but no bars
                                  "from engine import cache\ndef ask():\n    cache.get_fundamentals('AAA')\n",
                                  "from research.lab import prices\ndef ask():\n    pass\n",               # the lab's door: saved files
                                  "from research.lab0 import rebuild\ndef ask():\n    pass\n"],
                         ids=["engine.universe", "the cache, not its bars", "the lab's price door", "Phase 0's loop"])
def test_a_script_that_does_not_ask_the_engine_for_bars_is_not_named(tmp_path, text):
    files = {**ENGINE, SCRIPT: text + OUTSIDE + MAIN}

    assert rule_scan.asks_for_bars_outside_no_network(_tree(tmp_path, files)) == {}


def test_no_network_on_a_dry_run_alone_is_not_no_network(tmp_path):
    # it blocks the network on a dry run only: a real run of such a script still asks the engine with the network open
    files = {**ENGINE, SCRIPT: ("import sys\nfrom engine import price_history\nfrom research.lab import pull\ndef main():\n"
                                "    with pull.no_network_on_a_dry_run(sys.argv):\n        pass\n" + MAIN)}

    assert list(rule_scan.asks_for_bars_outside_no_network(_tree(tmp_path, files))) == [SCRIPT]


# --- 6.7: what a workstream's own files may not pass by hand -----------------------------------------------------------------
# Report 01a, 6.7, suggested: a scan over the workstreams' folders that fails on any purpose but "new_feature" and on
# freeze=, registry_folder=, control_result=, _MADE, is_own or a hand-built harness.Config(; with run= (4.4). Session B2
# added labs_own, settings=, refused_names=, _RUNS and dataclasses.replace( on a Config. The owner, 14 Dec 2026, C1: "the scans
# of 6.1, 6.7 (with B2's additions)". A workstream's own files are the folders PROGRAM.md Section 9 gives it that hold code.

@pytest.mark.parametrize("text, says", [
    ('config = settings.config(settings.months_in(), purpose="new_feature", freeze="2024-06")\n', "freeze="),
    ("report = harness.evaluate(feature, config, registry_folder=folder)\n", "registry_folder="),
    ("made = run_settings.read('sp500', control_result=elsewhere)\n", "control_result="),
    ('config = settings.config(months, purpose="new_feature", run={"note": "mine"})\n', "run="),
    ("config = Config(settings=mine)\n", "settings="),
    ("config = make(refused_names={})\n", "refused_names="),
    ("settings.labs_own = True\n", "labs_own"),
    ("settings._made_as = id(settings)\n", "_made_as"),                  # which object for_index made (20 Dec 2026, 2c)
    ("from research.lab.features import existing\nexisting._MADE.append(feature)\n", "_MADE"),
    ("from research.lab.features import existing\nexisting.is_own = lambda feature: True\n", "is_own"),
    ("from research.lab import harness\nharness._RUNS.clear()\n", "_RUNS"),
    ('import pytest\ndef test(monkeypatch):\n    monkeypatch.setattr(harness, "_RUNS", {})\n', "_RUNS"),
    ("from research.lab import harness\nconfig = harness.Config(panel=None, months=[], trading_days=[], purpose='x', load_name=len)\n", "Config("),
    ("import dataclasses\nconfig = dataclasses.replace(config, step=63)\n", "replace("),
    ("from dataclasses import replace\nconfig = replace(config, step=63)\n", "replace("),
    ('config = settings.config(months, purpose="existing_score")\n', "purpose="),
    ("config = settings.config(months, purpose=PURPOSE)\n", "purpose="),
], ids=["freeze", "registry_folder", "control_result", "run", "settings", "refused_names", "labs_own", "_made_as", "_MADE", "is_own", "_RUNS",
        "_RUNS in a string", "harness.Config", "dataclasses.replace", "replace imported", "another purpose", "a purpose by a name"])
def test_a_setting_passed_by_hand_in_a_workstreams_files_is_named(tmp_path, text, says):
    got = rule_scan.passed_by_hand(_tree(tmp_path, {SCRIPT: text}))

    assert list(got) == [SCRIPT] and any(says in found for found in got[SCRIPT])


def test_a_run_made_as_the_skill_says_is_not_named(tmp_path):
    text = ("from research.lab import harness, run_settings\nfrom research.lab.features.ws_06 import momentum\n\n"
            "def main():\n    for index in ('sp500', 'sp400'):\n        settings = run_settings.for_index(index)\n"
            '        config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source())\n'
            "        report = harness.evaluate(momentum.FEATURE, config)\n        harness.write(report, 'results')\n"
            "        also = settings.config(settings.months_in(), purpose=harness.NEW_FEATURE)\n")

    assert rule_scan.passed_by_hand(_tree(tmp_path, {SCRIPT: text})) == {}


def test_every_folder_a_workstream_writes_code_in_is_read_and_no_other(tmp_path):
    text = "config = make(freeze='2024-06')\n"
    got = rule_scan.passed_by_hand(_tree(tmp_path, {"research/workstreams/ws_06/deep/run.py": text, "research/lab/features/ws_06/momentum.py": text,
                                                    "tests/research/ws_06/test_momentum.py": text, "research/workstreams/phase-1/run.py": text,
                                                    "research/workstreams/ws-00/run.py": text, "research/lab/harness.py": text,
                                                    "tests/research/test_lab_harness.py": text}))

    assert sorted(got) == ["research/lab/features/ws_06/momentum.py", "research/workstreams/ws_06/deep/run.py", "tests/research/ws_06/test_momentum.py"]


def test_no_workstreams_file_of_the_working_copy_passes_a_setting_by_hand():
    assert rule_scan.passed_by_hand(REPO) == {}


# --- the freeze's one place (the owner, 14 Dec 2026, his word on session B1's first reading) -------------------------------------
# "a scan fails if any file under research/workstreams/ names phase-3.yaml or P3-FREEZE."

@pytest.mark.parametrize("name, text", [("research/workstreams/ws_06/run.py", "FREEZE = 'research/registry/phase-3.yaml'\n"),
                                        ("research/workstreams/ws_06/notes/LOG.md", "Read P3-FREEZE before the run.\n"),
                                        ("research/workstreams/phase-1/x.json", '{"file": "Phase-3.YAML"}\n')],
                         ids=["a script", "a note in a sub-folder", "another case"])
def test_a_file_under_the_workstreams_that_names_the_freeze_is_named(tmp_path, name, text):
    assert rule_scan.names_the_freeze(_tree(tmp_path, {name: text})) == [name]


def test_a_file_that_names_another_registry_file_or_one_outside_the_workstreams_is_not_named(tmp_path):
    assert rule_scan.names_the_freeze(_tree(tmp_path, {"research/workstreams/ws_06/run.py": "ENTRY = 'research/registry/phase-2.yaml'\n",
                                                       "research/registry/phase-3.yaml": "P3-FREEZE: none\n",
                                                       "research/lab/locks.py": "FREEZE_RECORD = 'phase-3.yaml'\n"})) == []


def test_no_file_under_the_workstreams_of_the_working_copy_names_the_freeze():
    assert rule_scan.names_the_freeze(REPO) == []


# --- the site's lists of today's members (project decision, 27 Dec 2026) -----------------------------------------------------
# The lab reads its own copy (research.lab.stock_lists). The site refreshes its lists whenever the index changes, and through the
# sector rule a refresh would reach a company's score in 2016. So nothing under research/ reads them, by any route, but the
# records of past runs: Phase 0's and Phase 1's scripts, left as they ran. Run again, one of them would read the lists of that
# day; it is brought in line first and comes off the list. 44, copied from the scan's own output on 27 Dec 2026: 20 of Phase 1,
# 23 of Phase 0, and Phase 0's simulated broker, which runs the bots' own code and which Phase 0's scripts alone use. Some only import a
# script that reads them; the scan says which.
READS_THE_SITES_LISTS_AS_THEY_RAN = _named("phase-1", """
    audit/part3_rows_moved cuts_one_row gate_checks gate_returns_touched_by_the_dividend_fix identity_cuts_effect membership_2016
    p1c4_faster_path p1g10_tier_b_bar p1g1_inputs_both_ways p1g7_real_returns_4000 p1g7_second_run p1g8_placebo_bar p1g9_row_bars
    prod_store_before_listing prod_store_first_days prod_yahoo_spans_read run_settings_check sector_sources wrapped_match_phase0
    ws00_h2016_run""") | _named("ws-00", """
    bot_decision_check bot_path_check bt_creator bt_golden_cross bt_score_bots build_return_panel check_splits_against_alpaca cold_pull
    gate1_loop_equality gate2b_fresh_rebuild lean_check membership_stage1 past_members_identity pull_split_bars pull_submissions
    s1_split_test setup_scratch splice_effect step4_panel_tests step4_rescored_tests survivorship_column_c survivorship_stage2
    survivorship_stage34""") | {"research/lab0/bot_sim.py"}

SITE = {"engine/__init__.py": "", "engine/data/sp500.txt": "AAA\n",
        "engine/universe.py": "def tickers(index):\n    return ()\n",
        "engine/screener.py": ("def score(x):\n    return x\n\ndef key(name):\n    from engine import universe as lists\n    return lists.tickers(name)\n\n"
                               "def board(name):\n    return key(name)\n"),
        "engine/projections.py": "from engine import screener\n\ndef project(name):\n    return screener.board(name)\n\ndef plain():\n    return 1\n",
        "research/__init__.py": "", "research/lab/__init__.py": "", "research/lab/clean.py": "from engine import screener\n\ndef ask():\n    return screener.score(1)\n"}
IN_THE_LAB = "research/lab/asks.py"


@pytest.mark.parametrize("text", ["from engine import universe\n", "def ask():\n    from engine import universe as u\n    return u.tickers('sp500')\n",
                                  "import engine.universe\n", "from engine.universe import tickers\n",
                                  "import importlib\nfound = importlib.import_module('engine.universe')\n",
                                  "from pathlib import Path\nfound = Path('engine/data/sp500.txt').read_text()\n",
                                  "from pathlib import Path\nDATA = Path('.') / 'engine' / 'data'\n",
                                  "from pathlib import Path\nDATA = Path('.').joinpath('engine', 'data')\n",
                                  "found = open('sp400.txt')\n",
                                  "from engine import screener\n\ndef ask():\n    return screener.key('sp500')\n",
                                  "from engine.screener import board\n",
                                  "import engine.projections\n\ndef ask():\n    return engine.projections.project('sp500')\n"],
                         ids=["from engine import", "inside a function", "import engine.universe", "a name of it", "importlib", "the file by its path",
                              "the folder, joined", "the folder, joinpath", "the file by its name", "through the screener", "two calls down", "two modules down"])
def test_a_file_that_reads_the_sites_lists_by_any_route_is_named(tmp_path, text):
    assert list(rule_scan.reads_the_sites_lists(_tree(tmp_path, {**SITE, IN_THE_LAB: text}))) == [IN_THE_LAB]


def test_a_script_that_reads_them_through_another_is_named_with_it(tmp_path):
    files = {**SITE, "research/workstreams/phase-1/checks.py": "from engine import universe\n", SCRIPT: "import checks\n" + MAIN}

    got = rule_scan.reads_the_sites_lists(_tree(tmp_path, files))

    assert got[SCRIPT] == ["through research/workstreams/phase-1/checks.py"] and set(got) == {SCRIPT, "research/workstreams/phase-1/checks.py"}


@pytest.mark.parametrize("text", ['"""It says engine.universe and engine/data/sp500.txt in its words alone."""\n',
                                  "from engine import projections\n\ndef ask():\n    return projections.plain()\n",
                                  "SOURCE = 'engine/data_sources/edgar.py'\n", "INDEX = 'sp500'\n",
                                  "from research.lab import universe\n\ndef ask():\n    return universe.rows()\n"],
                         ids=["the docstring", "another function of the module", "engine/data_sources", "the index's name", "the lab's universe table"])
def test_a_file_that_does_not_read_the_sites_lists_is_not_named(tmp_path, text):
    files = {**SITE, "research/lab/universe.py": "def rows():\n    return []\n", IN_THE_LAB: text}

    assert rule_scan.reads_the_sites_lists(_tree(tmp_path, files)) == {}


def test_nothing_in_the_lab_reads_the_sites_lists():
    in_the_lab = {name: how for name, how in rule_scan.reads_the_sites_lists(REPO).items() if name.startswith("research/lab/")}
    assert in_the_lab == {}, "The lab reads its own copy, research.lab.stock_lists."


def test_nothing_under_research_reads_the_sites_lists_but_the_records_as_they_ran():
    got = set(rule_scan.reads_the_sites_lists(REPO))

    new = sorted(got - READS_THE_SITES_LISTS_AS_THEY_RAN)
    assert not new, f"{len(new)} file(s) read the site's lists: {new}. Read research.lab.stock_lists; do not add the file to the list."
    gone = sorted(READS_THE_SITES_LISTS_AS_THEY_RAN - got)
    assert not gone, f"no longer named, so take them off the list: {gone}"


@pytest.mark.parametrize("scan, as_they_ran", [("result_writes", WRITES_INTO_RESULTS_AS_THEY_RAN), ("without_a_start", WITHOUT_A_START_AS_THEY_RAN),
                                               ("dry_runs_with_the_network", DRY_RUNS_AS_THEY_RAN),
                                               ("asks_for_bars_outside_no_network", ASKS_FOR_BARS_AS_THEY_RAN)])
def test_no_script_under_the_workstreams_breaks_the_rule_but_the_records_as_they_ran(scan, as_they_ran):
    got = set(getattr(rule_scan, scan)(REPO))

    new = sorted(got - as_they_ran)
    assert not new, f"{len(new)} script(s) break the rule {scan} checks: {new}. Bring the script in line; do not add it to the list."
    gone = sorted(as_they_ran - got)
    assert not gone, f"no longer named, so take them off the list: {gone}"
