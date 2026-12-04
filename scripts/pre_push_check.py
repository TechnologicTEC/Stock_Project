"""The check git runs before every push (Tane, 3 Dec 2026).

The repository is public. Before anything is sent, this reads every line the
push would add, in every commit it would send, and blocks the push when a line
holds:

    a token or key          (Hugging Face, Alpaca, Google, GitHub, AWS, a private key ...)
    a database address      with a password in it
    an email address        that is not a made-up example
    a user folder path      such as C:/Users/<a real name>/...
    an account number       (Alpaca paper accounts)

It also refuses to push anything named "archive": the full research branch is
kept as a local tag that must never leave this PC.

It looks at history, not only at the latest files: a secret that was added in
one commit and deleted in the next is still sent, so it is still blocked.

Git calls it as the pre-push hook (see install_pre_push_hook.py). It can also
be run by hand, for example to check a branch before its first push:

    echo "refs/heads/<branch> $(git rev-parse <branch>) refs/heads/<branch> 0000000000000000000000000000000000000000" | python scripts/pre_push_check.py origin url

Exit code 0 lets the push through. Exit code 1 blocks it. A secret is never
printed: a finding shows its first four characters and its length.

If a finding is a false alarm, change the lists below, with a test, rather
than skipping the check.
"""
from __future__ import annotations

import re
import subprocess
import sys
from typing import NamedTuple

ZERO = "0" * 40
BS = chr(92)                       # a backslash, spelled out so no editor can mangle it

# Hosts and names that only ever appear in made-up examples.
EXAMPLE_HOSTS = ("localhost", "127.0.0.1", "example.com", "example.org", "example.net", "example.test",
                 "db.example.test", "host", "db")
EXAMPLE_EMAIL_DOMAINS = ("example.com", "example.org", "example.net", "example.test", "x.com", "localhost",
                         "users.noreply.github.com", "github.com", "email.com")
NOT_A_DOMAIN_ENDING = ("json", "jsonl", "py", "md", "csv", "txt", "yml", "yaml", "parquet", "db", "html", "png",
                       "jpg", "toml", "lock", "sh", "ps1", "xml", "log", "fixture", "mark")
EXAMPLE_USERS = ("someone", "user", "username", "you", "yourname", "name", "me", "public", "runner",
                 "runneradmin", "x", "default")

TOKENS = [
    r"hf_[A-Za-z0-9]{20,}",
    r"(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{20,}",   # not inside a word: "risk-factor" is not a key
    r"gh[pousr]_[A-Za-z0-9]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}",
    r"AKIA[A-Z0-9]{16}",
    r"\bPK[A-Z0-9]{16,}\b",
    r"AIza[0-9A-Za-z_-]{30,}",
    r"xox[baprs]-[A-Za-z0-9-]{10,}",
    r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
]
TOKEN_RE = re.compile("|".join(f"(?:{t})" for t in TOKENS))
# name = "value", where the name says it is a secret and the value looks like one
# (16 or more characters, with both a letter and a digit).
ASSIGNED_RE = re.compile(r"(?i)(?:api[_-]?key|secret|token|password|passwd)[\"']?\s*[:=]\s*[\"']([A-Za-z0-9+/_\-]{16,})[\"']")
DATABASE_RE = re.compile(r"postgres(?:ql)?(?:\+\w+)?://[^:/\s\"']+:[^@\s\"']+@([^/:\s\"']+)")
EMAIL_RE = re.compile(r"(?<![A-Za-z0-9._%+-])([A-Za-z0-9._%+-]+)@((?:[A-Za-z0-9-]+\.)+([A-Za-z]{2,}))(?![A-Za-z0-9-])")
# Spelled in pieces so that this file passes its own check.
_USERS = "Us" + "ers"
FOLDER_RES = [
    re.compile(r"[A-Za-z]:[\\/]{1,2}" + _USERS + r"[\\/]{1,2}([^\\/\s\"'<>|`]+)"),
    re.compile("/c/" + _USERS + r"/([^/\s\"'<>`]+)"),
    re.compile(r"(?<![A-Za-z0-9])/(?:home|" + _USERS + r")/([^/\s\"'<>`]+)"),
]
ACCOUNT_RE = re.compile(r"\bPA[0-9][0-9A-Z]{8,}\b")


class Finding(NamedTuple):
    kind: str
    shown: str                     # never the whole thing


def _shown(text: str) -> str:
    return f"{text[:4]}... ({len(text)} characters)"


def scan_line(line: str) -> list[Finding]:
    """Everything in one line that must not be pushed."""
    found: list[Finding] = []
    for match in TOKEN_RE.finditer(line):
        found.append(Finding("token", _shown(match.group(0))))
    for match in ASSIGNED_RE.finditer(line):
        value = match.group(1)
        if re.search(r"[A-Za-z]", value) and re.search(r"[0-9]", value) and not TOKEN_RE.search(value):
            found.append(Finding("token", _shown(value)))
    for match in DATABASE_RE.finditer(line):
        host = match.group(1).lower()
        if not any(host == h or host.endswith("." + h) for h in EXAMPLE_HOSTS):
            found.append(Finding("database address", f"password for {host[:4]}... ({len(host)} characters)"))
    for match in EMAIL_RE.finditer(line):
        domain, ending = match.group(2).lower(), match.group(3).lower()
        if ending in NOT_A_DOMAIN_ENDING or domain[0].isdigit():
            continue
        if any(domain == d or domain.endswith("." + d) for d in EXAMPLE_EMAIL_DOMAINS):
            continue
        found.append(Finding("email", _shown(match.group(0))))
    for pattern in FOLDER_RES:
        for match in pattern.finditer(line):
            name = match.group(1).lower()
            if name not in EXAMPLE_USERS and not name.startswith(("$", "%", "{")):
                found.append(Finding("user folder", _shown(match.group(1))))
    for match in ACCOUNT_RE.finditer(line):
        found.append(Finding("account number", _shown(match.group(0))))
    return found


def _git(cwd: str | None, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")
    if done.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:2])} failed: {done.stderr.strip()[:200]}")
    return done.stdout


def _added_lines(cwd: str | None, revisions: list[str]):
    """(commit, file, line number, text) for every line the given commits add."""
    log = _git(cwd, "log", "-p", "--unified=0", "--no-color", "--no-ext-diff", "--format=commit %H", *revisions)
    commit = path = None
    number = 0
    for line in log.split(chr(10)):
        if line.startswith("commit ") and len(line) == 47:
            commit, path = line[7:], None
        elif line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            added = re.search(r"\+(\d+)", line)
            number = int(added.group(1)) if added else 0
        elif line.startswith("+") and path is not None:
            yield commit, path, number, line[1:]
            number += 1


def _archive_commits(cwd: str | None, remote: str) -> set[str]:
    """Commits that exist only under a local ref named "archive"."""
    refs = [r for r in _git(cwd, "for-each-ref", "--format=%(refname)").split() if "archive" in r.lower()]
    if not refs:
        return set()
    return set(_git(cwd, "rev-list", *refs, "--not", f"--remotes={remote}").split())


def main(argv: list[str], stdin, cwd: str | None = None) -> int:
    remote = argv[0] if argv else "origin"
    problems: list[str] = []
    for raw in stdin.read().split(chr(10)):
        parts = raw.split()
        if len(parts) != 4:
            continue
        local_ref, local_sha, remote_ref, remote_sha = parts
        if "archive" in local_ref.lower() or "archive" in remote_ref.lower():
            problems.append(f"{local_ref}: the local archive is never pushed")
            continue
        if local_sha == ZERO:
            continue                                   # deleting a branch on the remote sends nothing
        if remote_sha == ZERO:
            revisions = [local_sha, "--not", f"--remotes={remote}"]
        else:
            revisions = [f"{remote_sha}..{local_sha}"]
        # The archive holds figures that do not look like secrets (per-account
        # usage counts), so its commits are refused whatever the ref is called.
        sending = set(_git(cwd, "rev-list", *revisions).split())
        kept_local = sending & _archive_commits(cwd, remote)
        if kept_local:
            problems.append(f"{local_ref}: {len(kept_local)} of these commits belong to the local archive, "
                            "which is never pushed")
            continue
        for commit, path, number, text in _added_lines(cwd, revisions):
            for finding in scan_line(text):
                problems.append(f"{local_ref.removeprefix('refs/heads/')}  {commit[:8]}  {path}:{number}  "
                                f"{finding.kind}: {finding.shown}")
    if not problems:
        return 0
    print(f"PUSH BLOCKED: {len(problems)} thing(s) found that must not go to a public repository.", file=sys.stderr)
    for line in problems[:60]:
        print("  " + line, file=sys.stderr)
    if len(problems) > 60:
        print(f"  ... and {len(problems) - 60} more", file=sys.stderr)
    print("Nothing was sent. Take them out of the commits (history is pushed too), or, for a false alarm, "
          "change the lists in scripts/pre_push_check.py with a test.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:], sys.stdin))
