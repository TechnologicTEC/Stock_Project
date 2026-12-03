"""
Small pure counters for the feature usage audit (plan Step 5, WS00-A1).

Nothing here reads a database, the network or the file system: each function
takes text and returns a count or a set, so the audit script decides what to
feed them and the tests can check them exactly.

What they measure, and what they do not:

- `code_lines` counts lines that are not blank and not a comment on their own.
  Docstrings count as code lines. It is a size, not a quality score.
- `tests_by_file` counts the cases pytest collects (each parametrised case is
  one), from the output of `pytest --collect-only -q`.
- `imports_of` and `third_party` read imports with `ast`, including the ones
  inside functions. They cannot see `importlib.import_module("...")`.
- `is_fix` is a ROUGH proxy for "this commit repaired something": it looks for a
  fix word in the commit subject. A fix described in other words is missed, and
  "Fix a typo in a comment" counts. Report it as a proxy.
"""
from __future__ import annotations

import ast
import re
import sys

# The project's own top-level packages: never third-party.
LOCAL_PACKAGES = frozenset({"engine", "db", "app", "scripts", "research", "tests", "alembic_env"})

_FIX_WORD = re.compile(
    r"\b(fix(es|ed|ing)?|bug(s)?|repair(s|ed|ing)?|wrong|broke(n)?|hotfix|revert(s|ed)?)\b",
    re.IGNORECASE)


def key_family(cache_key: str) -> str:
    """The family of an `api_cache` key: the text before its first colon."""
    return cache_key.split(":", 1)[0]


def code_lines(source: str) -> int:
    """Lines that are not blank and not comment-only."""
    return sum(1 for line in source.splitlines()
               if line.strip() and not line.strip().startswith("#"))


def tests_by_file(collect_output: str) -> dict[str, int]:
    """Cases per test file, from `pytest --collect-only -q` output."""
    counts: dict[str, int] = {}
    for line in collect_output.splitlines():
        if "::" not in line:
            continue
        path = line.split("::", 1)[0].strip().replace("\\", "/")
        counts[path] = counts.get(path, 0) + 1
    return counts


def imports_of(source: str) -> set[str]:
    """Every dotted module name a file imports. `from pkg import name` yields
    both `pkg` and `pkg.name`, because `name` may be a submodule; the caller
    matches against the modules that really exist."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.add(node.module)
            found.update(f"{node.module}.{alias.name}" for alias in node.names)
    return found


def third_party(source: str, local: frozenset[str] = LOCAL_PACKAGES) -> set[str]:
    """Top-level packages a file imports that are neither the standard library
    nor the project's own."""
    tops = {name.split(".", 1)[0] for name in imports_of(source)}
    return {top for top in tops if top not in sys.stdlib_module_names and top not in local}


def is_fix(subject: str) -> bool:
    """True if a commit subject contains a fix word (a rough proxy)."""
    return bool(_FIX_WORD.search(subject))


def commit_summary(subjects: list[str]) -> dict[str, int]:
    """How many commits, and how many of them read as fixes."""
    return {"commits": len(subjects), "fixes": sum(1 for s in subjects if is_fix(s))}
