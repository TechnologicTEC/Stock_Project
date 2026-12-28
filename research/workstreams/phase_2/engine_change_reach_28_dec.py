"""What changed in engine/ between the pin (975364f) and main after pull request 15, and whether the lab reaches any of it (the owner, 27 Dec 2026).

THE TWO SEARCHES OF 22 DEC 2026, as they are (phase-1/audit2/engine_change_reach.py and engine_change_reach_links.py), on the two engine trees named below, each
with a new result file. Read their docstrings for how they search and what they cannot see.

A THIRD PART, which those two lack, in a file of its own:
  the lists    engine/data's two files are not code, so the searches do not read them: the names each gained and lost, and which files under research/lab can read
               them (research.lab.rule_scan.reads_the_sites_lists; none should, since the lab has its own copy)
  the scripts  the searches start at research/lab and research/lab0. This one names every module under research/ that imports a changed engine module, however far
               down, with the chain. It follows whole modules, so it over-counts: a module named here need not call what changed

    python research/workstreams/phase_2/engine_change_reach_28_dec.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, ".")
sys.path.insert(0, str(HERE.parent / "phase-1" / "audit2"))

import engine_change_reach as loose  # noqa: E402
import engine_change_reach_links as strict  # noqa: E402

from research.lab import pull, results, rule_scan, script_scan  # noqa: E402

OLD_TREE = "975364f597707249bfc24e90b3e765cb16a8a561"      # the pin, 23 Dec 2026
NEW_TREE = "403f7325f99b6344da2c9d42b1da165e32e178b1"      # `git rev-parse origin/main:engine` at 48050fa
FIRST = HERE / "results" / "engine_change_reach_28_dec.json"
SECOND = HERE / "results" / "engine_change_reach_28_dec_links.json"
THIRD = HERE / "results" / "engine_change_reach_28_dec_lists_and_scripts.json"


def names_moved(old: str, new: str) -> dict:
    """The names a list gained and lost, from its text before and after: the first word of each line that is not a comment."""
    before, after = ({line.split()[0] for line in text.splitlines() if line.strip() and not line.startswith("#")} for text in (old, new))
    return {"names_before": len(before), "names_after": len(after), "gained": sorted(after - before), "lost": sorted(before - after)}


def importers(graph: dict[str, set[str]], changed: set[str], under: str = "research") -> dict[str, list[str]]:
    """{module under `under`: the shortest chain of imports from it to a changed module}."""
    found = {}
    for start in sorted(name for name in graph if name == under or name.startswith(under + ".")):
        chains, left = {start: [start]}, [start]
        while left and start not in found:
            here = left.pop(0)
            for name in sorted(graph.get(here, ())):
                if name in changed:
                    found[start] = [*chains[here], name]
                    break
                if name not in chains:
                    chains[name] = [*chains[here], name]
                    left.append(name)
    return found


def engine_modules(files) -> set[str]:
    """{"bot/executor.py"} -> {"engine.bot.executor"}, for the files that are code."""
    return {".".join(["engine", *Path(name).with_suffix("").parts]) for name in files if name.endswith(".py")}


def main() -> int:
    if loose.git("rev-parse", "HEAD:engine").strip() != NEW_TREE:
        print("engine/ in this working copy is not the new tree. Nothing was searched.")
        return 2
    loose.OUT, strict.FIRST, strict.OUT = FIRST, FIRST, SECOND
    loose.main(OLD_TREE, NEW_TREE)
    strict.main()

    differ = loose.git("diff", "--name-only", OLD_TREE, NEW_TREE).split()
    lists = {name: names_moved(loose.git("show", f"{OLD_TREE}:{name}"), loose.git("show", f"{NEW_TREE}:{name}")) for name in differ if name.endswith(".txt")}
    readers = rule_scan.reads_the_sites_lists(loose.REPO)
    _, graph = script_scan._graph(loose.REPO)
    reach = importers(graph, engine_modules(differ))
    in_the_lab = {name: chain for name, chain in reach.items() if name.startswith("research.lab.")}
    out = {"rule": __doc__, "old_engine_tree": OLD_TREE, "new_engine_tree": NEW_TREE, "files_that_differ": differ,
           "files_that_are_neither_code_nor_a_list": [name for name in differ if not name.endswith((".py", ".txt"))], "lists": lists,
           "files_in_research_lab_that_can_read_the_sites_lists": {name: how for name, how in readers.items() if name.startswith("research/lab/")},
           "modules_in_research_lab_that_import_changed_code": in_the_lab, "modules_under_research_that_import_changed_code": reach}
    results.write_new(THIRD, out)
    for name, moved in lists.items():
        print(f"{name}: {moved['names_before']} names, now {moved['names_after']} | gained {moved['gained']} | lost {moved['lost']}")
    print(f"research/lab files that can read the lists: {out['files_in_research_lab_that_can_read_the_sites_lists'] or 'none'}")
    print(f"research/lab modules that import changed code: {in_the_lab or 'none'}")
    for name, chain in reach.items():
        print(f"   {' > '.join(chain)}")
    print(f"wrote {THIRD.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(main())
