"""The second search of engine_change_reach.py: the same question, with each name read as what its file binds it to.

WHY A SECOND ONE. The first takes two things of one name as one, so it names chains that are only a word in common. This
one follows a link only where the code makes it:
  - a name imported from an engine module, wherever in the file the import stands, under whatever other name;
  - `module.function`, where `module` is bound to an engine module by an import;
  - a function's own module's functions and classes, by name;
  - an import itself, which runs that module's top-level code (and its packages').
What it cannot see: a function looked up by a string, or handed over by code outside engine/, research/lab and
research/lab0. The first search counts strings, so the two are read together: what neither reaches is not reached; what
only the first reaches is listed here with its chain, to be read by a person.

A CONTROL, so that "not reached" means something: functions the lab is known to use must be reached by this search.

    python research/workstreams/phase-1/audit2/engine_change_reach_links.py
"""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")

import engine_change_reach as loose  # noqa: E402

from research.lab import pull, results  # noqa: E402

FIRST = loose.OUT
OUT = FIRST.with_name("engine_change_reach_links.json")
CONTROL = (("screener_validation.py", "t_critical"), ("screener_history.py", loose.TOP), ("data_sources/edgar_fundamentals.py", loose.TOP),
           ("spinoffs.py", "factor"), ("price_history.py", "get_history_df"))


def module_file(dotted: str, files) -> str | None:
    """"engine.data_sources.alpaca_client" -> "data_sources/alpaca_client.py"; a package gives its __init__.py."""
    parts = dotted.split(".")
    if parts[0] != "engine":
        return None
    path = "/".join(parts[1:])
    for name in ([f"{path}.py", f"{path}/__init__.py"] if path else ["__init__.py"]):
        if name in files:
            return name
    return None


def bindings(tree: ast.AST, own: str | None, files) -> tuple[dict, dict]:
    """({name: engine module file}, {name: (engine module file, function)}) from every import in a file."""
    modules, functions = {}, {}
    package = ".".join(["engine", *Path(own).parts[:-1]]) if own else ""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                found = module_file(alias.name, files)
                if found and alias.asname:
                    modules[alias.asname] = found
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level and own:
                up = package.split(".")[:len(package.split(".")) - node.level + 1]
                base = ".".join([*up, base]) if base else ".".join(up)
            for alias in node.names:
                name = alias.asname or alias.name
                whole = module_file(f"{base}.{alias.name}", files)
                if whole:
                    modules[name] = whole
                elif module_file(base, files):
                    functions[name] = (module_file(base, files), alias.name)
    return modules, functions


def links(node: ast.AST, own: str | None, modules: dict, functions: dict, files: dict, code: dict) -> set:
    """Every piece of engine code this piece of code makes a link to."""
    out = set()

    def run(dotted: str):                          # an import runs the module, and every package above it
        parts = dotted.split(".")
        out.update((found, loose.TOP) for n in range(1, len(parts) + 1) if (found := module_file(".".join(parts[:n]), files)))

    for inner in ast.walk(node):
        if isinstance(inner, ast.Import):
            for alias in inner.names:
                run(alias.name)
        elif isinstance(inner, ast.ImportFrom):
            for alias in inner.names:
                if not inner.level:
                    run(f"{inner.module}.{alias.name}")
                    run(inner.module or "")
        elif isinstance(inner, ast.Name):
            if inner.id in functions:
                out.add(functions[inner.id])
            if own and (own, inner.id) in code:
                out.add((own, inner.id))
            if inner.id in modules:
                out.add((modules[inner.id], loose.TOP))
        elif isinstance(inner, ast.Attribute):
            text = ast.unparse(inner)
            base, _, last = text.rpartition(".")
            found = modules.get(base) or module_file(base, files)
            if found:
                out.add((found, last))
    return {hit for hit in out if hit in code}


def main() -> int:
    first = json.loads(FIRST.read_text(encoding="utf-8"))
    tree = first["new_engine_tree"]
    files = {name: loose.git("show", f"{tree}:{name}") for name in loose.git("ls-tree", "-r", "--name-only", tree).splitlines() if name.endswith(".py")}
    code = {(path, name): node for path, source in files.items() for name, node in loose.pieces(source).items()}
    bound = {path: bindings(ast.parse(source), path, files) for path, source in files.items()}
    folders = {"research/lab": {}, "research/lab0": {}}
    for folder, found in folders.items():
        for path in sorted((loose.REPO / folder).rglob("*.py")):
            source = ast.parse(path.read_text(encoding="utf-8"))
            found[path.relative_to(loose.REPO).as_posix()] = links(source, None, *bindings(source, None, files), files, code)

    def follow(starts: dict) -> dict:
        chains, left = {}, []
        for where, hits in starts.items():
            for hit in sorted(hits):
                if hit not in chains:
                    chains[hit] = [where, ":".join(hit)]
                    left.append(hit)
        while left:
            here = left.pop(0)
            for hit in sorted(links(code[here], here[0], *bound[here[0]], files, code)):
                if hit not in chains:
                    chains[hit] = [*chains[here], ":".join(hit)]
                    left.append(hit)
        return chains

    reached = {folder: follow(starts) for folder, starts in folders.items()}
    out = {"rule": "this script's docstring", "first_search": FIRST.name, "new_engine_tree": tree,
           "engine_code_reached": {folder: len(found) for folder, found in reached.items()},
           "control": {":".join(hit): reached["research/lab"].get(hit) for hit in CONTROL},
           "changed": [{**{k: item[k] for k in ("file", "function", "how")},
                        "linked_to_by": sorted(":".join(piece) for piece, node in code.items() if piece != (item["file"], item["function"]) and
                                               (item["file"], item["function"]) in links(node, piece[0], *bound[piece[0]], files, code)),
                        **{f"reached_from_{folder}_by": found.get((item["file"], item["function"])) for folder, found in reached.items()},
                        "the_first_search_said": item["reached_from_the_lab_by"]} for item in first["changed"]]}
    results.write_new(OUT, out)
    print("engine code reached:", out["engine_code_reached"])
    for name, chain in out["control"].items():
        print(f"   control {name}: {' > '.join(chain) if chain else 'NOT REACHED'}")
    for item in out["changed"]:
        print(f"{item['file']}: {item['function']} | linked to by {item['linked_to_by'] or 'nothing'} | from research/lab: "
              f"{item['reached_from_research/lab_by'] or 'NO'} | from research/lab0: {item['reached_from_research/lab0_by'] or 'NO'}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():
        raise SystemExit(main())
