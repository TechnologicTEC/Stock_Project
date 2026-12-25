"""
The registry check (plan task 2.16): each registry file's shape, and the
program's test count ("count every test", PROGRAM.md principle 3).

A bad entry is NAMED, never skipped: a registry that reads "not run" for a
check that was run cost three hours on 7 Dec 2026.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

import pytest

from research.lab import registry
from tests.research.kept import Folder
from tests.research.test_lab_registered import _git, _init

# A WORKSTREAM'S FILE. Since 14 Dec 2026 (the owner, 4.5 and 6.9 on report 01a) the check opens the report a tested entry of a
# workstream's file names, and a block named like the lead's gates is counted there: the gate this file held until then
# is in the lead's file below.
#
# SINCE 20 DEC 2026 (the owner, his ruling 2b on report 01c): "the registry's check holds a "tested" entry to its reports:
# both indexes; tier, sign, seed and verdict as the reports have them; each report tracked and unchanged since its
# commit. Every status after "pre-registered" needs its reports." So the tested entry here carries its tier, sign and
# seed, a result that reads the S&P 500 report's verdict, and both reports, committed in a git working copy of its own.
SP500 = "research/workstreams/ws_06/results/WS06-MOM_sp500.json"
SP400 = "research/workstreams/ws_06/results/WS06-MOM_sp400.json"
# The result is in quotes: the clause's words hold a colon ("on the predicted side: yes"), and YAML cannot read a line with
# a second one unless it is quoted (met on 22 Dec 2026).
RESULT = "result: \"+0.02, not shown (t 1.2); the S&P 400's clause, on the predicted side: yes\""
GOOD = f"""
workstream: ws-06
registered_on: 2026-12-10
registered_by: a workstream session
questions:
  - id: WS06-MOM
    name: twelve-month momentum
    tier: A
    predicted_sign: 1
    noise_seed: 6000001
    status: tested (monthly grid)
    n_variants_tried: 3
    {RESULT}
    report_path:
      - {SP500}
      - {SP400}
  - id: WS06-REV
    name: one-month reversal
    status: pre-registered
    n_variants_tried: 0
    result: not run
"""

# A LEAD'S FILE: its reports are named in words, often several files an entry (measured on the program's own registry,
# 14 Dec 2026), and are not opened.
LEADS = """
workstream: phase-1
registered_on: 2026-12-04
gates:
  - id: P1-G1
    name: a gate
    status: tested
    n_variants_tried: 2
    result: passed
    report_path: research/workstreams/phase-1/results/gate_checks.json (and the gate's other files)
questions:
  - id: P1-MOM
    name: a question of the lead's
    status: tested
    n_variants_tried: 1
    result: +0.02
    report_path: research/workstreams/phase-1/results/mom.json, mom_sp400.json
"""


def _report(root: Path, relative: str, entry_id: str, *, stamped: bool = False, universe: str | None = None, tier="A", sign=1,
            seed=6000001, reads: str = "not shown", side: bool | None = True, both: bool | None = None) -> Path:
    """A harness report as `evaluate` writes one, with what the check reads: the entry it was made from (its id, tier,
    predicted sign and noise seed), its index, the S&P 500's verdict at the registered tier (the S&P 400's report gives
    none), and whether it may be recorded as tested (False where the alarm stamped it "suspect: treat as a bug until
    explained"). The S&P 400's report gives its clause: `side`, whether the headline is on the predicted side, and for a
    Tier B entry `both`, whether it clears both bars at 5%. The index is read from the file's name unless given. Not
    committed: `_commit` does that."""
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    universe = universe or ("sp400" if "sp400" in path.name else "sp500")
    path.write_text(json.dumps({"feature": {"id": entry_id}, "purpose": "new_feature", "universe": universe,
                                "registered": {"id": entry_id, "tier": tier, "predicted_sign": sign, "noise_seed": seed},
                                "verdict_at_the_registered_tier": {"reads": reads} if universe == "sp500" else None,
                                "the_sp400s_clause": None if universe == "sp500" else
                                {"on_the_predicted_side": side, **({} if tier == "A" else {"clears_both_at_5_percent": both})},
                                "stamp": "suspect: treat as a bug until explained" if stamped else None,
                                "may_be_recorded_as_tested": not stamped}), encoding="utf-8")
    return path


def _commit(root: Path, message: str = "the registry and its reports") -> None:
    """Everything in the made-up working copy committed (a git repository is made the first time)."""
    if not (root / ".git").exists():
        _init(root)
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "--allow-empty", "-m", message)


def _file(tmp_path: Path, text: str, name: str = "ws_06.yaml", *, stamped: bool = False) -> Path:
    """The registry file, where a working copy keeps it (<root>/research/registry/<name>), with the two reports GOOD's
    tested entry names beside it in that working copy, all committed. stamped: the S&P 500's report is stamped.

    In a folder with nothing in it yet, the same file is committed once in a process, and the repository is written out as
    new files for each test that asks for it (tests/research/kept.py). Anywhere else it is one commit more, as it stands."""
    path = tmp_path / "research" / "registry" / name
    if tmp_path.exists() and any(tmp_path.iterdir()):
        _write_and_commit(tmp_path, path, text, stamped)
        return path
    of = (text, name, stamped)
    if of not in _KEPT:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as made:      # git leaves read-only files
            _write_and_commit(Path(made), Path(made) / "research" / "registry" / name, text, stamped)
            _KEPT[of] = Folder.read(made)
    _KEPT[of].write(tmp_path)
    return path


_KEPT: dict[tuple, Folder] = {}                  # {(the registry file's text, its name, stamped): the repository git made of it}


def _write_and_commit(root: Path, path: Path, text: str, stamped: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    _report(root, SP500, "WS06-MOM", stamped=stamped)
    _report(root, SP400, "WS06-MOM")
    _commit(root)


def test_a_well_formed_file_has_no_problem(tmp_path):
    assert registry.check_file(_file(tmp_path, GOOD)) == []


@pytest.mark.parametrize("change, said", [
    (("    name: one-month reversal\n", ""), "WS06-REV: no name"),
    (("status: pre-registered\n    n_variants_tried: 0", "status: nearly done\n    n_variants_tried: 0"), "WS06-REV: the status 'nearly done'"),
    (("  - id: WS06-REV", "  - id: WS06-MOM"), "WS06-MOM: the id is used twice"),
    (("  - id: WS06-REV", "  - id: WS07-REV"), "WS07-REV: the id does not start with WS06-"),
    (("    result: \"+0.02, not shown", "    result: \"not run, not shown"), "WS06-MOM: the status says tested and the result reads 'not run'"),
    ((f"    {RESULT}\n", ""), "WS06-MOM: no result"),
    ((f"    report_path:\n      - {SP500}\n      - {SP400}\n", ""), "WS06-MOM: tested, and no report path"),
    (("    n_variants_tried: 0\n    result: not run", "    n_variants_tried: 0\n    result: +0.01 (t 0.4)"), "WS06-REV: the status says pre-registered and there is a result"),
    (("workstream: ws-06\n", ""), "the file names no workstream"),
])
def test_a_bad_entry_is_named(tmp_path, change, said):
    old, new = change
    assert old in GOOD

    problems = registry.check_file(_file(tmp_path, GOOD.replace(old, new, 1)))

    assert any(said in problem for problem in problems), problems


# --- a higher value is the one predicted to do better (the owner, 23 Dec 2026, his ruling 1 on WS-06's places) --------------------
# "A workstream writes every feature so that a higher value is the one predicted to do better. In a workstream's file the
# registry check refuses any predicted sign but +1." The harness does not turn a feature round: with a sign of -1 its top
# fifth, its figure over SPY and its turnover would be about the stocks predicted to do worst.

@pytest.mark.parametrize("sign", ["-1", "0", "2", "'+1'", "true", "1.0", "none (measurement only)", "null"])
def test_a_workstreams_entry_with_any_predicted_sign_but_1_is_named(tmp_path, sign):
    entry = f"  - id: WS06-LOW\n    name: low volatility\n    predicted_sign: {sign}\n    status: pre-registered\n    result: not run\n"

    problems = registry.check_file(_file(tmp_path, GOOD + entry))

    assert len(problems) == 1 and "WS06-LOW: the predicted sign is" in problems[0], problems
    assert "a higher value is the one predicted to do better" in problems[0]


@pytest.mark.parametrize("sign", ["1", "+1"])
def test_a_workstreams_entry_with_the_predicted_sign_1_passes(tmp_path, sign):
    entry = f"  - id: WS06-LOW\n    name: low volatility\n    predicted_sign: {sign}\n    status: pre-registered\n    result: not run\n"

    assert registry.check_file(_file(tmp_path, GOOD + entry)) == []


def test_the_leads_files_keep_the_signs_they_registered(tmp_path):
    """WS00's entries were registered before this rule, some with "none (measurement only)"."""
    lead = LEADS + "  - id: P1-DOWN\n    name: a question of the lead's\n    predicted_sign: -1\n    status: pre-registered\n    result: not run\n"

    assert registry.check_file(_file(tmp_path, lead, "phase-1.yaml")) == []


def test_an_entry_with_no_id_is_named_by_its_place(tmp_path):
    problems = registry.check_file(_file(tmp_path, GOOD.replace("  - id: WS06-REV\n", "  - note: no id here\n")))

    assert any("questions, entry 2: no id" in problem for problem in problems), problems


def test_a_file_that_cannot_be_read_is_a_problem_not_an_empty_registry(tmp_path):
    assert registry.check_file(_file(tmp_path, "gates: [unclosed")) != []
    assert registry.check_file(tmp_path / "not_there.yaml") != []
    assert registry.check_file(_file(tmp_path, "- just\n- a list\n")) != []


def test_a_check_added_after_registration_may_say_when_it_was_run(tmp_path):
    text = GOOD.replace("workstream: ws-06", "workstream: phase-1").replace("WS06-", "P1-") + """
checks_added_after_registration:
  - id: P1-C9
    name: a count
    status: run on 7 Dec 2026, 4:31pm NZ
    result: counted
"""
    assert registry.check_file(_file(tmp_path, text, "phase-1.yaml")) == []


def test_the_test_count_adds_up_across_files_and_says_what_it_left_out(tmp_path):
    other = GOOD.replace("ws-06", "ws-07").replace("WS06-", "WS07-").replace("n_variants_tried: 3", "n_variants_tried: 16 runs, each at 2 cost levels")
    no_count = other.replace("ws-07", "ws-08").replace("WS07-", "WS08-").replace("    n_variants_tried: 16 runs, each at 2 cost levels\n", "")
    paths = [_file(tmp_path, GOOD), _file(tmp_path, other, "ws_07.yaml"), _file(tmp_path, no_count, "ws_08.yaml"),
             _file(tmp_path, LEADS, "phase-1.yaml")]

    got = registry.test_count(paths)

    assert got["total"] == 4 and got["by_file"] == {"ws_06.yaml": 3, "ws_07.yaml": 0, "ws_08.yaml": 0, "phase-1.yaml": 1}
    assert ("WS07-MOM", "its count is text, not a number: '16 runs, each at 2 cost levels'") in got["not_counted"]
    assert ("WS08-MOM", "tested, with no count") in got["not_counted"]
    assert ("P1-G1", "a gate or a check of the tool, not a test of a signal") in got["not_counted"]
    assert not any(entry == "WS06-REV" for entry, _ in got["not_counted"])      # pre-registered, 0 tried: counted, as nought


# --- a count given by a later, dated entry (the owner, 7 Dec 2026: "do not edit them. Add one new dated registry
# --- entry that gives each a count with its reason; the registry check reads it") ---------------------------

TEXT_COUNT = GOOD.replace("n_variants_tried: 3", "n_variants_tried: 16 runs, each at 2 cost levels")
LATER = """
counts_added_8_dec_2026:
  WS06-MOM:
    n_variants_tried: 16
    reason: a cost level tests one strategy's sensitivity, not a separate try
"""


def test_a_later_dated_entry_gives_a_count_to_an_entry_whose_own_is_text(tmp_path):
    got = registry.test_count([_file(tmp_path, TEXT_COUNT + LATER)])

    assert got["total"] == 16 and got["by_file"] == {"ws_06.yaml": 16}
    assert got["counted_by_a_later_entry"] == [("WS06-MOM", 16, "counts_added_8_dec_2026")]
    assert not any(entry == "WS06-MOM" for entry, _ in got["not_counted"])
    assert registry.check_file(_file(tmp_path, TEXT_COUNT + LATER)) == []


def test_a_later_count_of_nought_is_a_count_and_the_entry_is_no_longer_left_out(tmp_path):
    no_count = GOOD.replace("    n_variants_tried: 3\n", "")
    later = LATER.replace("n_variants_tried: 16", "n_variants_tried: 0")

    got = registry.test_count([_file(tmp_path, no_count + later)])

    assert got["total"] == 0 and got["counted_by_a_later_entry"] == [("WS06-MOM", 0, "counts_added_8_dec_2026")]
    assert not any(entry == "WS06-MOM" for entry, _ in got["not_counted"])


def test_without_a_later_entry_nothing_is_counted_later(tmp_path):
    assert registry.test_count([_file(tmp_path, GOOD)])["counted_by_a_later_entry"] == []


@pytest.mark.parametrize("text, change, said", [
    (TEXT_COUNT, ("  WS06-MOM:\n    n_variants_tried: 16", "  WS06-XYZ:\n    n_variants_tried: 16"),
     "counts_added_8_dec_2026: WS06-XYZ: no such entry in this file"),
    (TEXT_COUNT, ("n_variants_tried: 16\n", "n_variants_tried: sixteen\n"), "counts_added_8_dec_2026: WS06-MOM: the count is not a whole number"),
    (TEXT_COUNT, ("    reason: a cost level tests one strategy's sensitivity, not a separate try\n", ""),
     "counts_added_8_dec_2026: WS06-MOM: no reason"),
    (GOOD, ("", ""), "counts_added_8_dec_2026: WS06-MOM: the entry has a count of its own (3)"),
], ids=["no such entry", "not a whole number", "no reason", "a count of its own"])
def test_a_bad_later_count_is_named_and_is_not_added(tmp_path, text, change, said):
    old, new = change
    assert old in LATER
    path = _file(tmp_path, text + LATER.replace(old, new, 1))

    problems = registry.check_file(path)

    assert any(said in problem for problem in problems), problems
    assert registry.test_count([path])["total"] == (3 if text is GOOD else 0)


def test_two_later_entries_for_one_entry_are_a_problem(tmp_path):
    twice = TEXT_COUNT + LATER + LATER.replace("counts_added_8_dec_2026", "counts_added_9_dec_2026").replace("16", "32")
    path = _file(tmp_path, twice)

    assert any("WS06-MOM: given a count by more than one later entry" in problem for problem in registry.check_file(path))
    assert registry.test_count([path])["total"] == 0


# --- the owner, 14 Dec 2026, his ruling 4.5 and 6.9 on report 01a ---------------------------------------------------------
# "One report per entry: the harness refuses a second run of an entry that has one; a run again is on the lead's
# recorded word only. A status for a stamped run ("suspect: with the lead"), accepted by the check and refused by the
# harness. The registry check opens the report a tested entry names. Block names left out of the count: in the lead's
# files only." And his answer of that day: the lead's word is "a dated block runs_again_<date> in a lead's registry file
# ... one line per entry and index with my words, the reason and the earlier report's new name, read only from a lead's
# file that git shows committed."

WS_GATE = GOOD + """
gates:
  - id: WS06-G1
    name: a block a workstream named like the lead's gates
    status: pre-registered
    n_variants_tried: 2
    result: not run
"""


def test_a_block_named_like_the_leads_gates_is_counted_in_a_workstreams_file(tmp_path):
    got = registry.test_count([_file(tmp_path, WS_GATE), _file(tmp_path, LEADS, "phase-1.yaml")])

    assert got["by_file"] == {"ws_06.yaml": 5, "phase-1.yaml": 1}                   # WS06-G1's 2 counted; P1-G1's 2 not
    assert not any(entry == "WS06-G1" for entry, _ in got["not_counted"])
    assert ("P1-G1", "a gate or a check of the tool, not a test of a signal") in got["not_counted"]


def test_a_later_count_for_a_gate_is_refused_in_the_leads_file_only(tmp_path):
    lead = LEADS.replace("    n_variants_tried: 2\n", "") + "counts_added_9_dec_2026:\n  P1-G1:\n    n_variants_tried: 4\n    reason: a reason\n"
    workstream = WS_GATE.replace("    n_variants_tried: 2\n", "") + "counts_added_9_dec_2026:\n  WS06-G1:\n    n_variants_tried: 4\n    reason: a reason\n"

    assert any("P1-G1: a gate or a check of the tool is not counted" in problem for problem in registry.check_file(_file(tmp_path, lead, "phase-1.yaml")))
    assert registry.check_file(_file(tmp_path, workstream)) == []
    assert registry.test_count([_file(tmp_path, workstream)])["total"] == 7


def test_a_check_that_says_when_it_was_run_is_the_leads_only(tmp_path):
    text = WS_GATE.replace("    status: pre-registered\n    n_variants_tried: 2", "    status: run on 9 Dec 2026\n    n_variants_tried: 2")

    assert any("WS06-G1: the status 'run on 9 Dec 2026'" in problem for problem in registry.check_file(_file(tmp_path, text)))


SUSPECT = GOOD.replace("status: tested (monthly grid)", "status: 'suspect: with the lead'").replace(
    RESULT, "result: \"mean IC 0.12, stamped; not shown; the S&P 400's clause, on the predicted side: yes\"")


def test_a_stamped_run_has_a_status_of_its_own_that_the_check_accepts(tmp_path):
    path = _file(tmp_path, SUSPECT, stamped=True)

    assert registry.check_file(path) == []
    assert "suspect" in registry.STATUSES


@pytest.mark.parametrize("change, said", [
    (("result: \"mean IC 0.12, stamped", "result: \"not run"), "WS06-MOM: the status says suspect and the result reads 'not run'"),
    ((f"    report_path:\n      - {SP500}\n      - {SP400}\n", ""), "WS06-MOM: suspect, and no report path"),
], ids=["not run", "no report"])
def test_a_suspect_entry_needs_its_result_and_its_report(tmp_path, change, said):
    old, new = change
    assert old in SUSPECT
    path = _file(tmp_path, SUSPECT.replace(old, new, 1), stamped=True)

    assert any(said in problem for problem in registry.check_file(path)), registry.check_file(path)


def test_the_check_opens_the_report_a_tested_entry_of_a_workstreams_file_names(tmp_path):
    path = _file(tmp_path, GOOD)
    report = tmp_path / "research" / "workstreams" / "ws_06" / "results" / "WS06-MOM_sp500.json"

    report.unlink()
    assert any("WS06-MOM: its report research/workstreams/ws_06/results/WS06-MOM_sp500.json is not there" in problem
               for problem in registry.check_file(path))
    report.write_text("not json", encoding="utf-8")
    assert any("WS06-MOM: its report research/workstreams/ws_06/results/WS06-MOM_sp500.json cannot be read" in problem
               for problem in registry.check_file(path))
    _report(tmp_path, "research/workstreams/ws_06/results/WS06-MOM_sp500.json", "WS06-REV")
    assert any("WS06-MOM: its report research/workstreams/ws_06/results/WS06-MOM_sp500.json was made for WS06-REV" in problem
               for problem in registry.check_file(path))


def test_a_stamped_report_cannot_be_recorded_as_tested(tmp_path):
    path = _file(tmp_path, GOOD)
    _report(tmp_path, "research/workstreams/ws_06/results/WS06-MOM_sp500.json", "WS06-MOM", stamped=True)

    assert any("WS06-MOM: its report research/workstreams/ws_06/results/WS06-MOM_sp500.json is stamped" in problem
               and "suspect: with the lead" in problem for problem in registry.check_file(path))


def test_every_report_a_tested_entry_names_in_a_list_is_opened(tmp_path):
    path = _file(tmp_path, GOOD)
    _git(tmp_path, "rm", "-q", SP400)
    _commit(tmp_path, "the S&P 400's report taken out")

    assert any("WS06-MOM_sp400.json is not there" in problem for problem in registry.check_file(path))
    _report(tmp_path, SP400, "WS06-MOM")
    _commit(tmp_path, "the S&P 400's report put back")
    assert registry.check_file(path) == []


def test_the_leads_files_name_their_reports_in_words_and_are_not_opened(tmp_path):
    assert registry.check_file(_file(tmp_path, LEADS, "phase-1.yaml")) == []


def test_a_tested_entry_in_a_file_named_like_a_leads_has_its_reports_opened(tmp_path):
    """T13 of report 01c: a tested entry that reads "clears both bars", its report named in words, in the workstream's own
    phase-9.yaml. The lead's files are a fixed list since 20 Dec 2026 (the owner, his ruling 2g): that name is not on it."""
    named = "\n".join(registry.check_file(_file(tmp_path, LEADS.replace("phase-1", "phase-9").replace("P1-", "P9-").replace(
        "    result: +0.02\n", "    result: clears both bars\n"), "phase-9.yaml")))

    assert "P9-MOM: its report research/workstreams/phase-9/results/mom.json, mom_sp400.json is not there" in named
    assert "P9-MOM: tested, and no report for the sp500" in named


# --- the entry held to its reports (the owner, 20 Dec 2026, his ruling 2b on report 01c) ----------------------------------
# "Rank 4 (1.6, 2.6): the registry's check holds a "tested" entry to its reports: both indexes; tier, sign, seed and
# verdict as the reports have them; each report tracked and unchanged since its commit. Every status after
# "pre-registered" needs its reports." Each probe of report 01c that got through for 1.6 is a test here (T05, T06, T08,
# T10, T11, T12, T14; T07 and T09 are refused by `write`, test_lab_harness_registry.py).

def _named(path) -> str:
    return "\n".join(registry.check_file(path))


def test_the_verdict_words_are_the_harnesss():
    from research.lab import harness

    assert registry.VERDICTS == (harness.CLEARS_BOTH, harness.NOT_SHOWN)


def test_a_file_written_by_hand_that_holds_only_the_entrys_id_is_named(tmp_path):
    """T05: {"registered": {"id": ...}} and nothing else, committed, in place of the S&P 500's report."""
    path = _file(tmp_path, GOOD)
    (tmp_path / SP500).write_text(json.dumps({"registered": {"id": "WS06-MOM"}}), encoding="utf-8")
    _commit(tmp_path, "a report written by hand")

    named = _named(path)
    assert f"WS06-MOM: its report {SP500} ran as tier None, and the entry reads 'A'" in named
    assert "WS06-MOM: tested, and no report for the sp500" in named


def test_a_stamped_report_edited_by_hand_and_not_committed_is_named(tmp_path):
    """T06: the stamp taken out of the JSON by hand, not committed."""
    path = _file(tmp_path, SUSPECT, stamped=True)
    held = json.loads((tmp_path / SP500).read_text(encoding="utf-8"))
    held.update({"stamp": None, "may_be_recorded_as_tested": True})
    (tmp_path / SP500).write_text(json.dumps(held), encoding="utf-8")

    assert f"WS06-MOM: its report {SP500} has a change git has not committed" in _named(path)


def test_a_report_changed_after_the_commit_that_added_it_is_named(tmp_path):
    path = _file(tmp_path, GOOD)
    first = _git(tmp_path, "rev-parse", "--short=7", "HEAD")
    _report(tmp_path, SP500, "WS06-MOM", reads="clears both bars")
    _commit(tmp_path, "the verdict changed")

    assert f"WS06-MOM: its report {SP500} has been changed since the commit that added it ({first})" in _named(path)


def test_an_entry_recorded_on_one_index_alone_is_named(tmp_path):
    """T08: tested on the S&P 500's report alone."""
    path = _file(tmp_path, GOOD.replace(f"      - {SP400}\n", ""))

    assert "WS06-MOM: tested, and no report for the sp400" in _named(path)


@pytest.mark.parametrize("status", ["promoted (18 Dec 2026)", "rejected (18 Dec 2026)", "watchlist", "exploratory"])
def test_every_status_after_pre_registered_needs_its_reports(tmp_path, status):
    """T10: the status, a result and no report at all; then the same with both reports."""
    with_reports = GOOD.replace("status: tested (monthly grid)", f"status: {status}")
    without = with_reports.replace(f"    report_path:\n      - {SP500}\n      - {SP400}\n", "")

    assert f"WS06-MOM: {status.split(' ')[0]}, and no report path" in _named(_file(tmp_path, without))
    assert registry.check_file(_file(tmp_path, with_reports)) == []


def test_a_status_after_pre_registered_with_no_report_is_named_in_a_leads_file_too(tmp_path):
    rejected = LEADS.replace("    status: tested\n    n_variants_tried: 1\n    result: +0.02\n    report_path: research/workstreams/phase-1/results/mom.json, mom_sp400.json\n",
                             "    status: rejected\n    n_variants_tried: 1\n    result: +0.02\n")

    assert "P1-MOM: rejected, and no report path" in _named(_file(tmp_path, rejected, "phase-1.yaml"))


def test_a_report_never_committed_is_named(tmp_path):
    """T11: the report on disk, not added to git; the registry file committed alone."""
    path = _file(tmp_path, GOOD)
    _git(tmp_path, "rm", "-q", "--cached", SP500)
    _git(tmp_path, "commit", "-q", "-m", "the report not added")

    assert f"WS06-MOM: its report {SP500} is not tracked by git" in _named(path)


def test_a_report_outside_the_working_copy_is_named(tmp_path):
    """T12: a path that climbs out of the working copy."""
    root = tmp_path / "copy"
    path = _file(root, GOOD.replace(f"      - {SP500}\n", "      - ../outside/WS06-MOM_sp500.json\n"))
    _report(tmp_path, "outside/WS06-MOM_sp500.json", "WS06-MOM")

    assert "WS06-MOM: its report ../outside/WS06-MOM_sp500.json is not tracked by git" in _named(path)


@pytest.mark.parametrize("field, entry, said", [
    ("tier", "    tier: B\n    predicted_sign: 1\n    noise_seed: 6000001", "ran as tier 'A', and the entry reads 'B'"),
    ("sign", "    tier: A\n    predicted_sign: -1\n    noise_seed: 6000001", "ran as predicted sign 1, and the entry reads -1"),
    ("seed", "    tier: A\n    predicted_sign: 1\n    noise_seed: 6000009", "ran as noise seed 6000001, and the entry reads 6000009"),
])
def test_an_entry_whose_tier_sign_or_seed_differ_from_its_reports_is_named(tmp_path, field, entry, said):
    """T14: the entry's tier, predicted sign or seed changed when the result is recorded."""
    path = _file(tmp_path, GOOD.replace("    tier: A\n    predicted_sign: 1\n    noise_seed: 6000001", entry))

    named = _named(path)
    assert f"WS06-MOM: its report {SP500} {said}" in named and f"WS06-MOM: its report {SP400} {said}" in named


@pytest.mark.parametrize("result, said", [
    ("+0.02, clears both bars (t 2.4)", "reads 'not shown', and the entry's result does not"),
    ("+0.02 (t 1.2)", "reads 'not shown', and the entry's result does not"),
    ("+0.02, not shown; it clears both bars at 63 days", "reads 'not shown', and the entry's result also reads 'clears both bars'"),
], ids=["the other verdict", "no verdict", "both verdicts"])
def test_an_entry_whose_result_is_not_its_sp500_reports_verdict_is_named(tmp_path, result, said):
    path = _file(tmp_path, GOOD.replace(RESULT, f"result: \"{result}\""))

    assert f"WS06-MOM: its report {SP500} {said}" in _named(path)


# --- and to the S&P 400's clause (the owner, 22 Dec 2026) ------------------------------------------------------------------
# "a. The registry's check also holds the entry's result to the S&P 400 report's clause words." The words are PROGRAM.md
# Section 9's and the report's own: "on the predicted side: yes" or "no"; for a Tier B entry also "clears both bars at 5%:
# yes" or "no"; "no figure" where the report has none. Those last words hold the S&P 500's "clears both bars" inside them,
# and are not read as that verdict.

TIER_B = GOOD.replace("    tier: A\n", "    tier: B\n").replace("side: yes\"", "side: yes; clears both bars at 5%: no\"")


def _with_clause(tmp_path: Path, text: str, *, tier: str, side: bool | None, both: bool | None = None) -> str:
    """What the check names for the entry, with both reports run at `tier` and the S&P 400's giving this clause."""
    path = _file(tmp_path / "copy", text)
    for relative in (SP500, SP400):
        _git(tmp_path / "copy", "rm", "-q", relative)
    _git(tmp_path / "copy", "commit", "-q", "-m", "the reports taken out")
    for relative in (SP500, SP400):
        _report(tmp_path / "copy", relative, "WS06-MOM", tier=tier, side=side, both=both)
    _commit(tmp_path / "copy", "the reports as they are here")
    return _named(path)


@pytest.mark.parametrize("text, tier, side, both", [
    (GOOD, "A", True, None),
    (GOOD.replace("predicted side: yes", "predicted side: no"), "A", False, None),
    (GOOD.replace("predicted side: yes", "PREDICTED SIDE: NO FIGURE"), "A", None, None),
    (TIER_B, "B", True, False),
    (TIER_B.replace("at 5%: no", "at 5%: yes"), "B", True, True),
], ids=["yes", "no", "no figure", "tier B, no", "tier B, yes"])
def test_a_result_that_reads_the_sp400s_clause_as_its_report_does_has_no_problem(tmp_path, text, tier, side, both):
    assert _with_clause(tmp_path, text, tier=tier, side=side, both=both) == ""


@pytest.mark.parametrize("text, tier, side, both, said", [
    (GOOD, "A", False, None, "reads 'on the predicted side: no', and the entry's result does not"),
    (GOOD, "A", None, None, "reads 'on the predicted side: no figure', and the entry's result does not"),
    (GOOD.replace("; the S&P 400's clause, on the predicted side: yes", ""), "A", True, None, "reads 'on the predicted side: yes', and the entry's result does not"),
    (GOOD.replace("side: yes", "side: yes (on the predicted side: no at 63 days)"), "A", True, None,
     "reads 'on the predicted side: yes', and the entry's result also reads 'on the predicted side: no'"),
    (GOOD.replace("side: yes", "side: no figure"), "A", False, None, "reads 'on the predicted side: no', and the entry's result does not"),
    (TIER_B, "B", True, True, "reads 'clears both bars at 5%: yes', and the entry's result does not"),
    (TIER_B.replace("; clears both bars at 5%: no", ""), "B", True, False, "reads 'clears both bars at 5%: no', and the entry's result does not"),
], ids=["the other side", "no figure", "no clause", "both sides", "no figure for no", "tier B, the other", "tier B, none"])
def test_a_result_that_does_not_read_the_sp400s_clause_is_named(tmp_path, text, tier, side, both, said):
    assert f"WS06-MOM: its report {SP400} {said}" in _with_clause(tmp_path, text, tier=tier, side=side, both=both)


def test_the_clauses_clears_both_bars_is_not_read_as_the_sp500s_verdict(tmp_path):
    named = _with_clause(tmp_path, TIER_B.replace("not shown (t 1.2)", "t 1.2").replace("at 5%: no", "at 5%: yes"), tier="B", side=True, both=True)

    assert f"WS06-MOM: its report {SP500} reads 'not shown', and the entry's result does not" in named and "also reads" not in named


def test_an_sp400_report_with_no_clause_is_named(tmp_path):
    path = _file(tmp_path, GOOD)
    held = json.loads((tmp_path / SP400).read_text(encoding="utf-8"))
    (tmp_path / SP400).write_text(json.dumps({**held, "the_sp400s_clause": None}), encoding="utf-8")

    assert f"WS06-MOM: its report {SP400} gives no S&P 400's clause" in _named(path)


RUNS_AGAIN = """
runs_again_20_dec_2026:
  WS06-MOM:
    sp500:
      his_words: "Run WS06-MOM again in the S&P 500: the control table was wrong."
      reason: the control table it ran on was found wrong
      earlier_report: research/workstreams/ws_06/results/WS06-MOM_sp500_run1.json
"""


def test_a_run_again_recorded_in_the_leads_file_has_no_problem(tmp_path):
    assert registry.check_file(_file(tmp_path, LEADS + RUNS_AGAIN, "phase-2.yaml")) == []


def test_a_run_again_recorded_in_a_workstreams_file_is_a_problem(tmp_path):
    assert any("runs_again_20_dec_2026: a run again is the lead's word, recorded in the lead's files only" in problem
               for problem in registry.check_file(_file(tmp_path, GOOD + RUNS_AGAIN)))


@pytest.mark.parametrize("change, said", [
    (("    sp500:\n", "    sp600:\n"), "WS06-MOM, sp600: the index is sp500 or sp400"),
    (('      his_words: "Run WS06-MOM again in the S&P 500: the control table was wrong."\n', ""), "WS06-MOM, sp500: no his_words"),
    (("      reason: the control table it ran on was found wrong\n", ""), "WS06-MOM, sp500: no reason"),
    (("      earlier_report: research/workstreams/ws_06/results/WS06-MOM_sp500_run1.json\n", ""), "WS06-MOM, sp500: no earlier_report"),
    (("  WS06-MOM:\n    sp500:\n", "  WS06-MOM: one more run\n  WS06-REV:\n    sp500:\n"), "WS06-MOM: not a mapping of indexes"),
], ids=["index", "his words", "reason", "earlier report", "not a mapping"])
def test_a_bad_run_again_line_is_named(tmp_path, change, said):
    old, new = change
    assert old in RUNS_AGAIN

    problems = registry.check_file(_file(tmp_path, LEADS + RUNS_AGAIN.replace(old, new, 1), "phase-2.yaml"))

    assert any(said in problem for problem in problems), problems


# --- the lead's word that clears a stamped report (the owner, 20 Dec 2026, his ruling 2h on report 01c) ---------------------
# "4.8 and 4.9: a suspect report is cleared by a clears_<date> block in a lead's file, read by the check as runs_again is.
# On a stamp the session stops; the second index is not run until I rule." The second sentence is held by the harness
# (test_lab_harness_registry.py). Here: the check. A line names his words, the reason and the report it clears.

CLEARS = f"""
clears_20_dec_2026:
  WS06-MOM:
    sp500:
      his_words: "WS06-MOM's S&P 500 report is cleared."
      reason: the mean IC was explained
      report: {SP500}
"""
PHASE_2 = "workstream: phase-2\nregistered_on: 2026-12-20\n" + CLEARS


def _with_the_leads(tmp_path: Path, text: str, leads: str | None = PHASE_2, name: str = "phase-2.yaml", *, commit: bool = True) -> Path:
    """The workstream's registry file with its S&P 500 report stamped, and a lead's file beside it."""
    path = _file(tmp_path, text, stamped=True)
    if leads is not None:
        (path.parent / name).write_text(leads, encoding="utf-8")
        if commit:
            _commit(tmp_path, "the lead's word")
    return path


def test_a_stamped_report_the_lead_cleared_may_be_recorded_as_tested(tmp_path):
    path = _with_the_leads(tmp_path, GOOD)

    assert registry.check_file(path) == [] and registry.check_file(path.parent / "phase-2.yaml") == []
    assert registry.clears("WS06-MOM", "sp500", path.parent) == [
        {"file": "phase-2.yaml", "block": "clears_20_dec_2026", "his_words": "WS06-MOM's S&P 500 report is cleared.",
         "reason": "the mean IC was explained", "report": SP500}]
    assert registry.clears("WS06-MOM", "sp400", path.parent) == [] and registry.clears("WS06-REV", "sp500", path.parent) == []


@pytest.mark.parametrize("leads, name", [
    (None, "phase-2.yaml"),
    (PHASE_2.replace("sp500:", "sp400:"), "phase-2.yaml"),
    (PHASE_2.replace("  WS06-MOM:", "  WS06-REV:"), "phase-2.yaml"),
    (PHASE_2.replace("WS06-MOM_sp500.json", "WS06-MOM_sp500_run1.json"), "phase-2.yaml"),
    (PHASE_2.replace("phase-2", "phase-9"), "phase-9.yaml"),
    (PHASE_2.replace("phase-2", "ws-07"), "ws_07.yaml"),
], ids=["no word", "the other index", "another entry", "another report", "a file named like a lead's", "a workstream's file"])
def test_a_stamped_report_the_leads_word_does_not_clear_is_still_named(tmp_path, leads, name):
    path = _with_the_leads(tmp_path, GOOD, leads, name)

    assert f"WS06-MOM: its report {SP500} is stamped" in _named(path)


def test_a_clearance_in_a_file_git_does_not_show_committed_clears_nothing_and_is_named(tmp_path):
    path = _with_the_leads(tmp_path, GOOD, commit=False)

    named = _named(path)
    assert f"WS06-MOM: its report {SP500} is stamped" in named and "phase-2.yaml" in named and "untracked" in named
    _commit(tmp_path, "the lead's word")
    assert registry.check_file(path) == []
    (path.parent / "phase-2.yaml").write_text(PHASE_2.replace("was explained", "was explained, twice"), encoding="utf-8")
    assert "uncommitted" in _named(path)


def test_a_clearance_recorded_outside_the_leads_files_is_a_problem(tmp_path):
    assert any("clears_20_dec_2026: a suspect report is cleared by the lead's word, recorded in the lead's files only" in problem
               for problem in registry.check_file(_file(tmp_path, GOOD + CLEARS)))


@pytest.mark.parametrize("change, said", [
    (("    sp500:\n", "    sp600:\n"), "clears_20_dec_2026: WS06-MOM, sp600: the index is sp500 or sp400"),
    (('      his_words: "WS06-MOM\'s S&P 500 report is cleared."\n', ""), "WS06-MOM, sp500: no his_words"),
    (("      reason: the mean IC was explained\n", ""), "WS06-MOM, sp500: no reason"),
    ((f"      report: {SP500}\n", ""), "WS06-MOM, sp500: no report"),
], ids=["index", "his words", "reason", "report"])
def test_a_bad_clearance_is_named_and_clears_nothing(tmp_path, change, said):
    old, new = change
    assert old in PHASE_2
    path = _with_the_leads(tmp_path, GOOD, PHASE_2.replace(old, new, 1))

    assert any(said in problem for problem in registry.check_file(path.parent / "phase-2.yaml"))
    assert f"WS06-MOM: its report {SP500} is stamped" in _named(path)


# The owner, 22 Dec 2026: "A stamped report nobody has cleared: the check names it under every status but "suspect: with the
# lead"." Until then it was named under "tested" alone.
EVERY_OTHER_STATUS = ["tested (monthly grid)", "exploratory", "promoted", "rejected (22 Dec 2026)", "watchlist", "'suspect: explained by the session'"]
BACK_TO_PRE_REGISTERED = GOOD.replace("status: tested (monthly grid)", "status: pre-registered").replace(
    RESULT, "result: not run in the S&P 400").replace(f"      - {SP400}\n", "")


@pytest.mark.parametrize("status", EVERY_OTHER_STATUS)
def test_a_stamped_report_nobody_cleared_is_named_under_every_status_but_with_the_lead(tmp_path, status):
    text = GOOD.replace("status: tested (monthly grid)", f"status: {status}")

    named = _named(_with_the_leads(tmp_path / "not cleared", text, None))
    assert f"WS06-MOM: its report {SP500} is stamped" in named and "until the lead clears it" in named
    assert registry.check_file(_with_the_leads(tmp_path / "cleared", text)) == []


def test_a_stamped_report_nobody_cleared_is_named_under_pre_registered_too(tmp_path):
    """An entry put back to "pre-registered" for its second index before the lead's word: only a cleared one goes back."""
    named = registry.check_file(_with_the_leads(tmp_path / "not cleared", BACK_TO_PRE_REGISTERED, None))
    assert len(named) == 1 and f"WS06-MOM: its report {SP500} is stamped" in named[0]

    assert registry.check_file(_with_the_leads(tmp_path / "cleared", BACK_TO_PRE_REGISTERED)) == []


def test_a_suspect_entry_stopped_at_its_stamp_needs_no_report_for_the_index_it_did_not_run(tmp_path):
    """The session stops on the stamp and commits its entry, "suspect: with the lead": the S&P 400 has not been run."""
    path = _file(tmp_path, SUSPECT.replace(f"      - {SP400}\n", ""), stamped=True)
    assert registry.check_file(path) == []

    unstamped = tmp_path / "unstamped"
    assert "WS06-MOM: suspect, and no report for the sp400" in _named(_file(unstamped, SUSPECT.replace(f"      - {SP400}\n", "")))


HARNESS_CHECKS_BEFORE_THE_CHECK_OPENED_REPORTS = {"P1-KNOWN-NULL", "P1-KNOWN-NULL-2", "P1-KNOWN-NULL-3", "P1-KNOWN-NULL-4"}


def test_a_new_harness_check_waits_until_the_check_opens_its_reports():
    """FOR THE LEAD, met when the next harness check is registered (the owner, 23 Dec 2026, on place 7 of the eight of 22 Dec: "when
    the next harness check is registered. Write it where the lead will meet it.").

    IF THIS FAILS you have registered a harness check. Before it is run, build this in research.lab.registry.check_file, tests
    first: an entry of a lead's file marked `harness_check: true` has its reports opened and held to it, as a workstream's
    entry has (`_report_problems`), and no other entry of a lead's file. The four named here were registered before it and
    held to their reports by hand. Then this test goes, and the skill's step 1 and RULES.md no longer say that the check
    does not open them."""
    marked = set()
    for path in sorted(registry.FOLDER.glob("*.yaml")):
        data, _ = registry._read(path)
        marked |= {str(entry["id"]) for _, _, entry in registry.entries(data or {}) if isinstance(entry, dict) and entry.get("harness_check") is True}

    assert marked == HARNESS_CHECKS_BEFORE_THE_CHECK_OPENED_REPORTS, "a harness check was registered: read this test's own words"


# --- an unfinished merge (the owner, 25 Dec 2026) ------------------------------------------------------------------------------
# "The registry check must not read an unfinished merge as a finished one." Met on 24 Dec 2026: a merge of `main` stopped at a
# conflict in the log, the hook ran before the merge was a commit, and every report `main` brought read "has a change git has
# not committed", since only HEAD was asked. While a merge is unfinished the commit being merged in is asked too: a report
# staged, and on disk, exactly as that commit has it is committed there. One changed on the way is still refused.

def _unfinished_merge(root: Path, theirs, *, ours=lambda root: None) -> None:
    """`root` with a merge stopped at a conflict in the log, and the log put right: `theirs(root)` is what the other branch
    committed, `ours(root)` what this one did."""
    (root / "research").mkdir(parents=True)
    log = root / "research" / "LOG.md"
    log.write_text("one\n", encoding="utf-8")
    _commit(root, "the start")
    own = _git(root, "symbolic-ref", "--short", "HEAD")
    _git(root, "checkout", "-q", "-b", "other")
    theirs(root)
    log.write_text("one\ntheirs\n", encoding="utf-8")
    _commit(root, "theirs")
    _git(root, "checkout", "-q", own)
    ours(root)
    log.write_text("one\nours\n", encoding="utf-8")
    _commit(root, "ours")
    with pytest.raises(subprocess.CalledProcessError):                                       # git stops at the conflict
        _git(root, "merge", "-q", "--no-edit", "other")
    log.write_text("one\nours\ntheirs\n", encoding="utf-8")
    _git(root, "add", "research/LOG.md")
    assert (root / ".git" / "MERGE_HEAD").is_file()


THE_FILE = Path("research") / "registry" / "ws_06.yaml"
NOT_COMMITTED = f"WS06-MOM: its report {SP500} has a change git has not committed"


def test_the_reports_an_unfinished_merge_brings_are_read_as_the_other_branch_committed_them(tmp_path):
    _unfinished_merge(tmp_path, lambda root: _file(root, GOOD))
    assert registry.check_file(tmp_path / THE_FILE) == []

    _git(tmp_path, "commit", "-q", "-m", "the merge")                                        # and the same once it is a commit
    assert registry.check_file(tmp_path / THE_FILE) == []


def test_the_same_files_staged_with_no_merge_under_way_are_refused(tmp_path):
    """The control: the same index and the same files, and git no longer holds a merge."""
    _unfinished_merge(tmp_path, lambda root: _file(root, GOOD))
    (tmp_path / ".git" / "MERGE_HEAD").unlink()

    assert NOT_COMMITTED in _named(tmp_path / THE_FILE)


@pytest.mark.parametrize("staged", [False, True], ids=["on disk alone", "staged"])
def test_a_report_changed_while_the_merge_is_unfinished_is_refused(tmp_path, staged):
    _unfinished_merge(tmp_path, lambda root: _file(root, GOOD))
    held = json.loads((tmp_path / SP500).read_text(encoding="utf-8"))
    (tmp_path / SP500).write_text(json.dumps({**held, "note": "changed on the way"}), encoding="utf-8")
    if staged:
        _git(tmp_path, "add", SP500)

    assert registry.check_file(tmp_path / THE_FILE) == [f"ws_06.yaml: {NOT_COMMITTED}"]      # that one, and not the other index's


def test_a_change_staged_and_put_back_on_disk_alone_is_refused(tmp_path):
    """What is staged is what the merge will commit, whatever the file on disk says."""
    _unfinished_merge(tmp_path, lambda root: _file(root, GOOD))
    held = (tmp_path / SP500).read_bytes()
    (tmp_path / SP500).write_bytes(held + b" ")
    _git(tmp_path, "add", SP500)
    (tmp_path / SP500).write_bytes(held)

    assert NOT_COMMITTED in _named(tmp_path / THE_FILE)


def test_a_report_of_ones_own_that_the_other_branch_does_not_have_is_refused(tmp_path):
    def without_the_sp500s(root):
        _file(root, GOOD)
        _git(root, "rm", "-q", SP500)

    _unfinished_merge(tmp_path, without_the_sp500s)
    _report(tmp_path, SP500, "WS06-MOM")
    _git(tmp_path, "add", SP500)

    assert registry.check_file(tmp_path / THE_FILE) == [f"ws_06.yaml: {NOT_COMMITTED}"]


def test_a_report_the_other_branch_changed_after_it_was_added_is_still_named(tmp_path):
    def changed_later(root):
        _file(root, GOOD.replace("not shown", "clears both bars"))
        _report(root, SP500, "WS06-MOM", reads="clears both bars")

    _unfinished_merge(tmp_path, changed_later)

    assert f"WS06-MOM: its report {SP500} has been changed since the commit that added it" in _named(tmp_path / THE_FILE)


def test_a_clearance_an_unfinished_merge_brings_is_read_by_the_check_and_by_nothing_else(tmp_path):
    """The lead's word reaches a workstream by a merge of `main` (RULES.md, 22 Dec 2026). The harness's own reading of it is as
    it was: a run is never made in the middle of a merge."""
    def theirs(root):
        _file(root, GOOD, stamped=True)
        (root / "research" / "registry" / "phase-2.yaml").write_text(PHASE_2, encoding="utf-8")

    _unfinished_merge(tmp_path, theirs)
    lead = tmp_path / "research" / "registry" / "phase-2.yaml"

    assert registry.check_file(tmp_path / THE_FILE) == []
    with pytest.raises(registry.NotRegistered, match="phase-2.yaml.*uncommitted changes"):
        registry.is_cleared("WS06-MOM", "sp500", SP500, lead.parent)
    lead.write_text(lead.read_text(encoding="utf-8").replace("WS06-MOM's S&P 500 report is cleared.", "It is cleared."), encoding="utf-8")
    _git(tmp_path, "add", "-A")
    assert "The lead's word cannot be read" in _named(tmp_path / THE_FILE)                   # changed on the way


def test_the_programs_own_registry_has_no_problem_and_its_count_is_known():
    folder = Path(__file__).resolve().parents[2] / "research" / "registry"

    got = registry.check_all(folder)

    assert got["problems"] == []
    assert got["files"] >= 2 and got["entries"] >= 32
    # 21 on 7 Dec 2026, all of them Phase 0's. 39 from 8 Dec 2026, by the owner's three counts (ws-00.yaml,
    # counts_added_8_dec_2026): the bot backtests 18, the membership tolerance 0, the delisting rule 0.
    assert got["test_count"]["total"] >= 39
    later = {entry: count for entry, count, _ in got["test_count"]["counted_by_a_later_entry"]}
    assert later == {"WS00-BT": 18, "WS00-U0": 0, "WS00-U4": 0}
    left = dict(got["test_count"]["not_counted"])
    assert not {"WS00-BT", "WS00-U0", "WS00-U4"} & set(left)
    assert not any("with no count" in why or "is text" in why for why in left.values())      # nothing is left for a person to add up
