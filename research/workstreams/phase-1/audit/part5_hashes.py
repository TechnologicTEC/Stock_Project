"""Does every commit hash that Phase 1's records cite exist? (The audit's part
5, job A, 13 Dec 2026.) Written before it is run. It reads files and asks git
read-only questions. No return, no score, no price. No call.

THE FILES. Counted one by one: research/reports/01-factor-lab.md,
research/registry/phase-1.yaml, ws-00.yaml, ws-00-archive.yaml,
research/HANDOFF.md, research/LOG.md, research/CHANGELOG.md. Counted apart:
research/archive/CHANGELOG-archive.md, LOG-archive.md, HANDOFF-archive.md.

WHAT COUNTS AS A CITED HASH. A word of 7 to 40 hex characters (0-9, a-f) with
at least one letter a-f and at least one digit, with no letter, digit or
underscore right before or right after it. A hash cited as `a3bbc2f^` is found
too, because the caret is not a word character. Words that look like hashes
and are not (part of a file hash, an accession number) are set aside by
reading their line, afterwards by hand: this script lists every line it
cannot tell about.

WHAT IS ASKED OF GIT, FOR EACH DISTINCT WORD, in the working copy:
  git cat-file -t <word>                     is it a commit
  git merge-base --is-ancestor <word> HEAD   is it on the branch
  git tag --contains <word>                  if not on the branch
  git branch -a --contains <word>            if not on the branch
A word git does not know as a commit is "not a commit". A commit on no
branch and no tag is "object store only".

REFERENCES THAT CANNOT BE CHECKED. Lines that point at a commit without
naming it ("the commit that holds this note", "this commit", "the next
commit") are counted by phrase, per file.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit/part5_hashes.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "part5_hashes.json"

COUNTED = ["research/reports/01-factor-lab.md", "research/registry/phase-1.yaml", "research/registry/ws-00.yaml",
           "research/registry/ws-00-archive.yaml", "research/HANDOFF.md", "research/LOG.md", "research/CHANGELOG.md"]
APART = ["research/archive/CHANGELOG-archive.md", "research/archive/LOG-archive.md", "research/archive/HANDOFF-archive.md"]

WORD = re.compile(r"(?<![0-9A-Za-z_])[0-9a-f]{7,40}(?![0-9A-Za-z_])")
UNNAMED = re.compile(r"the commit that holds|that holds this note|this commit|the next commit|the commit after|the commit that follows"
                     r"|this note's commit|the same commit|in the commit that", re.I)


def git(*args: str) -> tuple[int, str]:
    done = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout.strip()


def looks_like_hash(word: str) -> bool:
    return bool(re.search(r"[a-f]", word)) and bool(re.search(r"[0-9]", word))


_cache: dict[str, dict] = {}


def ask(word: str) -> dict:
    if word in _cache:
        return _cache[word]
    code, kind = git("cat-file", "-t", word)
    if code != 0 or kind != "commit":
        answer = {"status": "not a commit", "git_says": kind or "unknown to git"}
    else:
        on_branch = git("merge-base", "--is-ancestor", word, "HEAD")[0] == 0
        if on_branch:
            answer = {"status": "on the branch"}
        else:
            tags = [t for t in git("tag", "--contains", word)[1].splitlines() if t]
            branches = [b.strip() for b in git("branch", "-a", "--contains", word)[1].splitlines() if b.strip()]
            if tags or branches:
                answer = {"status": "elsewhere", "tags": tags, "branches": branches}
            else:
                answer = {"status": "object store only"}
    _cache[word] = answer
    return answer


def scan(name: str) -> dict:
    lines = Path(name).read_text(encoding="utf-8-sig").splitlines()
    cites, unnamed = [], 0
    for number, line in enumerate(lines, 1):
        unnamed += len(UNNAMED.findall(line))
        for match in WORD.finditer(line):
            word = match.group(0)
            if looks_like_hash(word):
                cites.append({"line": number, "word": word, **ask(word), "text": line.strip()[:160]})
    counts: dict[str, int] = {}
    for cite in cites:
        counts[cite["status"]] = counts.get(cite["status"], 0) + 1
    return {"file": name, "lines": len(lines), "cited": len(cites), "distinct": len({c["word"] for c in cites}),
            "by_status": counts, "unnamed_references": unnamed,
            "not_on_the_branch": [c for c in cites if c["status"] != "on the branch"]}


def main() -> int:
    guard.use_scratch(paths.scratch_db())
    counted = [scan(name) for name in COUNTED]
    apart = [scan(name) for name in APART]
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "the audit's check that every cited commit hash exists; it judges nothing else",
           "head": git("rev-parse", "--short", "HEAD")[1], "counted": counted, "counted_apart": apart}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for part in counted + apart:
        print(f"   {part['file']}: {part['cited']} cited, {part['by_status']}, unnamed {part['unnamed_references']}")
    print(f"   wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no outside call
        raise SystemExit(main())
