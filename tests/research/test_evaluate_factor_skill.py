"""
The evaluate-factor skill as saved (the owner, 12 Dec 2026, his point 3c: "Save
the skill with skill-creator, as Section 9A.1 says").

The text he approved is kept in research/plans/evaluate-factor-skill-draft.md.
The saved skill, .claude/skills/evaluate-factor/SKILL.md, must be that text
word for word, so the two cannot drift apart; and what its steps name in the
lab must be there.
"""
from __future__ import annotations

import importlib
import re
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]
SAVED = REPO / ".claude" / "skills" / "evaluate-factor" / "SKILL.md"
APPROVED = REPO / "research" / "plans" / "evaluate-factor-skill-draft.md"


def _approved_text() -> str:
    """The fenced block under "## The skill's text" of the file that holds what he approved."""
    text = APPROVED.read_text(encoding="utf-8").replace("\r\n", "\n")
    after = text.split("## The skill's text\n", 1)[1]
    return after.split("```\n", 1)[1].split("\n```\n", 1)[0] + "\n"


def _saved_text() -> str:
    return SAVED.read_text(encoding="utf-8").replace("\r\n", "\n")


def test_the_saved_skill_is_the_approved_text_word_for_word():
    assert _saved_text() == _approved_text()


def test_the_saved_skill_has_a_skills_front_matter_and_is_short_enough_to_be_read_whole():
    text = _saved_text()
    assert text.startswith("---\n")
    front = yaml.safe_load(text.split("---\n", 2)[1])

    assert front["name"] == "evaluate-factor" == SAVED.parent.name
    assert "factor" in front["description"] and len(front["description"]) <= 1024 and set(front) == {"name", "description"}
    assert len(text.splitlines()) < 500


def test_everything_the_skills_steps_name_in_the_lab_is_there():
    text = _saved_text()
    named = {"research.lab.features.interface": ("Feature", "Label", "Lookahead"), "research.lab.prices": (), "research.lab.loader": (),
             "research.lab.returns": (), "research.lab.pull": ("no_network",), "research.lab.run_settings": ("for_index",),
             "research.lab.harness": ("evaluate", "write")}
    for module, parts in named.items():
        found = importlib.import_module(module)
        for part in parts:
            assert f"{module}.{part}" in text.replace("\n", " ") or part in text, (module, part)
            assert hasattr(found, part), (module, part)
        assert module in text, module
    settings = importlib.import_module("research.lab.run_settings").Settings
    assert all(hasattr(settings, part) for part in ("months_in", "config", "source"))
    assert 'settings.config(settings.months_in(), purpose="new_feature",' in text and "source=settings.source())" in text
    label = importlib.import_module("research.lab.features.interface").Label
    for part in ("id", "workstream", "inputs", "lag_rule", "expected_sign", "literature_ref"):
        assert part in label.__dataclass_fields__ and part in text, part


def test_the_skills_words_for_the_verdict_are_the_harnesss():
    from research.lab import harness

    text = " ".join(_saved_text().split())                                # a sentence may run over a line's end
    assert f'"{harness.NOT_SHOWN}"' in text and f'"{harness.CLEARS_BOTH}"' in text
    assert "The verdict at the registered tier" in text


# --- session C1 (14 Dec 2026): the skill brought in line with his rulings on report 01a -------------------------------------

def _step(number: int) -> str:
    """One step of the saved skill, its lines joined (a sentence may run over a line's end). A step starts at the line its
    number opens: until 22 Dec 2026 step 6 was read from "Section 6." in the skill's opening, steps 1 to 5 with it."""
    text = "\n" + _saved_text()
    return " ".join(text.split(f"\n{number}. ", 1)[1].split(f"\n{number + 1}. ", 1)[0].split("\n## ", 1)[0].split())


def _indented_after(words: str) -> str:
    """The lines indented seven spaces that follow the line holding `words`, dedented, exactly as the skill has them."""
    lines = _saved_text().splitlines()
    start = next(i for i, line in enumerate(lines) if words in line)
    start = next(i for i in range(start, len(lines)) if lines[i].startswith(" " * 7))
    end = next(i for i in range(start, len(lines)) if not lines[i].startswith(" " * 7))
    return "\n".join(line[7:] for line in lines[start:end]) + "\n"


def _template() -> str:
    """The template entry of step 1."""
    return _indented_after("The template, research/registry/ws_XX.yaml")


def test_step_1_says_the_hook_is_the_check():
    """6.4: "Reword the skill's step 1 to match "the hook is the check"" (RULES.md, 12 Dec 2026, session 3)."""
    step = _step(1)

    assert "the hook is the check" in step and "no second run by hand just before a commit" in step
    assert "run the research tests in a command of their own" not in step and "--no-verify" in step
    assert "research/registry/ws_XX.yaml" in step and "ws-XX.yaml" not in _saved_text()


def test_the_template_entry_passes_the_registrys_check_is_counted_once_and_its_seed_is_in_the_range(tmp_path):
    """6.6: "A template entry in the skill, with the file's header lines and every field; n_variants_tried is 1 for
    each entry"; the file is ws_XX.yaml and its seed inside the range (the hand-over of 14 Dec 2026)."""
    from research.lab import registry

    template = _template()
    assert "XX" in template and "n_variants_tried: 1" in template
    folder = tmp_path / "research" / "registry"
    folder.mkdir(parents=True)
    path = folder / "ws_06.yaml"                                  # the template's seed is WS-06's (the owner, 14 Dec 2026, session C3)
    path.write_text(template.replace("XX", "06"), encoding="utf-8")

    assert registry.check_file(path) == []
    counted = registry.test_count([path])
    data = registry._read(path)[0]
    found = [entry for _, _, entry in registry.entries(data)]
    assert found and counted["total"] == len(found) and counted["not_counted"] == []
    first, last = registry.seed_range("ws_06.yaml")
    assert all(first <= entry["noise_seed"] <= last for entry in found)
    assert all(entry["status"] == registry.PRE_REGISTERED and entry["result"] == "not run" for entry in found)
    assert {"id", "name", "tier", "predicted_sign", "noise_seed", "status", "n_variants_tried", "result"} <= set(found[0])


def test_step_1_warns_that_a_seed_with_a_leading_zero_is_not_the_number_written():
    import yaml

    assert yaml.safe_load("seed: 06000001")["seed"] == 1572865                    # read as an octal number, measured 14 Dec 2026
    assert "no leading zero" in _step(1)


def test_step_5_names_the_scans_rules():
    step = _step(5)

    for words in ("no_network", "use_scratch", "asks the engine for bars", "research.lab.results.write_new", "phase-3.yaml"):
        assert words in step, words


def test_step_6_says_how_new_data_comes_in_and_what_the_harness_checks_since_14_dec():
    step = _step(6)

    assert 'a panel table with a "date" column, the day it became public' in step and "view.table" in step       # 6.1
    assert "tables=" in step and "A feature module never opens a file" in step
    assert "written anywhere else in the registry files" not in step                                              # B1
    assert "seed field" in step and "XX,000,001 to XX,999,999" in step
    assert "working copy that is not clean" in step and "its own stamp" in step
    assert "the registry rule lives in the harness, so a workstream's numbers come only from the harness" in step  # 4.9


def test_step_7_says_evaluate_writes_the_runs_files_and_a_run_again_is_the_leads_word():
    """Since 20 Dec 2026 (2a) evaluate writes them and `write` refuses a new feature's report. The names are the harness's
    own, in backticks (the owner, 22 Dec 2026)."""
    from research.lab import harness, registry

    step = _step(7)

    assert "evaluate writes the run's files itself" in step and "harness.write refuses a new feature's report" in step
    assert "research.lab.harness.write(report, folder)" not in _saved_text()
    assert harness.report_name("<ENTRY-ID>", "<index>") == "<ENTRY-ID>_<index>"
    for name in ("`<ENTRY-ID>_<index>_record1.json`", "`<ENTRY-ID>_<index>.json` and `.md`"):
        assert name in step, name
    assert registry.RUNS_AGAIN in step and "One report per entry and index" in step
    assert "A run counts from its record" in step and "rename both files of the earlier report, the .json and the .md" in step
    assert "commit them: never delete, clean, stash or check them out" in step
    assert f"{registry.LEADS_PHASE_FILES[0]} to {registry.LEADS_PHASE_FILES[-1]}" in step


def test_step_10_gives_the_price_only_figure_as_a_figure_with_no_verdict():
    assert "price-only" in _step(10) and "no verdict" in _step(10)


def test_step_11_and_step_13_give_the_registrys_statuses_and_the_report_path():
    from research.lab import registry

    assert f'"{registry.SUSPECT_STATUS}"' in _step(11)
    step = _step(13)
    assert "report_path" in step and "opens" in step and '"tested' in step


# --- session C3 (14 Dec 2026): each index a run of its own; the template's seed ----------------------------------------------
# The owner, 14 Dec 2026, his word on session C2's finding: "Each index is a run of its own. The run script takes the index;
# the session runs it for the S&P 500, commits that report (the hook is the check), then runs it for the S&P 400 and
# commits that. The clean working copy rule stays as built. The entry's result is recorded only when both reports are
# committed. Change the skill's steps 6, 7 and 13 to say so". The two runs themselves are in test_lab_harness_registry.py.

def test_step_6_says_each_index_is_a_run_of_its_own_and_the_run_script_takes_the_index():
    step = _step(6)

    assert "Each index is a run of its own" in step and "The run script takes the index" in step
    assert "For each index in turn" not in step
    assert step.index("S&P 500") < step.index("S&P 400") and "commit" in step.split("S&P 400", 1)[0]


def test_step_7_says_each_report_is_committed_before_the_next_index_is_run():
    step = _step(7)

    assert "Commit each run's files, unchanged, before the next index is run" in step and "the hook is the check" in step
    assert "The harness refuses a working copy that is not clean" in step


def test_step_13_records_the_result_only_when_both_reports_are_committed():
    assert "only when both reports are committed" in _step(13)


# --- the words of 22 Dec 2026 (his ruling 4 on report 01c, and his approval that day) -----------------------------------------

def test_step_1_asks_for_the_fields_the_red_team_reads_and_the_check_does_not():
    """4.10 and 4.22."""
    import yaml

    from research.lab import registry

    step, entry = _step(1), yaml.safe_load(_template())["questions"][0]
    assert {"rough_size", "horizon", "test_plan", "reason_for_one_index"} <= set(entry)
    # until 23 Dec 2026: "does not ask for these four", as if it asked for the reference, and it does not
    assert "The registry check asks for none of these, nor for the definition or the reference; the red team reads them all" in step
    assert "keeps the hyphen" in step
    assert registry.prefix_of("ws-06") == "WS06-" and registry.prefix_of("ws_06") == ""


# --- his rulings of 23 Dec 2026 on WS-06's 18 places, and the older places that were only words ---------------------------

def test_step_1_says_the_predicted_sign_is_always_1_and_what_tier_a_means():
    """Rulings 1 and 4."""
    from research.lab import registry

    step = _step(1)
    assert registry.WORKSTREAMS_SIGN == 1 and "THE PREDICTED SIGN IS ALWAYS +1" in step and "(+1 or -1)" not in _saved_text()
    assert "write every feature so that a higher value is the one predicted to do better" in step
    assert "a clear or likely predictor in Chen and Zimmermann's Open Source Asset Pricing" in step


def test_the_template_has_the_definition_and_the_prior_evidence():
    """Ruling 17."""
    import yaml

    entry = yaml.safe_load(_template())["questions"][0]
    assert {"definition", "prior_evidence"} <= set(entry) and entry["predicted_sign"] == 1


def test_steps_1_and_6_say_that_a_batch_is_registered_together_and_run_one_at_a_time():
    """Ruling 16a."""
    assert "register a batch of entries in one commit" in _step(1) and "one at a time" in _step(1)
    assert "One entry at a time" in _step(6)


def test_step_2_says_when_an_entry_close_to_a_row_already_seen_is_allowed():
    """Ruling 3."""
    step = _step(2)
    assert "allowed only if its definition was committed before that row was seen" in step and "Otherwise it goes to the owner" in step


def _handed() -> str:
    return _saved_text().split("## What a feature is handed, and what it is not\n", 1)[1].split("\n## ", 1)[0]


def test_one_table_says_everything_a_feature_is_handed_and_what_it_is_not():
    """Rulings 6, 7 and 8. Held to the code: every part of a name the loader hands over, every name of the view, and the two
    ready-made tables are in it."""
    import dataclasses

    from research.lab import feature_tables, loader
    from research.lab.features import interface

    table = _handed()
    for part in dataclasses.fields(loader.Handed):
        assert f".{part.name}" in table, part.name
    view = {name for name in dir(interface.View) if not name.startswith("_")} | {"as_of", "universe", "month"}
    for name in view:
        assert f"view.{name}" in table, name
    for name in feature_tables.NAMES:
        assert f'view.table("{name}")' in table, name
    assert "WS00-L1" in table and "dividends are in it" in table
    not_handed = [row for row in table.splitlines() if row.startswith("|") and row.split("|")[2].strip() == "no"]
    for word in ("volume", "Dividends", "sector", "French factors", "return"):
        assert any(word in row for row in not_handed), word
    assert not any("Market cap" in row for row in not_handed)               # the lab's own are handed over since 23 Dec 2026


def test_the_table_names_every_item_of_the_filed_figures_and_both_meanings_of_the_ten_that_have_two():
    """The owner, 23 Dec 2026: "The ten kept as they are: write both meanings in the skill's table." Held to the code."""
    from research.lab import filed_figures

    table = _handed()
    assert f"{len(filed_figures.ITEMS)} items" in table and "`filed.figures(view, " in table and "`filed.market_caps(view)`" in table
    for item in filed_figures.ITEMS:
        assert item in table, item
    assert len(filed_figures.MEANINGS) == 10
    for item, meanings in filed_figures.MEANINGS.items():
        row = next(row for row in table.splitlines() if row.startswith(f"| {item} |"))
        for tag, meaning in meanings.items():
            assert f"`{tag}`: {meaning}" in row, (item, tag)


def test_the_skill_says_when_a_report_gives_each_tags_share_and_that_the_controls_skip_a_quarter():
    from research.lab import filed_figures

    table = _handed()
    said = next(part for part in table.split("\n\n") if "share of its values that came from each tag" in part)
    assert all(item in said for item in filed_figures.SAY_THE_TAGS) and "filed.share_by_tag" in said
    assert "a blank is not a zero" in table.lower() and "four controls" in table and "fourth quarter" in table


def test_the_skill_says_what_the_rulings_on_the_filed_figures_ask_of_an_entry():
    """The owner, 24 Dec 2026, on report 02b, Section 5: points 1, 3 and 4, and gross profit's thinner years."""
    from research.lab.features import filed

    paragraphs = [" ".join(part.split()) for part in _handed().split("\n\n")]
    bank = next(part for part in paragraphs if "bank's revenue" in part.lower())
    assert "before its interest cost" in bank and "says what it does with banks" in bank
    zero = next(part for part in paragraphs if part.startswith("**A blank is not a zero.**"))
    assert "may_be_zero" in filed.COLUMNS and "may_be_zero is True" in zero and "only if the registered definition says so" in zero
    bases = next(part for part in paragraphs if part.startswith("**Two bases.**"))
    assert "over 10%" in bases and "no later tag" in bases and "Revenue alone" in bases
    gross = next(part for part in paragraphs if "gross_profit gives its coverage by year" in part)
    assert "2016 to 2018" in gross
    below = next(part for part in paragraphs if part.startswith("**Below zero.**"))
    assert "research.lab.filed_figures.NEVER_BELOW_ZERO" in below and "revenue, income, tax" in below
    scale = next(part for part in paragraphs if part.startswith("**Another scale.**"))
    assert "a change in the filed share count says in its registered definition what size of change it treats as blank" in scale and "filed.market_caps" in scale


def test_the_skill_gives_the_tags_of_every_item_that_has_more_than_one():
    """The owner, 24 Dec 2026, on issue 5 of the red team's review: "the tags of every item with more than one, not ten of them"."""
    from research.lab import filed_figures

    every = {**filed_figures.MEANINGS, **filed_figures.OTHER_MEANINGS}
    assert set(every) == {name for name, item in filed_figures.ITEMS.items() if len(item.tags) > 1} and not set(filed_figures.MEANINGS) & set(filed_figures.OTHER_MEANINGS)
    for item, meanings in filed_figures.OTHER_MEANINGS.items():
        assert tuple(meanings) == filed_figures.ITEMS[item].tags, item
        row = next(row for row in _handed().splitlines() if row.startswith(f"| {item} |"))
        assert all(f"`{tag}`: {meaning}" in row for tag, meaning in meanings.items()), item


@pytest.mark.parametrize("starts, holds", [
    ("**A blank is not a zero.**", ("nothing but zero had been filed for the line, under any tag on the lab's lists", "for a balance, up to 374 days back")),
    ("**What `may_be_zero` means.**", ("nothing but zero was filed under this item's tags or any other tag for the same line (research.lab.filed_other_tags)", "up to 374 days back",
                                       "It does not mean that the company has none", "The lists are not complete", "an interest cost above zero", "none of the five")),
    ("**The year before**", ("first filed", "a later version is never used", "over 10%", "less often than the figure", "gives the coverage of `before`", "a merger", "at a quarter's end")),
    ("**As first filed.**", ("the value first made public", "never used")),
    ("**An item is what the company tagged, not a definition.**", ("mortgage notes", "made from two lines", "gross_profit", "liabilities", "long_term_debt")),
    ("**Which forms are read.**", ("10-K, 10-Q, 20-F and 40-F", "first quarterly or annual report")),
    ("**Whose filings a name is handed.**", ("the company it was that month", "JCI, CB, KNX and AVGO", "late, never early", "DISCK")),
    ("**Two items together.**", ("to divide one by another", "the same day")),
    ("**A figure blanked by a ruling**", ("no tag and no period_end", "a line that was never filed"))])
def test_the_skill_says_the_eight_things_the_red_team_found_it_left_out(starts, holds):
    """The review of the filed figures, Section 5, points 1 to 8 (the owner, 24 Dec 2026: "All eight points of Section 5 go in the skill")."""
    paragraph = next(part for part in (" ".join(part.split()) for part in _handed().split("\n\n")) if part.startswith(starts))

    assert [words for words in holds if words not in paragraph] == []


def test_the_skill_lists_the_items_whose_blank_may_be_a_zero():
    from research.lab import filed_figures

    paragraph = next(part for part in _handed().split("\n\n") if part.startswith("**What `may_be_zero` means.**"))
    assert {item for item in filed_figures.ITEMS if re.search(rf"\b{item}\b", paragraph)} == filed_figures.MAY_BE_ZERO


def test_the_filed_figures_the_table_names_are_the_ones_the_engine_gives():
    from engine.data_sources import edgar_fundamentals

    row = next(row for row in _handed().splitlines() if ".pit" in row)
    given = edgar_fundamentals.pit_series_from_facts({"facts": {}})
    assert given and all(name in row for name in given), sorted(given)


def test_step_6_says_how_the_labs_own_tables_are_asked_for():
    step = _step(6)
    assert 'settings.lab_tables("sic_codes", "spy_closes")' in step and "need no request" in step
    assert 'settings.lab_tables("filed_figures", "filed_for", "market_caps")' in step


def test_the_older_places_that_were_only_words_say_what_the_code_does():
    """Places 1, 2, 4, 5 and 7 of the eight of 22 Dec 2026 (CHANGELOG.md, "RUN 2")."""
    assert "RESEARCH_DATA_ROOT" in _step(5) and "DataMissingError" in _step(5)
    assert "research/lab/features/ws_XX/" in _step(3) and "No code compares" in _step(3)
    assert '"NOT SHOWN"' in _step(8) and "small letters" in _step(8)
    assert "harness_check: true" in _step(1) and "the lead's" in _step(1)


# --- the combination entry (research/plans/combination-entry-design.md; built 24 Dec 2026) --------------------------------------

def _combination_part() -> str:
    return _saved_text().split("## The combination entry, WSXX-ALL\n", 1)[1].split("\n## ", 1)[0]


def test_the_combinations_template_beside_the_first_template_passes_the_registrys_check(tmp_path):
    """The two templates as they stand, registered in one commit; and the check bites on them: without `combines` it does not pass."""
    from research.lab import registry
    from research.lab.features import combination
    from tests.research.test_lab_registered import _git

    entry = _indented_after("The template of WSXX-ALL")
    folder = tmp_path / "research" / "registry"
    folder.mkdir(parents=True)
    _git(tmp_path, "init", "-q")
    path = folder / "ws_06.yaml"
    both = _template().rstrip("\n") + "\n" + "".join(f"  {line}\n" for line in entry.splitlines())
    path.write_text(both.replace("XX", "06"), encoding="utf-8")

    assert registry.check_file(path) == []
    made = registry._read(path)[0]["questions"]
    assert [one["id"] for one in made] == ["WS06-SHORT-NAME", "WS06-ALL"] and made[1]["combines"] == ["WS06-SHORT-NAME"]
    assert " ".join(made[1]["definition"].split()) == " ".join(combination.DEFINITION.split())
    assert set(made[0]) <= {*made[1], "prior_evidence"} and made[0]["noise_seed"] != made[1]["noise_seed"]

    path.write_text(both.replace("XX", "06").replace("combines", "members"), encoding="utf-8")
    assert any("combines" in one for one in registry.check_file(path))


def test_the_combinations_dated_line_is_read_as_one(tmp_path):
    import yaml

    line = yaml.safe_load(_indented_after("A dated line reads"))["taken_out"]
    assert list(line) == ["WSXX-SHORT-NAME"] and set(line["WSXX-SHORT-NAME"]) == {"date", "reason"}
    assert str(line["WSXX-SHORT-NAME"]["date"]) == "2026-12-28"


def test_the_combinations_module_and_script_are_as_the_skill_writes_them():
    from research.lab import enough_values
    from research.lab.features import combination

    text = " ".join(_combination_part().split())
    assert callable(combination.of) and callable(enough_values.main)
    assert 'combination.of("WSXX-ALL", "ws-XX", [' in text and "TABLES = " in text and "research/lab/features/ws_XX/combined.py" in text
    assert "python -m research.lab.enough_values ws_XX sp500" in text and enough_values.file_name("sp500") in text
    assert "at least 20 names with a value in at least half of the window's months, in both indexes" in text
    assert "before the first entry runs" in text and "no member is taken out for any reason" in text and "The combination is run last" in text
    assert "WSXX-ALL" in _step(1) and "in the same commit" in _step(1) and "combined.py" in _step(3)


def test_step_10_says_what_the_count_of_equal_values_is_for():
    """Ruling 2."""
    assert "equal values cross the edge of a fifth" in _step(10) and "ticker" in _step(10)


def test_step_2_says_one_entry_covers_both_indexes():
    """4.7."""
    assert "another universe than the two indexes" in _step(2) and "One entry covers both indexes" in _step(2)


def test_step_4s_example_runs_exactly_as_it_stands_and_fails_for_a_feature_that_sees_a_later_row():
    """5.5. Nothing is handed to it but the feature under test: its imports are its own (the owner, 22 Dec 2026)."""
    import pandas as pd
    import pytest

    from research.lab.features import interface

    example = _indented_after("4. Test first")
    label = interface.Label(id="WS06-X", workstream="ws-06", inputs=("the month's names",), lag_rule="none", expected_sign=1, literature_ref="none")

    exec(example, {"feature": interface.Feature(label, lambda view, as_of: view.table("mine").set_index("key")["x"])})
    with pytest.raises(AssertionError):
        exec(example, {"feature": interface.Feature(label, lambda view, as_of: pd.Series({"AAA": 9.0}))})


def test_step_5_gives_the_labs_scratch_file_the_module_run_and_no_pulls():
    """5.1, 5.3, 4.13 and 4.1."""
    step = _step(5)

    assert "research.lab0.guard.use_scratch(research.lab.paths.scratch_db())" in step
    assert "also runs inside research.lab.pull.no_network()" in step and "or runs inside" not in step
    assert "python -m research.workstreams.ws_XX.<script>" in step and "A workstream pulls no data" in step


def test_step_6_says_when_a_features_values_are_refused():
    from research.lab import stats

    step = _step(6)
    assert f"no month has at least {stats.MIN_NAMES} names with a value and at least two different values among them" in step
    assert "starts with a zero" in step and "changed since the entry was first committed" in step


def test_step_11s_words_for_a_cleared_entry_say_one_index_has_run_and_the_check_accepts_them(tmp_path):
    """4.8 and 4.9, and the owner, 22 Dec 2026: after a clearance the result does not read a bare "not run"."""
    import re

    from research.lab import registry
    from tests.research.test_lab_registry import BACK_TO_PRE_REGISTERED, _with_the_leads

    step = _step(11)
    assert "STOP: the second index is not run until the owner rules" in step and registry.CLEARS in step
    words = re.search(r'the result "(not run in the sp400; [^"]+)"', step).group(1)
    assert "the sp500 run, stamped and cleared" in words
    assert "result: not run in the S&P 400" in BACK_TO_PRE_REGISTERED
    path = _with_the_leads(tmp_path, BACK_TO_PRE_REGISTERED.replace("result: not run in the S&P 400", f'result: "{words}"'))
    assert registry.check_file(path) == []
    assert registry.registered("WS06-MOM", path.parent)["status"] == registry.PRE_REGISTERED


def test_step_13s_result_line_can_be_read_and_gives_the_reports_words():
    """2b and his word of 22 Dec: the two reports' own words, in quotes, since the clause holds a colon."""
    import yaml

    from research.lab import harness, registry

    line = _indented_after("the clause holds a colon")
    result = yaml.safe_load(line)["result"]
    assert harness.NOT_SHOWN in result
    assert registry._clause_problems("the report", {"the_sp400s_clause": {"on_the_predicted_side": True}}, result.lower()) == []
    step = _step(13)
    assert "PUT THE RESULT IN QUOTES" in step
    for words in (f"{registry.CLAUSE_SIDE}: yes", f"{registry.CLAUSE_BOTH}: yes", registry.CLAUSE_ANSWERS[None]):
        assert words in step, words


def test_step_14_gives_the_materiality_rule_in_the_rules_words():
    """4.21: one wording, and where a workstream's known limits go."""
    assert "no member month in the test window" in _step(14) and 'in your findings report under "Data"' in _step(14)


def test_the_templates_seed_is_a_real_one_with_no_leading_zero():
    """The owner, 14 Dec 2026, session C3: "the skill's template shows a real seed with no leading zero (noise_seed: 6000101,
    for WS-06) in place of XX000101"."""
    template = _template()

    assert "noise_seed: 6000101" in template and "XX000101" not in _saved_text()


def test_step_8_says_the_sp400s_report_opens_with_its_clause_and_gives_no_verdict_at_the_tier():
    """The owner, 12 Dec 2026, session 4: "The skill's step 8: add that the S&P 400's report opens with "the S&P 400's
    clause" and gives no verdict at the tier. On my word." The label is the harness's own."""
    from research.lab import harness

    text = " ".join(_saved_text().split())
    step_8 = text.split("8. THE HEADLINE", 1)[1].split("9. THE SIGN ROWS", 1)[0]
    assert f"The S&P 400's report opens with \"{harness.THE_SP400S_CLAUSE}\" and gives no verdict at the tier." in step_8
