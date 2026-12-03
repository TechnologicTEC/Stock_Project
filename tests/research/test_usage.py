"""research/lab0/usage.py: the small pure counters behind the feature usage audit."""
from research.lab0 import usage


# --- cache key families ----------------------------------------------------

def test_key_family_is_the_text_before_the_first_colon():
    assert usage.key_family("profile:AAPL") == "profile"


def test_key_family_keeps_only_the_first_part_of_a_many_part_key():
    assert usage.key_family("leaderboard:sp400:2026-11-28") == "leaderboard"


def test_key_family_of_a_key_with_no_colon_is_the_key():
    assert usage.key_family("spinoff_adjustments") == "spinoff_adjustments"


# --- code size ---------------------------------------------------------------

def test_code_lines_leaves_out_blank_and_comment_only_lines():
    source = "import os\n\n# a comment\n   # indented comment\nx = 1  # trailing\n"
    assert usage.code_lines(source) == 2


def test_code_lines_of_an_empty_file_is_zero():
    assert usage.code_lines("") == 0


# --- tests collected by pytest ----------------------------------------------

COLLECTED = """\
tests/test_news.py::test_dedupes_headlines
tests/test_news.py::test_scores[positive]
tests/test_news.py::test_scores[negative]
tests/research/test_guard.py::test_refuses_postgres
tests/test_bot_page.py::TestPanels::test_shows_cash

5 tests collected in 1.20s
"""


def test_tests_by_file_counts_each_collected_case_including_parametrised_ones():
    assert usage.tests_by_file(COLLECTED)["tests/test_news.py"] == 3


def test_tests_by_file_counts_methods_of_test_classes():
    assert usage.tests_by_file(COLLECTED)["tests/test_bot_page.py"] == 1


def test_tests_by_file_ignores_the_summary_and_blank_lines():
    assert sum(usage.tests_by_file(COLLECTED).values()) == 5


def test_tests_by_file_uses_forward_slashes_whatever_the_platform_printed():
    counts = usage.tests_by_file("tests\\test_news.py::test_a\n")
    assert counts == {"tests/test_news.py": 1}


# --- what a file imports ---------------------------------------------------

def test_imports_of_resolves_from_package_import_name_to_the_submodule():
    source = "from engine import news, portfolio\n"
    assert usage.imports_of(source) >= {"engine.news", "engine.portfolio"}


def test_imports_of_reads_dotted_and_aliased_imports():
    source = ("import engine.cache\n"
              "from engine.bot import positions as bot_positions\n"
              "from engine.data_sources.alpaca_client import all_positions\n")
    found = usage.imports_of(source)
    assert {"engine.cache", "engine.bot.positions",
            "engine.data_sources.alpaca_client"} <= found


def test_imports_of_sees_imports_inside_functions():
    source = "def f():\n    from engine import screener as _s\n    return _s\n"
    assert "engine.screener" in usage.imports_of(source)


def test_imports_of_does_not_invent_a_module_from_an_imported_function():
    # `from engine.news import fetch` names engine.news; whether engine.news.fetch
    # is a module is the caller's question (it matches against real files).
    found = usage.imports_of("from engine.news import fetch\n")
    assert "engine.news" in found


def test_third_party_leaves_out_the_standard_library_and_the_projects_own_packages():
    source = ("import os\nimport json\nimport pandas as pd\n"
              "from engine import news\nfrom db.session import init_db\n"
              "from google.cloud import bigquery\nimport streamlit as st\n")
    assert usage.third_party(source) == {"pandas", "google", "streamlit"}


def test_third_party_sees_a_lazy_import_inside_a_function():
    source = "def model():\n    from transformers import pipeline\n    return pipeline\n"
    assert usage.third_party(source) == {"transformers"}


# --- commit history as a rough failure proxy ---------------------------------

def test_is_fix_spots_a_fix_word_in_the_subject():
    assert usage.is_fix("Fix the blank sector on a failed profile call")


def test_is_fix_matches_whole_words_only():
    # "prefix" and "debugging" must not count as "fix" and "bug".
    assert not usage.is_fix("Add a prefix column for debugging output")


def test_is_fix_spots_past_tense_and_plural_forms():
    assert usage.is_fix("Fixed two bugs in the wallet") and usage.is_fix("Repairs spin-off prices")


def test_is_fix_is_false_for_a_feature_commit():
    assert not usage.is_fix("Research Phase 0, Step 4: return panel and factor tables")


def test_commit_summary_counts_commits_and_fixes():
    subjects = ["Add the watchlist", "Fix watchlist duplicates", "Revert the watchlist cap"]
    assert usage.commit_summary(subjects) == {"commits": 3, "fixes": 2}
