"""
No research script reaches the engine's price code without the lab's
price-source guard (the owner, 8 Dec 2026: "The guard's limit: close it with a
test, not a lab0 edit. A test that scans the research scripts and fails if
one imports the engine's price code (anything that can fetch) without the
lab's price-source guard.").

The limit it closes. The guard (research.lab.price_source) is put in place by
importing research.lab. A script that imports only research.lab0 never does
that, so nothing stops the engine choosing Yahoo Finance for it. The scan
reads the source of every script under research/ and follows its imports
(inside functions too, and through other scripts, lab0 and the engine's own
modules). It imports and runs nothing.
"""
from __future__ import annotations

from pathlib import Path

from research.lab import price_source, script_scan

REPO = Path(__file__).resolve().parents[2]
MAIN = '\nif __name__ == "__main__":\n    raise SystemExit(0)\n'


def _tree(tmp_path: Path, scripts: dict[str, str], extra: dict[str, str] | None = None) -> Path:
    """A small repo: an engine whose screener reads prices, a lab that guards, a lab0 that does not."""
    files = {
        "engine/__init__.py": "",
        "engine/config.py": "import os\n",
        "engine/price_history.py": "from engine.data_sources import yfinance_client\n",
        "engine/screener.py": "from engine import price_history\n",
        "engine/universe.py": "from engine import config\n",
        "engine/data_sources/__init__.py": "",
        "engine/data_sources/yfinance_client.py": "",
        "db/__init__.py": "",
        "db/session.py": "from engine import config\n",
        "research/__init__.py": "",
        "research/lab/__init__.py": "from research.lab import price_source\n",
        "research/lab/price_source.py": "",
        "research/lab/paths.py": "",
        "research/lab0/__init__.py": "",
        "research/lab0/guard.py": "def use_scratch():\n    from db import session\n",
        "research/lab0/rebuild.py": "def score():\n    from engine import screener\n",
    }
    files.update(extra or {})
    files.update({f"research/workstreams/ws-99/{name}": text for name, text in scripts.items()})
    for name, text in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return tmp_path


def _named(tmp_path, text: str, **more) -> dict:
    return script_scan.unguarded(_tree(tmp_path, {"run.py": text + MAIN}, **more))


def test_a_script_that_imports_the_price_code_without_the_lab_is_named(tmp_path):
    got = _named(tmp_path, "from research.lab0 import guard\nfrom engine import price_history\n")

    assert got == {"research/workstreams/ws-99/run.py": ["engine.data_sources.yfinance_client", "engine.price_history"]}


def test_anything_that_can_fetch_counts_an_engine_module_that_reads_prices_is_the_price_code_too(tmp_path):
    assert list(_named(tmp_path, "from engine import screener\n")) == ["research/workstreams/ws-99/run.py"]
    assert list(_named(tmp_path / "b", "import engine.screener\n")) == ["research/workstreams/ws-99/run.py"]


def test_an_import_inside_a_function_counts(tmp_path):
    assert list(_named(tmp_path, "def later():\n    from engine import screener\n")) == ["research/workstreams/ws-99/run.py"]


def test_the_price_code_reached_through_lab0_counts(tmp_path):
    # research.lab0.rebuild imports the engine's scoring inside a function: Phase 0's loop, which the lab reuses
    assert list(_named(tmp_path, "from research.lab0 import rebuild\n")) == ["research/workstreams/ws-99/run.py"]


def test_the_price_code_reached_through_another_script_imported_by_its_bare_name_counts(tmp_path):
    got = script_scan.unguarded(_tree(tmp_path, {"run.py": "import shared\n" + MAIN, "shared.py": "from engine import screener\n"}))

    assert list(got) == ["research/workstreams/ws-99/run.py"]            # shared.py is not run on its own: it is not named


def test_a_script_that_imports_the_lab_is_guarded_whatever_module_of_it_and_in_whatever_order(tmp_path):
    assert _named(tmp_path, "from engine import screener\nfrom research.lab import paths\n") == {}
    assert _named(tmp_path / "b", "import research.lab\nfrom engine import price_history\n") == {}
    assert _named(tmp_path / "c", "from research.lab.paths import raw\nfrom research.lab0 import rebuild\n") == {}


def test_the_lab_reached_through_another_script_guards_too(tmp_path):
    got = script_scan.unguarded(_tree(tmp_path, {"run.py": "import shared\nfrom engine import screener\n" + MAIN,
                                                 "shared.py": "from research.lab import paths\n"}))

    assert got == {}


def test_loading_a_lab_module_by_its_file_is_not_importing_the_lab(tmp_path):
    # the production reader loads two lab modules by path, from the main folder: that does not run
    # research/lab/__init__.py, so it puts no guard in place
    text = ("import importlib.util\nfrom engine import screener\n"
            "spec = importlib.util.spec_from_file_location('lab_paths', 'research/lab/paths.py')\n")

    assert list(_named(tmp_path, text)) == ["research/workstreams/ws-99/run.py"]


def test_a_script_that_reaches_no_price_code_needs_no_guard(tmp_path):
    # the production reader: lab0's guard, the database session, the engine's settings; no price code
    assert _named(tmp_path, "from research.lab0 import guard\nfrom engine import universe\n") == {}


def test_a_file_that_is_not_run_is_not_judged_on_its_own(tmp_path):
    got = script_scan.unguarded(_tree(tmp_path, {"helper.py": "from engine import price_history\n"}))

    assert got == {}


def test_a_script_of_the_lab_itself_is_inside_the_guard(tmp_path):
    got = script_scan.unguarded(_tree(tmp_path, {}, extra={"research/lab/tool.py": "from engine import price_history\n" + MAIN}))

    assert got == {}


def test_the_price_code_the_scan_looks_for_is_what_the_guard_guards():
    assert set(script_scan.PRICE_CODE) == set(price_source.GUARDED) == {"engine.price_history", "engine.data_sources.yfinance_client"}


# --- the program's own scripts --------------------------------------------------------------------------

# Phase 0's scripts were written before the lab existed and are on `main`, where there is no research.lab
# to import. They are NOT changed here (the owner: "not a lab0 edit"; Phase 0's record is kept as it ran). They
# are outside the guard, said plainly, and listed so that the list can only shrink: a script that is not
# in it fails the test, and so does a name left in it that no longer belongs. All 24 are Phase 0's.
# The owner, 8 Dec 2026: "The 24 Phase 0 scripts: leave them as they ran. Any one run again in Phase 1 gets the
# import line then." So before one of these is run again: add `import research.lab` to it and take it off.
PHASE_0_OUTSIDE_THE_GUARD = {f"research/workstreams/ws-00/{name}.py" for name in (
    "bot_decision_check", "bot_path_check", "bt_creator", "bt_golden_cross", "bt_score_bots", "build_return_panel",
    "check_splits_against_alpaca", "cold_pull", "factor_tables", "gate1_loop_equality", "gate2a_stored_points",
    "gate2b_fresh_rebuild", "lean_check", "pull_all_adjusted", "pull_past_members", "pull_split_bars", "s1_split_test",
    "setup_scratch", "splice_effect", "step4_panel_tests", "step4_rescored_tests", "survivorship_column_c",
    "survivorship_stage2", "survivorship_stage34")}


def test_no_research_script_reaches_the_engines_price_code_without_the_guard():
    got = set(script_scan.unguarded(REPO))

    new = sorted(got - PHASE_0_OUTSIDE_THE_GUARD)
    assert not new, (f"{len(new)} research script(s) can reach the engine's price code and never import research.lab, so the "
                     f"price-source guard is not in place when they run: {new}. Import research.lab (any module of it) in the "
                     "script. Do not add it to the Phase 0 list.")
    gone = sorted(PHASE_0_OUTSIDE_THE_GUARD - got)
    assert not gone, f"no longer outside the guard, so take them off the Phase 0 list: {gone}"
    assert len(PHASE_0_OUTSIDE_THE_GUARD) == 24 and all(name.startswith("research/workstreams/ws-00/") for name in PHASE_0_OUTSIDE_THE_GUARD)


def test_the_production_reader_reaches_no_price_code():
    # run from the main folder with only research.lab0: the case the guard's limit was written about
    assert "research/workstreams/phase-1/prod_bars_read.py" not in script_scan.unguarded(REPO)
    assert "research/workstreams/phase-1/prod_bars_read.py" in script_scan.scripts(REPO)
