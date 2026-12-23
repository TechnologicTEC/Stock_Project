"""
The check that runs before every push (the owner, 3 Dec 2026).

The repository is public. Before git sends anything, this looks at every line
the push would add, in every commit it would send, and blocks the push if a
line holds a token, a database address with a password, a personal email, a
user folder path or an account number. It also refuses to push the local
archive.

The made-up secrets below are put together from pieces, so that this file
itself can be pushed.
"""
from __future__ import annotations

import io
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str):
    import importlib.util

    spec = importlib.util.spec_from_file_location(f"{name}_under_test", ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check = _load("pre_push_check")

HF = "hf_" + "A1b2C3d4E5" * 3
ALPACA_KEY = "PK" + "A1B2C3D4E5F6G7H8"
GOOGLE = "AIza" + "Sy" + "A1b2C3d4E5" * 3
PG = "postgresql://" + "postgres.abcd" + ":" + "S3cretPass" + "@" + "aws-0-us-east-1.pooler." + "supabase.com:5432/postgres"
EMAIL = "some.person" + "@" + "gmail.com"
FOLDER = "C:" + chr(92) + "Users" + chr(92) + "realname" + chr(92) + "Documents"
ACCOUNT = "PA" + "3" + "ABCDEFGH12"


def kinds(line: str) -> list[str]:
    return [f.kind for f in check.scan_line(line)]


@pytest.mark.parametrize("line, kind", [
    (f'TOKEN = "{HF}"', "token"),
    (f"key_id: {ALPACA_KEY}", "token"),
    (f"GEMINI={GOOGLE}", "token"),
    ("-----BEGIN " + "RSA PRIVATE KEY-----", "token"),
    ('api_key = "' + "Zx9" * 8 + '"', "token"),
    (f"DATABASE_URL={PG}", "database address"),
    (f"contact: {EMAIL}", "email"),
    (f'path = r"{FOLDER}"', "user folder"),
    ("/c/Users/" + "realname" + "/Documents/x", "user folder"),
    (f"account {ACCOUNT}", "account number"),
])
def test_each_kind_of_thing_is_found(line, kind):
    assert kind in kinds(line)


@pytest.mark.parametrize("line", [
    "@pytest.fixture",
    "    @pytest.mark.parametrize('x', [1])",
    'monkeypatch.setenv("DEV_LOGIN_EMAIL", "stranger@example.com")',
    'auth.resolve_role("random@x.com")',
    'GUEST_EMAIL = "guest@localhost"',
    "HR@2022-07-21.json",
    'url="postgresql://user:pass@127.0.0.1:5432/db"',
    'DATABASE_URL="postgresql://u:p@db.example.test/x"',
    'COPY_TO = "C:/Users/someone/OneDrive/Stock_Project_snapshots"',
    "`C:" + chr(92) + "Users" + chr(92) + "<user>" + chr(92) + "OneDrive`",
    "/home/runner/work/Stock_Project",
    'monkeypatch.setenv("HF_SNAPSHOT_TOKEN", "hf_only_this_dataset")',
    'monkeypatch.setenv("ALPACA_GOLDEN_CROSS_KEY", "PKTESTKEYONE")',
    'password = "not-a-real-password"',
    "HF_SNAPSHOT_TOKEN: ${{ secrets.HF_SNAPSHOT_TOKEN }}",
    "git clone git@github.com:someone/repo.git",
])
def test_ordinary_lines_and_made_up_examples_are_let_through(line):
    assert kinds(line) == []


OPENAI = "sk-" + "A1b2C3d4E5" * 3
OPENAI_PROJECT = "sk-" + "proj-" + "A1b2C3d4E5_" * 3


@pytest.mark.parametrize("key", [OPENAI, OPENAI_PROJECT])
@pytest.mark.parametrize("template", [
    "{key}",                       # at the start of a line
    "key {key}",                   # after a space
    "OPENAI_API_KEY={key}",        # after "="
    'OPENAI_API_KEY="{key}"',      # after a double quote
    "openai_key = '{key}'",        # after a single quote
])
def test_an_sk_key_is_still_blocked_wherever_it_starts(template, key):
    assert "token" in kinds(template.format(key=key))


def test_sk_inside_a_word_is_not_a_key():
    # Found on 4 Dec 2026: "risk-factor..." in a citation URL in
    # research/literature/ws-09-text.md contains "sk-" and was blocked.
    url = ("| Lyle, Riedl & Siano 2023, TAR 98(6): 327–352 | §3 | verified | supported | "
           "[BU](https://www.bu.edu/questrom/blog/lyle-matt-edward-riedl-federico-siano-2023-"
           "changes-in-risk-factor-disclosures-and-the-variance-risk-premium) |")
    assert kinds(url) == []


def test_a_finding_never_repeats_the_secret_itself():
    finding = check.scan_line(f'TOKEN = "{HF}"')[0]
    assert HF not in finding.shown and finding.shown.startswith("hf_A")


# --------------------------------------------------------------------------
# End to end, in a throwaway repository.
# --------------------------------------------------------------------------

def _git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def repo(tmp_path):
    repo = tmp_path / "work"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "config", "user.email", "test@example.com")
    _git(repo, "config", "user.name", "Test")
    (repo / "readme.md").write_text("hello" + chr(10), encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "start")
    return repo


def _commit(repo: Path, name: str, text: str) -> str:
    (repo / name).write_text(text, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", f"change {name}")
    return _git(repo, "rev-parse", "HEAD")


ZERO = "0" * 40


def _push(repo: Path, ref: str, new: str, old: str = ZERO, capsys=None) -> int:
    return check.main(["origin", "url"], io.StringIO(f"{ref} {new} {ref} {old}" + chr(10)), cwd=str(repo))


def test_a_clean_branch_may_be_pushed(repo):
    sha = _commit(repo, "notes.md", "nothing to see" + chr(10))
    assert _push(repo, "refs/heads/main", sha) == 0


def test_a_push_that_adds_a_token_is_blocked_and_says_where(repo, capsys):
    sha = _commit(repo, "config.py", "a = 1" + chr(10) + f'TOKEN = "{HF}"' + chr(10))
    assert _push(repo, "refs/heads/main", sha) == 1
    out = capsys.readouterr().err
    assert "PUSH BLOCKED" in out and "config.py:2" in out and "token" in out
    assert HF not in out


def test_a_secret_added_and_then_deleted_is_still_blocked_because_history_is_pushed_too(repo, capsys):
    start = _git(repo, "rev-parse", "HEAD")
    _commit(repo, "config.py", f"DATABASE_URL={PG}" + chr(10))
    sha = _commit(repo, "config.py", "DATABASE_URL=" + chr(10))
    assert _push(repo, "refs/heads/main", sha, old=start) == 1
    assert "database address" in capsys.readouterr().err


def test_only_the_commits_being_sent_are_looked_at(repo):
    old = _commit(repo, "config.py", f"contact: {EMAIL}" + chr(10))      # already on the remote, say
    new = _commit(repo, "notes.md", "fine" + chr(10))
    assert _push(repo, "refs/heads/main", new, old=old) == 0


# --------------------------------------------------------------------------
# Every part of every commit (the owner, 22 Dec 2026). Since that day a branch is
# merged with a merge commit and never squashed, so all of its history becomes
# public: the messages, who made each commit, and what a merge itself changed.
# --------------------------------------------------------------------------

def _merge_with_a_hand_made_change(repo: Path, text: str) -> tuple[str, str]:
    """(the published start, a merge commit) where the merge writes a line that neither side has."""
    start = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-q", "-b", "side")
    _commit(repo, "side.md", "side" + chr(10))
    _git(repo, "checkout", "-q", "main")
    _commit(repo, "other.md", "other" + chr(10))
    _git(repo, "merge", "-q", "--no-ff", "--no-commit", "side")
    (repo / "readme.md").write_text("hello" + chr(10) + text + chr(10), encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "merge side")
    return start, _git(repo, "rev-parse", "HEAD")


def test_a_line_that_only_a_merge_commit_adds_is_read_too(repo, capsys):
    start, sha = _merge_with_a_hand_made_change(repo, f"contact: {EMAIL}")
    assert _push(repo, "refs/heads/main", sha, old=start) == 1
    out = capsys.readouterr().err
    assert "readme.md:2" in out and "email" in out and "1 thing(s)" in out


def test_a_clean_merge_commit_may_be_pushed(repo):
    start, sha = _merge_with_a_hand_made_change(repo, "nothing to see")
    assert _push(repo, "refs/heads/main", sha, old=start) == 0


@pytest.mark.parametrize("held, kind", [(EMAIL, "email"), (FOLDER, "user folder"), (HF, "token"), (ACCOUNT, "account number")])
def test_a_commit_message_is_read_too(repo, capsys, held, kind):
    start = _git(repo, "rev-parse", "HEAD")
    (repo / "notes.md").write_text("fine" + chr(10), encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "a fine first line", "-m", f"see {held}")
    _commit(repo, "more.md", "a later, clean commit does not help" + chr(10))
    assert _push(repo, "refs/heads/main", _git(repo, "rev-parse", "HEAD"), old=start) == 1
    out = capsys.readouterr().err
    assert "commit message:3" in out and kind in out and held not in out


@pytest.mark.parametrize("who", ["author", "committer"])
def test_the_email_a_commit_was_made_with_is_read_too(repo, capsys, who, monkeypatch):
    start = _git(repo, "rev-parse", "HEAD")
    monkeypatch.setenv(f"GIT_{who.upper()}_EMAIL", EMAIL)
    sha = _commit(repo, "notes.md", "fine" + chr(10))
    assert _push(repo, "refs/heads/main", sha, old=start) == 1
    out = capsys.readouterr().err
    assert f"{who}  email" in out and EMAIL not in out and "1 thing(s)" in out


def test_githubs_own_noreply_address_is_let_through(repo, monkeypatch):
    start = _git(repo, "rev-parse", "HEAD")
    monkeypatch.setenv("GIT_AUTHOR_EMAIL", "123+someone@users.noreply.github.com")
    monkeypatch.setenv("GIT_COMMITTER_EMAIL", "noreply@github.com")
    assert _push(repo, "refs/heads/main", _commit(repo, "notes.md", "fine" + chr(10)), old=start) == 0


def test_a_branch_that_merges_main_in_is_not_blocked_for_what_main_already_published(repo):
    """A workstream merges `main` into its branch and pushes again. What the remote holds is public already."""
    branch_before = _git(repo, "rev-parse", "HEAD")
    published = _commit(repo, "old.md", f"contact: {EMAIL}" + chr(10))
    _git(repo, "update-ref", "refs/remotes/origin/main", published)
    _git(repo, "checkout", "-q", "-b", "ws", branch_before)
    _commit(repo, "ws.md", "fine" + chr(10))
    _git(repo, "merge", "-q", "--no-edit", "main")
    assert _push(repo, "refs/heads/ws", _git(repo, "rev-parse", "HEAD"), old=branch_before) == 0


def test_a_line_that_looks_like_a_diffs_own_header_does_not_hide_what_follows(repo, capsys):
    sha = _commit(repo, "notes.md", "++ a list item" + chr(10) + f"contact: {EMAIL}" + chr(10))
    assert _push(repo, "refs/heads/main", sha) == 1
    assert "notes.md:2" in capsys.readouterr().err


def test_a_lone_carriage_return_does_not_hide_what_follows(repo, capsys):
    sha = _commit(repo, "notes.md", "progress" + chr(13) + f"contact: {EMAIL}" + chr(10))
    assert _push(repo, "refs/heads/main", sha) == 1
    assert "email" in capsys.readouterr().err


@pytest.mark.parametrize("setting", ["diff.noprefix", "diff.mnemonicPrefix"])
def test_a_persons_own_git_settings_do_not_blind_the_check(repo, setting):
    _git(repo, "config", setting, "true")
    assert _push(repo, "refs/heads/main", _commit(repo, "notes.md", f"contact: {EMAIL}" + chr(10))) == 1


def test_a_file_name_that_git_puts_in_quotes_does_not_hide_the_file(repo):
    name = "caf" + chr(233) + ".md"
    assert _push(repo, "refs/heads/main", _commit(repo, name, f"contact: {EMAIL}" + chr(10))) == 1


def test_the_local_archive_is_never_pushed(repo, capsys):
    sha = _git(repo, "rev-parse", "HEAD")
    assert _push(repo, "refs/tags/research/phase-0-archive", sha) == 1
    assert "archive" in capsys.readouterr().err


def test_deleting_a_branch_on_the_remote_is_not_a_push_of_anything(repo):
    assert check.main(["origin", "url"], io.StringIO(f"(delete) {ZERO} refs/heads/old {'a' * 40}" + chr(10)),
                      cwd=str(repo)) == 0


def test_the_check_and_its_tests_pass_the_check_themselves():
    # Found on the first real run: one of the patterns looked like a user folder.
    here = Path(check.__file__).resolve()
    for source in (here, here.parent / "install_pre_push_hook.py", Path(__file__).resolve()):
        for number, line in enumerate(source.read_text(encoding="utf-8").split(chr(10)), start=1):
            assert check.scan_line(line) == [], f"{source.name}:{number}"


def test_the_archives_history_cannot_be_pushed_under_another_name(repo, capsys):
    # Found on the first real run. The archive holds figures that do not look
    # like secrets, so its commits are refused whatever the branch is called.
    sha = _commit(repo, "notes.md", "figures that are kept local" + chr(10))
    _git(repo, "tag", "research/phase-0-archive", sha)
    _git(repo, "branch", "innocent-name", sha)
    assert _push(repo, "refs/heads/innocent-name", sha) == 1
    assert "belong to the local archive" in capsys.readouterr().err


def test_a_branch_that_shares_only_the_published_base_with_the_archive_may_be_pushed(repo):
    base = _git(repo, "rev-parse", "HEAD")
    archived = _commit(repo, "notes.md", "kept local" + chr(10))
    _git(repo, "tag", "research/phase-0-archive", archived)
    _git(repo, "checkout", "-q", "-b", "clean", base)
    clean = _commit(repo, "other.md", "fine to publish" + chr(10))
    assert _push(repo, "refs/heads/clean", clean, old=base) == 0


# --------------------------------------------------------------------------
# The installer. Found on main, 3 Dec 2026: git checks files out with Windows
# line endings there, so the installed copy and the repo's copy differed byte
# for byte and --status said the hook was out of date when it was not.
# --------------------------------------------------------------------------

def test_the_installer_treats_a_copy_that_differs_only_in_line_endings_as_the_same_version():
    installer = _load("install_pre_push_hook")
    unix = b"line one" + bytes([10]) + b"line two" + bytes([10])
    windows = b"line one" + bytes([13, 10]) + b"line two" + bytes([13, 10])
    assert installer.same_text(unix, windows) is True
    assert installer.same_text(unix, unix + b"changed") is False


def test_the_installed_copy_always_has_unix_line_endings_so_sh_can_run_it():
    installer = _load("install_pre_push_hook")
    assert bytes([13]) not in installer.unix_text(b"a" + bytes([13, 10]) + b"b" + bytes([13, 10]))
    assert bytes([13]) not in installer.WRAPPER.encode("utf-8")
