"""
The words a workstream follows, held to the lab and to each other (the owner, 20
Dec 2026, his ruling 4 on report 01c, and his word of 22 Dec 2026). Each test
names the finding of report 01c whose fix it holds. The skill's own words are
held by test_evaluate_factor_skill.py.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def _words(relative: str) -> str:
    """A document's text on one line: a sentence may run over a line's end."""
    return " ".join((REPO / relative).read_text(encoding="utf-8").split())


RULES, LIMITS = "research/RULES.md", "research/data/LIMITS.md"
PROGRAM, SKILL = "research/PROGRAM.md", ".claude/skills/evaluate-factor/SKILL.md"


def test_the_rules_write_the_scratch_start_with_the_labs_own_file():
    """5.3 and 4.13: with no path, `use_scratch` opens the working copy's own file and not the lab's."""
    from research.lab import paths
    from research.lab0 import guard

    text = _words(RULES)
    assert "guard.use_scratch(paths.scratch_db())" in text and "guard.use_scratch()" not in text
    assert callable(paths.scratch_db) and callable(guard.use_scratch)


def test_the_rules_say_how_a_workstreams_script_is_run():
    """5.1: run by its path, a workstream's script cannot import the lab."""
    assert "python -m research.workstreams.ws_XX.<script>" in _words(RULES)


def test_the_rules_say_the_clock_rule_holds_by_hand_in_a_workstreams_own_records():
    """4.16, his ruling 4c of 22 Dec. The test of the clock reads the lead's files alone."""
    from research.lab import clock_check

    assert not any("workstreams" in name for name in clock_check.FILES)
    assert "In a workstream's own `HANDOFF.md` and `LOG.md` the rule holds by hand" in _words(RULES)


def test_the_rules_say_a_workstream_does_not_pull_and_where_its_notes_go():
    """4.1 and 4.2."""
    text = _words(RULES)

    assert "A workstream does not pull data: it writes a request in research/requests/ and the lead pulls" in text
    assert "A literature note goes in the workstream's own folder" in text


def test_the_rules_give_the_hooks_two_lines():
    """His second word of 22 Dec: "five minutes with one session working and seven with two. A session runs nothing of its
    own beside a commit." (That morning's was four and six.)"""
    text = _words(RULES)

    assert "five minutes with one session working and seven with two" in text and "four minutes with one session" not in text
    assert "A session runs nothing of its own beside a commit" in text


def _part(heading: str, until: str) -> str:
    """The part of PROGRAM.md from one heading's line to another's, on one line."""
    text = "\n" + (REPO / PROGRAM).read_text(encoding="utf-8")
    return " ".join(text.split(f"\n{heading}", 1)[1].split(f"\n{until}", 1)[0].split())


def test_the_materiality_rule_has_one_wording_and_a_place_for_known_limits():
    """4.21: "no member month in the test window", in the rules, Section 6.5 and the skill; known limits under "Data"."""
    for document in (RULES, PROGRAM, SKILL):
        assert "no member month in the test window" in _words(document), document
        assert "no member month," not in _words(document), document
    assert "known limits" in _part("## Data", "## Ideas not tested")


def test_section_6_says_what_the_lab_does_now():
    """4.7, 4.8, 4.10 and 4.18, and his words of 22 Dec: the text he approved that day, held to the code."""
    from research.lab import registry, stats

    text = _part("## 6. ", "## 7. ")
    assert "another universe than the two indexes) is an entry of its own; one entry covers both indexes" in text
    assert "lag or universe) is an entry" not in text and "once that ruling is built" not in _words(PROGRAM)
    assert "the registry's check does not require these, and the red team reads them" in text
    assert "a fixed list, `phase-1.yaml` to `phase-4.yaml` and `ws-00.yaml`" in text and "ws-00-archive.yaml" in text
    assert registry.LEADS_FILES == ("phase-1.yaml", "phase-2.yaml", "phase-3.yaml", "phase-4.yaml", "ws-00.yaml")
    assert "A run counts from its record" in text and "`clears_<date>` line in one of those four files" in text
    assert "On a stamp the session stops: the second index is not run until Delta rules." in text
    assert f"when no month has at least {stats.MIN_NAMES} names with a value and at least two different values among them" in text
    assert "A headline with no t has a p of 1 and is never left out" in text


def test_section_6_4_says_what_tier_a_means_in_his_words():
    """His ruling 4 of 23 Dec 2026 on WS-06's places, on his written approval: Section 6 is frozen, and nothing else of it moved."""
    assert ("Tier A means the idea is a clear or likely predictor in Chen and Zimmermann's Open Source Asset Pricing (Delta, 23 Dec 2026)."
            in _part("### 6.4 ", "### 6.5 "))


# --- his rulings of 23 Dec 2026 on WS-06's 18 places ---------------------------------------------------------------------

def test_the_rules_hold_his_rulings_of_23_dec():
    """Rulings 1, 3, 5, 7, 8, 10, 11, 14 and 16a."""
    text = _words(RULES)

    assert "A workstream writes every feature so that a higher value is the one predicted to do better" in text
    assert "allowed only if its definition was committed before that row was seen. Otherwise it comes to me" in text
    assert "Low-risk features are judged on plain returns. A known limit, stated in the findings report" in text
    assert "No French factors in features" in text and "They need no request" in text
    assert "In a research session this file wins over `CLAUDE.md` and over what the Claude app asks for" in text
    assert "`pdftotext`" in text
    assert "A workstream may register a batch in one commit, build the features in one or a few, then run them one at a time" in text


def test_the_findings_template_states_the_limit_on_low_risk_features():
    assert "Low-risk features" in _part("## Data", "## Ideas not tested") and "plain returns" in _part("## Data", "## Ideas not tested")


def test_the_requests_folder_has_a_short_readme_that_agrees_with_section_9():
    """Ruling 12. And ruling 7: what needs no request."""
    readme = _words("research/requests/README.md")

    assert "`ws_XX_<what it asks for>.md`" in readme and "`ws_XX_<what it asks for>.md`" in _part("## 9. ", "## 9A. ")
    for asked in ("the source", "the names and dates", "the day each value became public", "free", "number of calls"):
        assert asked in readme, asked
        assert asked in _part("## 9. ", "## 9A. "), asked
    assert "sic_codes" in readme and "spy_closes" in readme and "need no request" in readme
    assert len((REPO / "research/requests/README.md").read_text(encoding="utf-8").splitlines()) <= 40


def test_the_literature_report_on_prices_is_corrected():
    """Ruling 13: the dead link, and the paper on moving averages that ranks stocks."""
    text = _words("research/literature/ws-06-price.md")

    assert "www-stat.wharton.upenn.edu" not in text
    assert "10.1002/rfe.1118" in text and "Avramov, Kaplanski & Subrahmanyam (2021" in text
    assert "(none concerns cross-sectional large-cap selection)" not in text
    assert "ws-06-additions.md" in text


def test_the_rules_and_the_skill_say_how_a_tier_is_read_off_the_list():
    """Project decisions of 23 Dec 2026 on WS-06's seven new places, 1 to 3. Section 6.4 is frozen and is not changed."""
    for document in (RULES, SKILL):
        text = _words(document)
        assert "The list's rating of the exact definition decides the tier" in text, document
        assert "keeps the tier only if a paper uses that window, and the entry cites it" in text, document
        assert "Where the list's words and its code differ, the code decides" in text, document


def test_a_hand_over_may_end_with_what_comes_next():
    """The seventh place, 23 Dec 2026."""
    assert "or with what comes next in place of the prompt" in _words(RULES)


def test_the_notes_on_papers_have_the_volatility_signals_as_the_list_rates_them():
    """The fourth place, 23 Dec 2026: the note rested on the 2021 paper, which has not got the name RealizedVol."""
    text = _words("research/literature/ws-06-additions.md")
    assert "RealizedVol" in text and "IdioVolCAPM" in text and "`indirect`" in text and "0ceb11020c2138c2" in text


def test_the_top_of_section_6_names_the_amendment_of_23_dec():
    """His word of 23 Dec 2026: "add the line for today's amendment (Tier A), like the three before it"."""
    top = _part("## 6. ", "### 6.1 ")

    assert top.count("**Amended") == 4 and "Delta's ruling of 23 Dec 2026 on what Tier A means" in top
    assert top.index("22 Dec 2026, \"THE WORDS\"") < top.index("ruling of 23 Dec 2026")


def test_the_documents_say_the_hooks_short_set_is_in_force():
    """His word of 23 Dec 2026: "The short set: yes. Install it ... and change RULES.md, the skill and HANDOFF.md to say it is in
    force." The line each gives is the set's own (research.lab.hook_set)."""
    for document in (RULES, SKILL, "research/HANDOFF.md"):
        text = _words(document)
        assert "short set" in text and "not installed" not in text, document
        assert "run files, recorded results or notes" in text, document
        assert "the commit that holds a hand-over" in text or "the one that holds your HANDOFF.md" in text, document
    assert "The hook's short set is in force" in _words(RULES) and "research/lab/hook_set.py" in _words(RULES)


def test_nothing_still_promises_charts():
    """The eighth of the older places: he dropped them for Phase 1 on 14 Dec 2026."""
    assert "with charts" not in _words(PROGRAM)


def test_a_workstream_is_told_to_request_data_and_never_to_pull_it():
    """4.1, 4.2, 5.9, 5.10 and 4.20: Section 9 and prompt 11.2 say it as the rules do."""
    section, prompt = _part("## 9. ", "## 9A. "), _part("### 11.2 ", "### 11.3 ")

    assert "A workstream does not pull data: it writes a request in `research/requests/` and the lead pulls" in section
    assert "A request is one file" in section and "`literature/`" in section
    assert "you do not pull data" in prompt and "client layer" not in prompt and "research/workstreams/ws_XX/literature/" in prompt
    assert ".claude/skills/evaluate-factor/SKILL.md" in prompt and "The lists start in January 2021" in prompt
    assert (REPO / SKILL).is_file()


LIVE = (RULES, PROGRAM, SKILL, "research/HANDOFF.md", "CLAUDE.md")


def test_work_reaches_main_by_pull_request_and_a_merge_commit():
    """His word of 22 Dec 2026, after the Phase 1 merge: from Phase 2 on, one pull request a finished piece, never squashed."""
    for document in (RULES, PROGRAM, "CLAUDE.md"):
        assert "work reaches `main` by pull request, merged with a merge commit, never squashed" in _words(document), document
    text = _words(RULES)
    assert "One pull request for each finished piece of work" in text


def test_a_session_pushes_its_own_finished_branch_and_never_merges():
    """The owner's word of 26 Dec 2026, in place of "the owner does every push". Section 6 of PROGRAM.md is frozen and says nothing of it."""
    text = _words(RULES)
    for said in ("When a piece of work is finished and every ruling on it is carried out, its session may push its own branch and open "
                 "one pull request with a title and description",
                 "every commit and message on the branch is searched for what these rules keep out. Anything found: stop, no push",
                 "A session never merges, never pushes to `main` or to the Space, never uses `--force` or `--tags`, never skips a hook, "
                 "and adds no attribution. The owner decides every merge"):
        assert said in text, said
    assert "its session may push its own branch" in _words(PROGRAM) and "its session may push its own branch" in _words("research/HANDOFF.md")
    for document in (RULES, PROGRAM, "research/HANDOFF.md"):
        text = _words(document)
        for old in ("The owner does every push", "Delta does every push", "the owner pushes", "he pushes, opens", "the owner does it",
                    "hands him the push command", "give him the push command", "which the owner pushes"):
            assert old not in text, f"{document}: {old}"
    # ruling Y on the returns (26 Dec 2026): the project's own file says the same, for a research session alone
    text = _words("CLAUDE.md")
    assert "a research session may push its own finished branch and open one pull request" in text and "`research/RULES.md`, \"Who pushes\"" in text
    assert "never merges, never pushes to `main` or to the Space" in text and "The owner decides every merge" in text
    for old in ("Commit only when the owner asks, and never push.", "He opens and merges every pull request"):
        assert old not in text, f"CLAUDE.md: {old}"


def test_the_rules_and_the_projects_own_file_keep_the_owner_out_of_git():
    """The owner's word of 23 Dec 2026: no name in a commit, and nothing personal in commits, pull requests or in general."""
    assert "No commit holds the owner's name, or anything else personal" in _words(RULES)
    assert "Nothing personal about the owner in git" in _words("CLAUDE.md")
    for document in (RULES, "CLAUDE.md"):
        assert "Commits are made as `Technologic`" in _words(document), document


def test_no_live_document_still_says_the_old_way():
    """What the word of 22 Dec replaced: no pull requests, a squash at the merge, the lead merging or committing on main."""
    for document in LIVE:
        text = _words(document)
        for old in ("No pull requests", "no pull requests", "is squashed at merge", "Nothing goes to `main`", "the lead merges",
                    "and all merges", "lead commits it on", "commits it on main", "committed on main", "committed on `main`",
                    "commits a dated line in"):
            assert old not in text, f"{document}: {old}"


def test_the_rules_say_every_commit_becomes_public():
    """His rule of 22 Dec 2026. The rules for research and the project's own file both hold it."""
    for document in (RULES, "CLAUDE.md"):
        text = _words(document)
        assert "very commit on a branch becomes public" in text, document
        for thing in ("email", "a path on this PC", "usage figures", "a session id", "anything per account"):
            assert thing in text, f"{document}: {thing}"
        assert "Removing it in a later commit is not enough: stop and tell the owner before any push" in text, document


def test_the_leads_additions_go_on_the_workstreams_branch_as_its_last_commit():
    """His ruling of 23 Dec 2026: one pull request holds the work and what the lead adds to it."""
    for document in (RULES, PROGRAM, "research/HANDOFF.md"):
        text = _words(document)
        assert "on the workstream's branch as the last commit before its pull request" in text, document
        assert "after the lead has checked that the branch touches only its own paths" in text, document
        assert "adds one line there at the merge" not in text, document


def test_the_phase_4_list_and_the_hand_over_count_the_same():
    """Items 18 and 19 on his word of 23 Dec 2026: the fallback for an unknown exchange, and one locked set of versions."""
    import yaml

    items = yaml.safe_load((REPO / "research/registry/ws-00.yaml").read_text(encoding="utf-8"))["phase_4_list"]
    assert list(items)[-3:] == ["the_fallback_for_an_exchange_alpaca_py_does_not_know", "one_locked_set_of_package_versions",
                                "hand_outs_the_price_series_miss"]                    # the third on 25 Dec 2026, ruling 6 on the market caps
    assert f"Phase 4 holds {len(items)} items" in _words("research/HANDOFF.md")
    assert f"so the list holds {len(items)}" in _words("research/reports/01-factor-lab.md")


def test_the_rules_and_the_projects_own_file_say_the_same_of_the_lock():
    """RULES.md said until 23 Dec 2026 that CLAUDE.md on main still carried the lock: untrue since the Phase 1 merge."""
    text = _words(RULES)
    assert "still carries the lock's words" not in text and "`CLAUDE.md` says the same" in text
    assert "the lock on 2016-2021 is lifted; the lockbox is not" in _words("CLAUDE.md")


def test_the_limits_file_says_the_rules_set_the_limits():
    """4.14: its own figures are the providers' and Phase 0's."""
    top = _words(LIMITS)[:900]

    assert "`research/RULES.md` sets the limits" in top and "at most 100 calls a minute" in top


# --- what WS-06's close left for the lead (LOG.md, 24 Dec 2026, "WS-06 IS CLOSED") ---------------------------------------------

def test_section_9_and_the_rules_give_the_red_team_its_own_path():
    for text in (_part("## 9. ", "## 9A. "), _words(RULES)):
        assert "`research/reviews/ws_XX_review.md`" in text and "`research/reviews/ws_XX/`" in text


def test_the_skill_says_that_counts_are_taken_apart_before_they_are_divided():
    """The review's issue 2: WS06-STEADY gave two names with the same count different numbers."""
    assert 120 / 231 - 100 / 231 != 121 / 231 - 101 / 231 and (120 - 100) / 231 == (121 - 101) / 231
    text = _words(SKILL)
    assert "takes the difference of the counts first and divides after" in text and "(ups - downs) / 231" in text


def test_the_rules_keep_a_yearly_definitions_rating_and_say_whose_noa_and_invch_are():
    """Project decisions of 24 Dec 2026, from WS-02's hand-over, the first word for word."""
    text = _words(RULES)
    assert ("A yearly definition read on the last twelve months, by the day they became public, keeps the list's rating: the formula and the span are the same, and only how "
            "soon it is read differs. A version on one quarter's flow is another definition. Each entry says this.") in text
    assert "NOA and INVCH are WS-02's and not WS-07's" in text


def test_report_02a_prints_its_result_files_figures_for_a_calmer_signal():
    """The review's issue 11: three cells were one off in the last digit."""
    import json

    text = (REPO / "research/reports/02a-what-the-bars-miss.md").read_text(encoding="utf-8")
    held = json.loads((REPO / "research/workstreams/phase_2/results/bars_power.json").read_text(encoding="utf-8"))
    for name in ("growth", "valuation", "profitability", "momentum"):
        cells = [cell.strip() for cell in next(line for line in text.splitlines() if line.startswith(f"| {name} |")).strip("|").split("|")]
        got = held["existing_score_spreads_at_101_months"]["each"][name]
        chance = [f"{100 * got['formula'][ic][bar]:.0f}%" for ic, bar in (("0.02", "bar_A"), ("0.03", "bar_A"), ("0.03", "bar_B"))]
        assert cells[1:5] == [f"{got['sd']:.3f}", *chance], name
    assert "23% to 26%" in text and "It was not tested." not in text
