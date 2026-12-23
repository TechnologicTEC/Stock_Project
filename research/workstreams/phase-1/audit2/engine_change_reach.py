"""Does the lab reach what changed in engine/ between two engine versions? (the owner, 22 Dec 2026, before the pin moves: "every
file under engine/ that differs ..., and for each changed function, a search showing that nothing in research/lab calls
it, directly or through another engine function.")

HOW IT SEARCHES, over-counting on purpose. It reads source with git and ast, and runs none of it.
  changed   every function, class or module-level statement whose code differs (docstrings and comments apart) between the
            two trees, by module and name; an added or a removed one is changed too
  names     every word the lab's code uses as a name, an attribute, an import or a whole string (so getattr by name counts)
  a call    engine code reaches a function wherever it uses that function's bare name, whatever module or object it is on:
            two functions of one name are taken as one. So a call can be named that is not there; one that is there is missed
            only if its name is put together from parts at run time
  followed  from every engine function the lab names, through every engine function those name, to the end. A module's own
            top-level code runs when it is imported, so it is followed for every module the lab or a followed function imports
research/lab is searched, and research/lab0, which the lab imports. For a function the search does reach, the chain is given.

    python research/workstreams/phase-1/audit2/engine_change_reach.py <old engine tree> <new engine tree>
"""
from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import pull, results  # noqa: E402

REPO = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent / "results" / "engine_change_reach.json"
TOP = "(top-level code)"


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, encoding="utf-8", check=True).stdout


def bare(node: ast.AST) -> str:
    """A piece of code as text without its docstrings (comments are not in the tree)."""
    node = ast.parse(ast.unparse(node))
    for inner in ast.walk(node):
        body = getattr(inner, "body", None)
        if isinstance(inner, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and body and isinstance(body[0], ast.Expr) \
                and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
            inner.body = body[1:] or [ast.Pass()]
    return ast.dump(node)


def pieces(source: str) -> dict:
    """{name: node} for each top-level function and class of a module; the rest of it under TOP."""
    tree, found, rest = ast.parse(source), {}, []
    for i, node in enumerate(tree.body):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            found[node.name] = node
        elif not (i == 0 and isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)):
            rest.append(node)
    found[TOP] = ast.Module(body=rest, type_ignores=[])
    return found


def words(node: ast.AST) -> set:
    """Every name, attribute, imported word and whole string a piece of code uses."""
    out = set()
    for inner in ast.walk(node):
        if isinstance(inner, ast.Name):
            out.add(inner.id)
        elif isinstance(inner, ast.Attribute):
            out.add(inner.attr)
        elif isinstance(inner, (ast.Import, ast.ImportFrom)):
            for alias in inner.names:
                out.update(alias.name.split("."))
            out.update((getattr(inner, "module", None) or "").split("."))
        elif isinstance(inner, ast.Constant) and isinstance(inner.value, str) and inner.value.isidentifier():
            out.add(inner.value)
    return out - {""}


def changed(old: dict, new: dict) -> list[dict]:
    found = []
    for path in sorted(set(old) | set(new)):
        before, after = pieces(old.get(path, "")), pieces(new.get(path, ""))
        for name in sorted(set(before) | set(after)):
            a, b = before.get(name), after.get(name)
            if a is None or b is None or bare(a) != bare(b):
                found.append({"file": path, "function": name, "how": "added" if a is None else "removed" if b is None else "changed"})
    return found


def reach(engine: dict, lab_words: dict) -> dict:
    """{(file, name): the chain that reaches it} for all engine code the lab's words lead to."""
    code = {(path, name): words(node) for path, source in engine.items() for name, node in pieces(source).items()}
    by_word: dict[str, list] = {}
    for path, name in code:
        by_word.setdefault(name if name != TOP else Path(path).stem, []).append((path, name))
        if name == TOP and Path(path).name == "__init__.py":
            by_word.setdefault(Path(path).parent.name, []).append((path, name))
    found, left = {}, []
    for where, used in lab_words.items():
        for word in used:
            for hit in by_word.get(word, []):
                if hit not in found:
                    found[hit] = [where, f"{hit[0]}:{hit[1]}"]
                    left.append(hit)
    while left:
        here = left.pop(0)
        for word in code[here]:
            for hit in by_word.get(word, []):
                if hit not in found:
                    found[hit] = [*found[here], f"{hit[0]}:{hit[1]}"]
                    left.append(hit)
    return found


def main(old_tree: str, new_tree: str) -> int:
    def files(tree: str) -> dict:
        return {name: git("show", f"{tree}:{name}") for name in git("ls-tree", "-r", "--name-only", tree).splitlines() if name.endswith(".py")}

    differ = git("diff", "--name-status", old_tree, new_tree).splitlines()
    old, new = files(old_tree), files(new_tree)
    moved = changed(old, new)
    lab = {path.relative_to(REPO).as_posix(): words(ast.parse(path.read_text(encoding="utf-8")))
           for folder in ("lab", "lab0") for path in sorted((REPO / "research" / folder).rglob("*.py"))}
    reached = reach(new, lab)
    for item in moved:
        name = item["function"]
        item["the_lab_names_it"] = [where for where, used in lab.items() if name in used] if name != TOP else []
        item["engine_code_that_names_it"] = sorted(f"{path}:{piece}" for path, source in new.items() for piece, node in pieces(source).items()
                                                   if name != TOP and (path, piece) != (item["file"], name) and name in words(node))
        item["reached_from_the_lab_by"] = reached.get((item["file"], name))
    out = {"rule": "this script's docstring", "old_engine_tree": old_tree, "new_engine_tree": new_tree, "files_that_differ": differ,
           "lab_files_searched": len(lab), "engine_functions_the_search_reaches": len(reached), "changed": moved}
    results.write_new(OUT, out)
    print("files that differ:", *differ, sep="\n   ")
    for item in moved:
        chain = item["reached_from_the_lab_by"]
        print(f"{item['file']}: {item['function']} ({item['how']}) | named by the lab: {item['the_lab_names_it'] or 'no'} | in the engine by: "
              f"{item['engine_code_that_names_it'] or 'nothing'} | reached: {' > '.join(chain) if chain else 'NO'}")
    print(f"{len(lab)} lab files, {len(reached)} pieces of engine code reached | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(main(*sys.argv[1:3]))
