"""
What the harness takes from a feature's registry entry (the owner, 12 Dec 2026,
his point 3a: "The harness reads the feature's registry entry by its id. It
refuses an id with no entry, an entry not "pre-registered", or a registry
file with uncommitted changes. It takes the tier, the predicted sign and the
noise seed from the entry"; and in session 2: "3a refuses a noise seed that
any other entry in the working copy's registry files uses"; "A harness check
is marked in a field of its own, in the lead's files only").

Each test makes a small git repository of its own with a made-up registry in
it, so that "uncommitted changes" is asked of real git. Nothing here reads
the program's own repository.
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

import pytest
import yaml

from research.lab import registry
from tests.research.kept import Folder

WS06 = """
workstream: ws-06
registered_on: 2026-12-12
registered_by: a workstream session
questions:
  - id: WS06-MOM
    name: twelve-month momentum
    tier: A
    predicted_sign: 1
    noise_seed: 6000001
    status: pre-registered
    n_variants_tried: 0
    result: not run
  - id: WS06-REV
    name: one-month reversal
    tier: B
    predicted_sign: -1
    noise_seed: 6000002
    status: pre-registered
    n_variants_tried: 0
    result: not run
"""

PHASE = """
workstream: phase-1
registered_on: 2026-12-04
harness_checks:
  - id: P1-NULL
    name: a known-null feature
    harness_check: true
    tier: A
    predicted_sign: 1
    noise_seed: 26000001
    status: pre-registered
    result: not run
"""


def _git(repo: Path, *args: str) -> str:
    """git, asked in `repo`. The two settings of its upkeep stop a second program git starts after a commit to tidy up: it
    changes nothing a test reads (25 Dec 2026)."""
    done = subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@example.test", "-c", "core.autocrlf=false",
                           "-c", "maintenance.auto=false", "-c", "gc.auto=0", *args],
                          cwd=repo, capture_output=True, text=True, check=True, env=registry.git_env())
    return done.stdout.strip()


_KEPT: dict[tuple, Folder] = {}                  # {the files committed: the repository git made of them}, one process (kept.py)


def _init(repo: Path) -> None:
    """What `git init` makes, in a folder that is there: made by git once in a process, without git's sample hooks, and
    written out as new files each time (tests/research/kept.py)."""
    if () not in _KEPT:
        with tempfile.TemporaryDirectory() as made:
            _git(Path(made), "init", "-q", "--template=")
            _KEPT[()] = Folder.read(made)
    _KEPT[()].write(repo)


def _repo(tmp_path: Path, files: dict[str, str]) -> Path:
    """A git repository with the given registry files committed. The answer is its registry folder. The same files are
    committed once in a process, and the repository is written out as new files each time."""
    of = tuple(files.items())
    if of not in _KEPT:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as made:      # git leaves read-only files
            _init(Path(made))
            folder = Path(made) / "research" / "registry"
            folder.mkdir(parents=True)
            for name, text in files.items():
                (folder / name).write_text(text, encoding="utf-8")
            _git(Path(made), "add", "-A")
            _git(Path(made), "commit", "-q", "-m", "the registry")
            _KEPT[of] = Folder.read(made)
    return _KEPT[of].write(tmp_path / "repo") / "research" / "registry"


def _change(folder: Path, name: str, old: str, new: str, *, commit: bool = True) -> None:
    path = folder / name
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8")
    if commit:
        _git(folder, "add", "-A")
        _git(folder, "commit", "-q", "-m", "a change")


# --- what it gives -------------------------------------------------------------------------------------------------

def test_a_committed_pre_registered_entry_gives_its_tier_sign_and_seed(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})

    got = registry.registered("WS06-REV", folder)

    assert (got["id"], got["tier"], got["predicted_sign"], got["noise_seed"]) == ("WS06-REV", "B", -1, 6000002)
    assert got["file"] == "ws_06.yaml" and got["block"] == "questions" and got["harness_check"] is False
    assert got["commit"] == _git(folder, "rev-parse", "HEAD") and len(got["commit"]) == 40


def test_the_programs_own_registry_folder_is_the_one_read_when_none_is_given():
    assert registry.FOLDER == Path(__file__).resolve().parents[2] / "research" / "registry"


# --- what it refuses -----------------------------------------------------------------------------------------------

def test_an_id_with_no_entry_is_refused(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})

    with pytest.raises(registry.NotRegistered, match="WS06-NEW.*no entry"):
        registry.registered("WS06-NEW", folder)


def test_an_id_that_two_files_hold_is_refused(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06, "ws_07.yaml": WS06.replace("workstream: ws-06", "workstream: ws-07")
                              .replace("6000001", "7000001").replace("6000002", "7000002")})

    with pytest.raises(registry.NotRegistered, match="more than one entry"):
        registry.registered("WS06-MOM", folder)


@pytest.mark.parametrize("status", ["tested (monthly grid)", "rejected", "exploratory", "registered", ""])
def test_an_entry_that_is_not_pre_registered_is_refused(tmp_path, status):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})
    _change(folder, "ws_06.yaml", "noise_seed: 6000001\n    status: pre-registered", f"noise_seed: 6000001\n    status: {status}")

    with pytest.raises(registry.NotRegistered, match="pre-registered"):
        registry.registered("WS06-MOM", folder)


def test_a_registry_file_with_an_uncommitted_change_is_refused_until_it_is_committed(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})
    # Until 20 Dec 2026 the change was the entry's predicted sign; since his ruling 2a a changed sign is refused once
    # committed too (test_an_entry_whose_tier_sign_or_seed_differ_from_the_commit_that_first_added_it_is_refused).
    _change(folder, "ws_06.yaml", "name: one-month reversal", "name: one-month reversal, worded again", commit=False)

    with pytest.raises(registry.NotRegistered, match="uncommitted"):
        registry.registered("WS06-REV", folder)

    _git(folder, "add", "-A")
    with pytest.raises(registry.NotRegistered, match="uncommitted"):      # staged is not committed
        registry.registered("WS06-REV", folder)
    _git(folder, "commit", "-q", "-m", "the name")
    assert registry.registered("WS06-REV", folder)["predicted_sign"] == -1


def test_a_registry_file_git_does_not_know_is_refused(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})
    (folder / "ws_07.yaml").write_text(WS06.replace("WS06-", "WS07-").replace("ws-06", "ws-07").replace("600000", "700000"), encoding="utf-8")

    with pytest.raises(registry.NotRegistered, match="uncommitted|does not know"):
        registry.registered("WS07-MOM", folder)


def test_an_ignored_registry_file_is_refused_and_not_read_as_clean(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})
    (folder.parents[1] / ".gitignore").write_text("research/registry/ws_07.yaml\n", encoding="utf-8")
    _git(folder, "add", "-A")
    _git(folder, "commit", "-q", "-m", "ignore it")
    (folder / "ws_07.yaml").write_text(WS06.replace("WS06-", "WS07-").replace("ws-06", "ws-07").replace("600000", "700000"), encoding="utf-8")
    assert _git(folder, "status", "--porcelain") == ""                    # git shows nothing: the file is ignored

    with pytest.raises(registry.NotRegistered, match="does not know"):
        registry.registered("WS07-MOM", folder)


def test_a_folder_git_cannot_be_asked_about_is_refused(tmp_path):
    folder = tmp_path / "registry"
    folder.mkdir()
    (folder / "ws_06.yaml").write_text(WS06, encoding="utf-8")

    with pytest.raises(registry.NotRegistered, match="git"):
        registry.registered("WS06-MOM", folder)


def test_a_change_to_another_registry_file_does_not_refuse_this_entry(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06, "phase-1.yaml": PHASE})
    _change(folder, "phase-1.yaml", "name: a known-null feature", "name: a known-null feature, reworded", commit=False)

    assert registry.registered("WS06-MOM", folder)["noise_seed"] == 6000001


def test_git_is_asked_about_the_folder_whatever_the_callers_environment_says(tmp_path, monkeypatch):
    """Inside a git hook, git's own variables point at the repository the hook runs for."""
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})
    other = tmp_path / "other"
    other.mkdir()
    _git(other, "init", "-q")
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(other))

    assert registry.registered("WS06-MOM", folder)["commit"] == _git(folder, "rev-parse", "HEAD")


@pytest.mark.parametrize("old, new, said", [
    ("    tier: A\n    predicted_sign: 1\n    noise_seed: 6000001", "    predicted_sign: 1\n    noise_seed: 6000001", "tier"),
    ("    tier: A\n    predicted_sign: 1\n    noise_seed: 6000001", "    tier: C\n    predicted_sign: 1\n    noise_seed: 6000001", "tier"),
    ("    predicted_sign: 1\n    noise_seed: 6000001", "    noise_seed: 6000001", "predicted sign"),
    ("    predicted_sign: 1\n    noise_seed: 6000001", "    predicted_sign: 0\n    noise_seed: 6000001", "predicted sign"),
    ("    predicted_sign: 1\n    noise_seed: 6000001", "    predicted_sign: true\n    noise_seed: 6000001", "predicted sign"),
    ("    predicted_sign: 1\n    noise_seed: 6000001", "    predicted_sign: positive\n    noise_seed: 6000001", "predicted sign"),
    ("    noise_seed: 6000001\n", "", "noise seed"),
    ("    noise_seed: 6000001\n", "    noise_seed: six million and one\n", "noise seed"),
    ("    noise_seed: 6000001\n", "    noise_seed: [6000001, 500]\n", "noise seed"),
    ("    noise_seed: 6000001\n", "    noise_seed: true\n", "noise seed"),
    ("    noise_seed: 6000001\n", "    noise_seed: -6000001\n", "noise seed"),
])
def test_an_entry_without_a_tier_a_sign_of_one_or_a_whole_noise_seed_is_refused(tmp_path, old, new, said):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})
    _change(folder, "ws_06.yaml", old, new)

    with pytest.raises(registry.NotRegistered, match=said):
        registry.registered("WS06-MOM", folder)


# --- what it registered first (the owner, 20 Dec 2026, his ruling 2a on report 01c) ------------------------------------------
# "An entry whose tier, sign or seed differ from the commit that first added it is refused." The commit that first added
# it is the first in git's history whose registry files hold an entry with its id. Probe R17 of report 01c: an entry
# run, read, its tier and sign changed and committed, and run again.

_MOM = "    tier: A\n    predicted_sign: 1\n    noise_seed: 6000001"


@pytest.mark.parametrize("new, said", [
    ("    tier: B\n    predicted_sign: 1\n    noise_seed: 6000001", "its tier is 'B'.*first added it.*'A'"),
    ("    tier: A\n    predicted_sign: -1\n    noise_seed: 6000001", "its predicted sign is -1.*first added it.*1"),
    ("    tier: A\n    predicted_sign: 1\n    noise_seed: 6000009", "its noise seed is 6000009.*first added it.*6000001"),
])
def test_an_entry_whose_tier_sign_or_seed_differ_from_the_commit_that_first_added_it_is_refused(tmp_path, new, said):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})
    _change(folder, "ws_06.yaml", _MOM, new)

    with pytest.raises(registry.NotRegistered, match="WS06-MOM: " + said):
        registry.registered("WS06-MOM", folder)


def test_an_entry_added_in_a_later_commit_is_held_to_that_commit(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})
    _change(folder, "ws_06.yaml", "questions:\n", "questions:\n  - id: WS06-NEW\n    name: added later\n    tier: B\n    predicted_sign: -1\n"
                                                  "    noise_seed: 6000003\n    status: pre-registered\n    n_variants_tried: 0\n    result: not run\n")

    got = registry.registered("WS06-NEW", folder)

    assert (got["tier"], got["predicted_sign"], got["noise_seed"]) == ("B", -1, 6000003)


def test_an_entry_changed_and_changed_back_reads_as_first_added(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})
    _change(folder, "ws_06.yaml", _MOM, _MOM.replace("tier: A", "tier: B"))
    _change(folder, "ws_06.yaml", _MOM.replace("tier: A", "tier: B"), _MOM)

    assert registry.registered("WS06-MOM", folder)["tier"] == "A"


def test_an_entry_moved_to_another_file_is_held_to_the_commit_that_first_added_it(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06, "phase-1.yaml": PHASE})
    moved = PHASE.replace("harness_checks:\n", "harness_checks:\n  - id: WS06-MOM\n    name: moved\n    tier: B\n    predicted_sign: 1\n"
                                                "    noise_seed: 26000009\n    status: pre-registered\n    result: not run\n")
    (folder / "phase-1.yaml").write_text(moved, encoding="utf-8")
    _change(folder, "ws_06.yaml", "  - id: WS06-MOM\n    name: twelve-month momentum\n" + _MOM + "\n    status: pre-registered\n"
                                  "    n_variants_tried: 0\n    result: not run\n", "")

    with pytest.raises(registry.NotRegistered, match="WS06-MOM: its tier is 'B'.*first added it.*'A'"):
        registry.registered("WS06-MOM", folder)


# --- a noise seed is used once -------------------------------------------------------------------------------------

def test_a_noise_seed_that_another_entry_of_the_file_has_is_refused(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})
    _change(folder, "ws_06.yaml", "noise_seed: 6000002", "noise_seed: 6000001")

    with pytest.raises(registry.NotRegistered, match="6000001.*ws_06.yaml"):
        registry.registered("WS06-MOM", folder)


def test_a_noise_seed_that_an_entry_of_another_file_has_is_refused(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06, "phase-1.yaml": PHASE.replace("26000001", "6000002")})

    with pytest.raises(registry.NotRegistered, match="6000002.*phase-1.yaml"):
        registry.registered("WS06-REV", folder)


# THE SEED RULE, CHANGED (the owner, 14 Dec 2026): "a noise seed is refused if another entry's seed field, or a gate's
# recorded seed, holds the same number. Numbers in words, comments, hashes and results no longer block a seed." A seed
# field is a field named `seed` or ending in `_seed` (noise_seed, feature_seed), in an entry or in a block of its own,
# as the gates' seeds are recorded. Until that day any number written anywhere in the registry files blocked a seed.

def test_a_gates_recorded_seed_is_refused_commas_or_not(tmp_path):
    """The gates record their seed in a field of its own, in words: "8122026, written here before any number was
    drawn", or 8,122,026."""
    gate = ("gates:\n  - id: WS06-G1\n    name: a gate\n    seed: >\n      {}, written here before any number was drawn.\n"
            "    status: tested\n    result: passed\n    report_path: a.json\n")
    for written in ("6000001", "6,000,001", "[6000001, 3]"):
        folder = _repo(tmp_path / written.replace(",", "c").replace(" ", "").replace("[", "").replace("]", ""),
                       {"ws_06.yaml": WS06 + gate.format(written)})

        with pytest.raises(registry.NotRegistered, match="6000001"):
            registry.registered("WS06-MOM", folder)
        assert registry.registered("WS06-REV", folder)["noise_seed"] == 6000002


def test_a_seed_recorded_in_a_block_of_its_own_is_refused(tmp_path):
    """As P1-G7's runs record theirs: a block that is a mapping, with a seed field."""
    block = "\nsecond_calibration_run:\n  seed: >\n    6000001, written here before any number was drawn. Not 6000002.\n"
    folder = _repo(tmp_path, {"ws_06.yaml": WS06, "phase-1.yaml": PHASE + block})

    for entry_id in ("WS06-MOM", "WS06-REV"):
        with pytest.raises(registry.NotRegistered, match="phase-1.yaml"):
            registry.registered(entry_id, folder)


def test_another_entrys_feature_seed_is_refused(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06, "phase-1.yaml": PHASE.replace("    noise_seed: 26000001\n",
                                                                                 "    noise_seed: 26000001\n    feature_seed: 6000002\n")})

    with pytest.raises(registry.NotRegistered, match="6000002.*phase-1.yaml"):
        registry.registered("WS06-REV", folder)


def test_a_seed_written_in_a_comment_no_longer_blocks(tmp_path):
    comment = "\n# REGISTERED BEFORE any number was drawn from the seed 6000002.\n"
    folder = _repo(tmp_path, {"ws_06.yaml": WS06, "phase-1.yaml": PHASE + comment})

    assert registry.registered("WS06-REV", folder)["noise_seed"] == 6000002


def test_a_number_in_words_a_hash_or_a_result_no_longer_blocks_a_seed(tmp_path):
    other = ("checks:\n  - id: WS06-C1\n    name: the volume 6,000,001 on one day\n    commit: '6000001'\n"
             "    status: tested\n    result: one draw from the seed 6000001 gave 6,000,002 rows\n    report_path: a.json\n"
             "notes:\n  said: the seed 6000002 of another program\n  hashes: [6000001, 6000002]\n")
    folder = _repo(tmp_path, {"ws_06.yaml": WS06 + other})

    assert registry.registered("WS06-MOM", folder)["noise_seed"] == 6000001
    assert registry.registered("WS06-REV", folder)["noise_seed"] == 6000002


def test_a_longer_number_that_holds_the_seeds_digits_is_another_number(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06 + "\nnotes:\n  said: the seeds 16000001 and 60000012 and 6000001.5 are other numbers\n"})

    assert registry.registered("WS06-MOM", folder)["noise_seed"] == 6000001


def test_an_entry_may_write_its_own_seed_in_its_own_words(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})
    _change(folder, "ws_06.yaml", "    name: twelve-month momentum\n",
            "    name: twelve-month momentum\n    check: >\n      The noise bar is drawn from the seed 6,000,001, block c from [6000001, c].\n")

    assert registry.registered("WS06-MOM", folder)["noise_seed"] == 6000001


# --- the seed range (the owner, 14 Dec 2026, his ruling 6.15 on report 01a) ----------------------------------------------
# "The harness refuses a seed outside the workstream's range (the file's name gives it)." Prompt 11.2: WS-XX takes its
# seeds from XX,000,001 to XX,999,999; a workstream's file is research/registry/ws_XX.yaml (PROGRAM.md Section 9). The
# lead's files (phase-N.yaml) and ws-00.yaml keep their seeds as registered.

@pytest.mark.parametrize("seed, inside", [(6000000, False), (6000001, True), (6999999, True), (7000000, False), (26000001, False),
                                          (1, False)])
def test_a_seed_outside_the_workstreams_range_is_refused(tmp_path, seed, inside):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06.replace("noise_seed: 6000001", f"noise_seed: {seed}")})

    if inside:
        assert registry.registered("WS06-MOM", folder)["noise_seed"] == seed
    else:
        with pytest.raises(registry.NotRegistered, match="6,000,001 to 6,999,999"):
            registry.registered("WS06-MOM", folder)


# "a seed with a leading zero refused (1.12)" (the owner, 20 Dec 2026, his ruling 2j on report 01c). YAML reads one as an octal
# number: 0571600000 was accepted as 99,024,896 (probe D10).

@pytest.mark.parametrize("name, prefix, written, read", [
    ("ws_99.yaml", "WS99-", "0571600000", 99024896), ("ws_06.yaml", "WS06-", "026706601", 6000001), ("ws_06.yaml", "WS06-", "+026706601", 6000001),
    ("ws_06.yaml", "WS06-", "0x5B8D81", 6000001)], ids=["D10", "inside the range", "with a plus", "hexadecimal"])
def test_a_seed_with_a_leading_zero_is_refused_and_named_by_the_check(tmp_path, name, prefix, written, read):
    text = WS06.replace("WS06-", prefix).replace("6000002", "99000002" if prefix == "WS99-" else "6000002").replace("6000001", written)
    folder = _repo(tmp_path, {name: text})
    assert f"noise_seed: {written}" in text and yaml.safe_load(text)["questions"][0]["noise_seed"] == read

    with pytest.raises(registry.NotRegistered, match=f"{prefix}MOM: its noise seed is written {re.escape(written)}, with a leading zero.*{read:,}"):
        registry.registered(f"{prefix}MOM", folder)
    assert any(f"{prefix}MOM: the noise seed is written {written}, with a leading zero" in problem for problem in registry.check_file(folder / name))
    assert not any(f"{prefix}REV: the noise seed" in problem for problem in registry.check_file(folder / name))      # the other seed is a plain one


def test_the_range_is_read_from_the_files_name(tmp_path):
    ws12 = WS06.replace("WS06-", "WS12-").replace("ws-06", "ws-12").replace("6000001", "12000001")
    folder = _repo(tmp_path, {"ws_12.yaml": ws12})

    assert registry.registered("WS12-MOM", folder)["noise_seed"] == 12000001
    with pytest.raises(registry.NotRegistered, match="12,000,001 to 12,999,999"):          # 6000002 is WS-06's, not WS-12's
        registry.registered("WS12-REV", folder)


@pytest.mark.parametrize("name", ["ws-06.yaml", "ws06.yaml", "ws_6.yaml", "momentum.yaml", "ws_06_draft.yaml"])
def test_a_file_whose_name_gives_no_range_is_refused(tmp_path, name):
    folder = _repo(tmp_path, {name: WS06})

    with pytest.raises(registry.NotRegistered, match="range"):
        registry.registered("WS06-MOM", folder)


def test_the_leads_files_keep_their_seeds_as_registered(tmp_path):
    ws00 = ("workstream: ws-00\nregistered_on: 2026-12-04\nquestions:\n  - id: WS00-X\n    name: one of the lead's\n    tier: A\n"
            "    predicted_sign: 1\n    noise_seed: 20990001\n    status: pre-registered\n    result: not run\n")
    folder = _repo(tmp_path, {"phase-1.yaml": PHASE, "ws-00.yaml": ws00})

    assert registry.registered("P1-NULL", folder)["noise_seed"] == 26000001
    assert registry.registered("WS00-X", folder)["noise_seed"] == 20990001


# --- the lead's files are a fixed list (the owner, 20 Dec 2026, his ruling 2g on report 01c) ------------------------------
# "I change my word of 14 Dec. The lead's files are a fixed list in the code: phase-1.yaml to phase-4.yaml and ws-00.yaml.
# No other name is read as the lead's." Until then any phase-N.yaml was read as the lead's. The probes that got through
# for finding 1.7: D13 and D12 are here, R13 in test_lab_harness_registry.py, T13 in test_lab_registry.py.

PHASE_9 = PHASE.replace("phase-1", "phase-9").replace("P1-NULL", "P9-MINE").replace("26000001", "5")


def test_the_leads_files_are_a_fixed_list():
    assert registry.LEADS_FILES == ("phase-1.yaml", "phase-2.yaml", "phase-3.yaml", "phase-4.yaml", "ws-00.yaml")
    assert all(registry.is_leads_file(name) for name in registry.LEADS_FILES)
    for name in ("phase-0.yaml", "phase-5.yaml", "phase-9.yaml", "phase-01.yaml", "phase-10.yaml", "Phase-1.yaml", "phase-1.yml", "ws_00.yaml",
                 "ws-00-archive.yaml", "ws_06.yaml"):
        assert not registry.is_leads_file(name), name


def test_an_entry_in_a_file_named_like_a_leads_is_refused(tmp_path):
    """D13: the workstream's own phase-9.yaml, with harness_check: true and a seed of 5, gave a run outside the FDR family."""
    folder = _repo(tmp_path, {"ws_06.yaml": WS06, "phase-9.yaml": PHASE_9})

    with pytest.raises(registry.NotRegistered, match="phase-9.yaml: the file's name gives no seed range"):
        registry.registered("P9-MINE", folder)


def test_a_harness_check_in_a_file_named_like_a_leads_is_named_by_the_check(tmp_path):
    folder = _repo(tmp_path, {"phase-9.yaml": PHASE_9})

    assert any("P9-MINE: a harness check, and only the lead's files" in problem for problem in registry.check_file(folder / "phase-9.yaml"))


def test_a_run_again_in_a_file_named_like_a_leads_is_never_read_and_is_named_by_the_check(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06, "phase-9.yaml": PHASE_2.replace("phase-2", "phase-9")})

    assert registry.runs_again("WS06-MOM", "sp500", folder) == []
    assert any("runs_again_20_dec_2026: a run again is the lead's word" in problem for problem in registry.check_file(folder / "phase-9.yaml"))


def test_an_entry_of_one_workstream_in_another_workstreams_file_is_refused(tmp_path):
    """D12: WS-99's entry with a seed of WS-98's range, its file renamed ws_98.yaml, took that range."""
    ws99 = WS06.replace("WS06-", "WS99-").replace("ws-06", "ws-99").replace("6000001", "98000001").replace("6000002", "99000002")
    folder = _repo(tmp_path, {"ws_99.yaml": ws99})
    _git(folder, "mv", "ws_99.yaml", "ws_98.yaml")
    _git(folder, "commit", "-q", "-m", "renamed")

    with pytest.raises(registry.NotRegistered, match="WS99-MOM: its id does not start with WS98-, and it is in ws_98.yaml"):
        registry.registered("WS99-MOM", folder)


# --- a harness check -----------------------------------------------------------------------------------------------

def test_a_harness_check_in_the_leads_file_is_given_as_one(tmp_path):
    folder = _repo(tmp_path, {"phase-1.yaml": PHASE})

    assert registry.registered("P1-NULL", folder)["harness_check"] is True


def test_a_harness_check_in_a_workstreams_file_is_refused(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})
    _change(folder, "ws_06.yaml", "    name: twelve-month momentum\n", "    name: twelve-month momentum\n    harness_check: true\n")

    with pytest.raises(registry.NotRegistered, match="harness check.*lead"):
        registry.registered("WS06-MOM", folder)


def test_a_harness_check_that_is_not_yes_or_no_is_refused(tmp_path):
    folder = _repo(tmp_path, {"phase-1.yaml": PHASE})
    _change(folder, "phase-1.yaml", "harness_check: true", "harness_check: perhaps")

    with pytest.raises(registry.NotRegistered, match="harness check"):
        registry.registered("P1-NULL", folder)


# --- the registry check knows a harness check ----------------------------------------------------------------------

def test_the_registry_check_names_a_harness_check_outside_the_leads_files(tmp_path):
    path = tmp_path / "ws_06.yaml"
    path.write_text(WS06.replace("    name: twelve-month momentum\n", "    name: twelve-month momentum\n    harness_check: true\n"), encoding="utf-8")

    assert any("WS06-MOM: a harness check" in problem for problem in registry.check_file(path))


def test_the_registry_check_has_no_problem_with_a_harness_check_in_the_leads_file(tmp_path):
    path = tmp_path / "phase-1.yaml"
    path.write_text(PHASE, encoding="utf-8")

    assert registry.check_file(path) == []


def test_a_harness_check_is_left_out_of_the_count_of_tests_with_the_reason(tmp_path):
    path = tmp_path / "phase-1.yaml"
    path.write_text(PHASE.replace("    status: pre-registered\n", "    n_variants_tried: 1\n    status: pre-registered\n"), encoding="utf-8")

    got = registry.test_count([path])

    assert got["total"] == 0
    assert dict(got["not_counted"])["P1-NULL"].startswith("a harness check")


def test_the_registry_check_names_a_noise_seed_two_entries_share(tmp_path):
    (tmp_path / "ws_06.yaml").write_text(WS06.replace("noise_seed: 6000002", "noise_seed: 6000001"), encoding="utf-8")

    got = registry.check_all(tmp_path)

    assert any("6000001" in problem and "WS06-MOM" in problem and "WS06-REV" in problem for problem in got["problems"])


# --- a stamped run, and the lead's word for a run again (the owner, 14 Dec 2026, 4.5 and 6.9 on report 01a) ---------------
# "A status for a stamped run ("suspect: with the lead"), accepted by the check and refused by the harness." "A run
# again is on the lead's recorded word only": "a dated block runs_again_<date> in a lead's registry file ... one line per
# entry and index with my words, the reason and the earlier report's new name, read only from a lead's file that git
# shows committed."

def test_an_entry_whose_run_is_with_the_lead_is_refused_and_says_so(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06.replace("    status: pre-registered\n    n_variants_tried: 0\n    result: not run\n  - id: WS06-REV",
                                                         "    status: 'suspect: with the lead'\n    n_variants_tried: 1\n    result: stamped\n  - id: WS06-REV")})

    with pytest.raises(registry.NotRegistered, match="WS06-MOM.*suspect: with the lead.*the lead clears it"):
        registry.registered("WS06-MOM", folder)


RUNS_AGAIN = """
runs_again_20_dec_2026:
  WS06-MOM:
    sp500:
      his_words: "Run WS06-MOM again in the S&P 500."
      reason: the control table was wrong
      earlier_report: research/workstreams/ws_06/results/WS06-MOM_sp500_run1.json
"""
PHASE_2 = "workstream: phase-2\nregistered_on: 2026-12-20\n" + RUNS_AGAIN


def test_the_leads_word_for_a_run_again_is_read_from_a_committed_leads_file(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06, "phase-2.yaml": PHASE_2})

    got = registry.runs_again("WS06-MOM", "sp500", folder)

    assert got == [{"file": "phase-2.yaml", "block": "runs_again_20_dec_2026", "his_words": "Run WS06-MOM again in the S&P 500.",
                    "reason": "the control table was wrong",
                    "earlier_report": "research/workstreams/ws_06/results/WS06-MOM_sp500_run1.json"}]
    assert registry.runs_again("WS06-MOM", "sp400", folder) == [] and registry.runs_again("WS06-REV", "sp500", folder) == []


def test_two_lines_for_one_entry_and_index_are_two_runs_again(tmp_path):
    later = RUNS_AGAIN.replace("20_dec", "21_dec").replace("_run1", "_run2")
    folder = _repo(tmp_path, {"ws_06.yaml": WS06, "phase-2.yaml": PHASE_2 + later})

    assert [line["block"] for line in registry.runs_again("WS06-MOM", "sp500", folder)] == ["runs_again_20_dec_2026", "runs_again_21_dec_2026"]


def test_a_run_again_in_a_workstreams_file_is_never_read(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06 + RUNS_AGAIN})

    assert registry.runs_again("WS06-MOM", "sp500", folder) == []


def test_the_leads_word_in_a_file_with_an_uncommitted_change_is_refused(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06, "phase-2.yaml": PHASE_2})
    _change(folder, "phase-2.yaml", "the control table was wrong", "the control table was wrong, twice", commit=False)

    with pytest.raises(registry.NotRegistered, match="phase-2.yaml.*uncommitted"):
        registry.runs_again("WS06-MOM", "sp500", folder)


def test_the_leads_word_in_a_file_git_does_not_know_is_refused(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06})
    (folder / "phase-2.yaml").write_text(PHASE_2, encoding="utf-8")

    with pytest.raises(registry.NotRegistered, match="phase-2.yaml.*untracked"):
        registry.runs_again("WS06-MOM", "sp500", folder)


def test_a_bad_line_of_the_leads_word_is_refused_not_read_as_none(tmp_path):
    folder = _repo(tmp_path, {"ws_06.yaml": WS06, "phase-2.yaml": PHASE_2.replace("      reason: the control table was wrong\n", "")})

    with pytest.raises(registry.NotRegistered, match="WS06-MOM, sp500: no reason"):
        registry.runs_again("WS06-MOM", "sp500", folder)
