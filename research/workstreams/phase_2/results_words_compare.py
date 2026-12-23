"""The results files, the pull manifests, engine/ and research/lab0 before and after the owner's name was taken out of them, held
to each other. WRITTEN AND COMMITTED BEFORE ANY OF THEM IS CHANGED; the rule is not changed after.

WHY. "A result file is never written over" (research/RULES.md). The owner set that aside once, on 23 Dec 2026, for the name
alone. This shows that nothing but the name moved.

THE RULE. Between the two commits given, for every file changed under a results folder, research/data/raw, engine/ or
research/lab0:
  a .json file      both parsed. The same shape, the same keys in the same order, and every number, true, false and null
                    equal and of the same type. Every text and key equal, or equal once one word of the old reads "the owner"
  a .py file        both parsed. The same code, but for texts, held as above
  any other file    the same lines, held as above
  no file added, gone or renamed
And ACROSS ALL OF THEM that one word is the same word, whatever its case. Anything else, in any file, and the rule does not pass.

    (from the working copy's top) python -m research.workstreams.phase_2.results_words_compare <before> <after>
"""
from __future__ import annotations

import ast
import json
import re
import subprocess
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "results" / "names_23_dec_results_compare.json"
HELD = re.compile(r"(^|.*/)results/.+|research/data/raw/.+|engine/.+|research/lab0/.+")
STANDS_FOR_THE_NAME = re.compile(r"the[ _]owner", re.I)


def words_swapped(old: str, new: str) -> set | None:
    """set() where the two texts are equal; the one word of `old` that reads "the owner" in `new`, in small letters; None
    where they differ in anything else."""
    if old == new:
        return set()
    parts = [re.escape(part) for part in STANDS_FOR_THE_NAME.split(new)]
    held = "([A-Za-z]+|[Tt]he[ _][Oo]wner|THE OWNER)".join(parts)          # a text may have said "the owner" already
    found = re.fullmatch(held, old, re.S) if len(parts) > 1 else None
    if not found:
        return None
    return {word.lower() for word in found.groups() if not STANDS_FOR_THE_NAME.fullmatch(word)}


class Held:
    """What one comparison found: how many values were equal as they stand, how many by the name, and what differs."""

    def __init__(self):
        self.equal, self.by_the_name, self.words, self.differs = 0, 0, set(), []

    def text(self, old: str, new: str, where: str) -> None:
        got = words_swapped(old, new)
        if got is None:
            self.differs.append(where)
        elif got:
            self.by_the_name, self.words = self.by_the_name + 1, self.words | got
        else:
            self.equal += 1

    def value(self, old, new, where: str) -> None:
        if type(old) is not type(new):
            self.differs.append(where)
        elif isinstance(old, dict):
            if len(old) != len(new):
                self.differs.append(where)
                return
            for (old_key, old_value), (new_key, new_value) in zip(old.items(), new.items()):
                self.text(old_key, new_key, f"{where}/{new_key} (the key)")
                self.value(old_value, new_value, f"{where}/{new_key}")
        elif isinstance(old, list):
            if len(old) != len(new):
                self.differs.append(where)
                return
            for place, (one, other) in enumerate(zip(old, new)):
                self.value(one, other, f"{where}/{place}")
        elif isinstance(old, str):
            self.text(old, new, where)
        elif old == new or (old != old and new != new):
            self.equal += 1
        else:
            self.differs.append(where)

    def code(self, old: str, new: str, where: str) -> None:
        nodes = [list(ast.walk(ast.parse(source))) for source in (old, new)]
        if [type(node) for node in nodes[0]] != [type(node) for node in nodes[1]]:
            self.differs.append(where)
            return
        for one, other in zip(*nodes):
            for (field, a), (_, b) in zip(ast.iter_fields(one), ast.iter_fields(other)):
                if not isinstance(a, (ast.AST, list)):
                    self.value(a, b, f"{where}: {type(one).__name__}.{field}, line {getattr(other, 'lineno', '-')}")
                elif isinstance(a, list) and not all(isinstance(item, ast.AST) for item in a):
                    self.value([x for x in a if not isinstance(x, ast.AST)], [x for x in b if not isinstance(x, ast.AST)], f"{where}: {field}")
        self.lines(old, new, where)                                        # the comments, which parsing leaves out

    def lines(self, old: str, new: str, where: str) -> None:
        before, after = old.splitlines(), new.splitlines()
        if len(before) != len(after):
            self.differs.append(f"{where}: {len(before)} lines, {len(after)} after")
            return
        for number, (one, other) in enumerate(zip(before, after), start=1):
            self.text(one, other, f"{where}, line {number}")


def compare(path: str, old: str, new: str) -> Held:
    held = Held()
    if path.endswith(".json"):
        held.value(json.loads(old), json.loads(new), path)
    elif path.endswith(".py"):
        held.code(old, new, path)
    else:
        held.lines(old, new, path)
    return held


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout.decode("utf-8")


def main(before: str, after: str) -> int:
    from research.lab import results

    parts = _git("diff", "--name-status", "--no-renames", "-z", before, after).split("\0")[:-1]
    changes = [(letter, path) for letter, path in zip(parts[::2], parts[1::2]) if HELD.fullmatch(path)]
    not_changed_in_place = [path for letter, path in changes if letter != "M"]
    files, words, differs = {}, set(), list(not_changed_in_place)
    for letter, path in changes:
        if letter == "M":
            held = compare(path, _git("show", f"{before}:{path}"), _git("show", f"{after}:{path}"))
            files[path] = {"equal": held.equal, "by_the_name_alone": held.by_the_name, "differs": held.differs}
            words, differs = words | held.words, differs + held.differs
    passes = not differs and len(words) == 1
    totals = {"files": len(files), "values_and_lines_equal": sum(one["equal"] for one in files.values()),
              "by_the_name_alone": sum(one["by_the_name_alone"] for one in files.values()), "differ": len(differs),
              "different_words_swapped": len(words)}
    results.write_new(OUT, {"rule": __doc__, "before": _git("rev-parse", before).strip(), "after": _git("rev-parse", after).strip(), **totals,
                            "the_rule_passes": passes, "what_differs": differs, "by_file": files})
    print(totals, differs[:5])
    print(f"the rule {'PASSES' if passes else 'DOES NOT PASS'} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        raise SystemExit(main(*sys.argv[1:]))
