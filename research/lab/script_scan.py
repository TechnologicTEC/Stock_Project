"""
Which research scripts can reach the engine's price code without the lab's
price-source guard? (the owner, 8 Dec 2026: "A test that scans the research
scripts and fails if one imports the engine's price code (anything that can
fetch) without the lab's price-source guard.")

WHY. The guard (research.lab.price_source) is put in place by importing
research.lab. A script that imports only research.lab0, as a script run from
the main folder does, never puts it in place: nothing then stops the engine
choosing Yahoo Finance when the script has named no source.

HOW. The SOURCE of the files is read; nothing of the project is imported or
run. For every script (a file under research/ with an
`if __name__ == "__main__"` line) the scan follows its imports, wherever in
the file they are written (an import inside a function counts): into the
engine, the database package, research.lab0, the lab, and other scripts
imported by their bare name (a script puts its own folder on the path).

  THE PRICE CODE   the two engine modules the guard guards (PRICE_CODE). An
                   engine module that imports one of them, however far down,
                   can fetch too, so reaching it is reaching the price code.
  GUARDED          the script reaches research.lab or any module in it:
                   importing any of them runs research/lab/__init__.py, which
                   installs the guard, whatever the order of the imports. A
                   script inside research/lab/ is in the package already.
                   Loading a lab module by its FILE is not importing the lab
                   and does not count.

A script that reaches the price code and is not guarded is named, with the
price code it reaches. This over-counts on purpose: an import that a run
would never reach still counts.
"""
from __future__ import annotations

import ast
from pathlib import Path

from research.lab import price_source

PRICE_CODE = tuple(price_source.GUARDED)
FOLLOWED = ("engine", "db", "research")          # the project's own packages whose imports are followed
LAB = "research.lab"
SCRIPTS_UNDER = "research"
RUN_LINE = "__main__"


def _module(path: Path, root: Path) -> str:
    parts = list(path.relative_to(root).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _files(root: Path) -> dict[str, Path]:
    return {_module(path, root): path for package in FOLLOWED if (root / package).is_dir()
            for path in sorted((root / package).rglob("*.py"))}


def _imported(path: Path, name: str, files: dict[str, Path], by_stem: dict[str, list[str]]) -> set[str]:
    """The project's own modules a file imports, anywhere in it: each module named, and every package
    above it (importing a module runs its packages' __init__ first)."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    package = name if path.name == "__init__.py" else name.rpartition(".")[0]
    asked: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            asked.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                above = package.split(".") if package else []
                above = above[:len(above) - (node.level - 1)] if node.level > 1 else above
                base = ".".join(above + ([base] if base else []))
            asked.add(base)
            asked.update(f"{base}.{alias.name}" for alias in node.names)
    found: set[str] = set()
    for one in asked:
        parts = one.split(".")
        for n in range(len(parts), 0, -1):
            if ".".join(parts[:n]) in files:
                found.add(".".join(parts[:n]))
        if "." not in one:                       # a bare name: another script, found on the path a script adds
            found.update(by_stem.get(one, []))
    found.discard(name)
    return found


def _graph(root: Path) -> tuple[dict[str, Path], dict[str, set[str]]]:
    files = _files(root)
    by_stem: dict[str, list[str]] = {}
    for name, path in files.items():
        if name.startswith(SCRIPTS_UNDER + ".") and path.name != "__init__.py":
            by_stem.setdefault(path.stem, []).append(name)
    return files, {name: _imported(path, name, files, by_stem) for name, path in files.items()}


def _reached(name: str, graph: dict[str, set[str]]) -> set[str]:
    seen, todo = set(), [name]
    while todo:
        for found in graph.get(todo.pop(), ()):
            if found not in seen:
                seen.add(found)
                todo.append(found)
    return seen


def _in_the_lab(name: str) -> bool:
    return name == LAB or name.startswith(LAB + ".")


def scripts(root) -> list[str]:
    """Every research script, as a path from the repo's root with forward slashes."""
    root = Path(root).resolve()
    return sorted(path.relative_to(root).as_posix() for name, path in _files(root).items()
                  if name.startswith(SCRIPTS_UNDER + ".") and RUN_LINE in path.read_text(encoding="utf-8"))


def unguarded(root) -> dict[str, list[str]]:
    """{script: the price code it can reach} for every research script that can reach the engine's price
    code and never imports the lab. {} where there is none."""
    root = Path(root).resolve()
    files, graph = _graph(root)
    out = {}
    for name, path in files.items():
        if not name.startswith(SCRIPTS_UNDER + ".") or RUN_LINE not in path.read_text(encoding="utf-8"):
            continue
        reached = _reached(name, graph)
        price_code = sorted(set(PRICE_CODE) & reached)
        if price_code and not _in_the_lab(name) and not any(_in_the_lab(found) for found in reached):
            out[path.relative_to(root).as_posix()] = price_code
    return dict(sorted(out.items()))
