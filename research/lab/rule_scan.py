"""
Scans that hold the research code to the owner's rules (his rulings of 14 Dec
2026 on report 01a, carried out in session C1). The SOURCE of the files is
read; nothing of the project is imported or run. Each scan over-counts on
purpose, as research.lab.script_scan does: a line a run would never reach
still counts, and a name that is flagged is brought to the lead, not judged
here. The tests are tests/research/test_lab_rule_scan.py.

  6.1   features_that_open: "A feature module never opens a file; a scan
        test fails one that does." New data comes in as a panel table read
        through view.table (research.lab.features.interface).
  2d on report 01c (20 Dec 2026)   reaches_behind_the_view: "The feature
        scan names _panel and any view._ in a feature module."
  4.7, 1.4  "The scans cover research/workstreams/** and catch any write
        into a results folder, and a script with neither the scratch start
        nor no_network": result_writes, without_a_start; and his rule of 5
        Dec 2026, "A dry run makes no network call", over the same folders:
        dry_runs_with_the_network.
  3.3   asks_for_bars_outside_no_network: "Any script that asks the engine
        for bars runs inside no_network."
  6.7   passed_by_hand: what a workstream's own files may not pass by hand
        (report 01a's list, with session B2's additions).
  the freeze   names_the_freeze: "a scan fails if any file under
        research/workstreams/ names phase-3.yaml or P3-FREEZE."
  the site's lists   reads_the_sites_lists (27 Dec 2026): the lab reads its
        own copy of the two stock lists (research.lab.stock_lists), and a scan
        fails if anything but the records of past runs reads the site's.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

FEATURES = Path("research") / "lab" / "features"

# 6.1. A call that opens, reads, writes or lists a file, or opens a database or the network: by its name, whatever
# it is called on (pd.read_csv, json.load, np.load, Path.read_text, folder.glob, sqlite3.connect, ...).
OPENING_CALLS = frozenset({
    "open", "read_text", "read_bytes", "write_text", "write_bytes", "read_csv", "read_parquet", "read_json", "read_excel",
    "read_feather", "read_pickle", "read_table", "read_fwf", "read_hdf", "read_sql", "read_orc", "read_xml", "read_html",
    "read_stata", "read_sas", "read_spss", "loadtxt", "genfromtxt", "fromfile", "load", "safe_load", "iterdir", "glob",
    "rglob", "scandir", "listdir", "walk", "connect", "urlopen"})
# Modules whose work is files, databases or the network: a feature module imports none of them.
FILE_MODULES = frozenset({"io", "os", "pathlib", "glob", "shutil", "pickle", "shelve", "sqlite3", "duckdb", "pyarrow", "requests",
                          "urllib", "http", "socket", "tempfile", "zipfile", "gzip", "tarfile", "h5py"})
# THE LEAD'S READING (14 Dec 2026, his to change): a workstream's feature module (a folder under research/lab/features/)
# reaches the lab only through research.lab.features, and never the project's doors to files: the rest of the lab (its
# paths, price door, run settings, results), Phase 0's code, the engine, the database package, or the workstreams' scripts.
# The lab's own feature modules (research/lab/features/*.py) score the existing factors through the engine and Phase 0's
# loop, and open no file themselves: they are held to the first two lists only.
WORKSTREAM_MAY_IMPORT = "research.lab.features"
WORKSTREAM_MAY_NOT_IMPORT = ("research.lab", "research.lab0", "research.workstreams", "engine", "db")


# 4.7 and 1.4: the scans over research/workstreams/**.
WORKSTREAMS = Path("research") / "workstreams"
RUN_LINE = "__main__"
RESULTS_IN_A_PATH = re.compile(r"(^|[\\/])results([\\/]|$)")            # a string that is, or holds, a results folder
PATH_PARTS = frozenset({"parent", "parents", "stem", "name"})
PATH_METHODS = frozenset({"with_name", "with_suffix", "with_stem", "joinpath", "resolve", "absolute", "expanduser", "glob", "rglob", "iterdir"})
PATH_MAKERS = frozenset({"Path", "PurePath", "PureWindowsPath", "PurePosixPath", "str", "join", "abspath", "normpath", "fspath"})
FILE_FUNCTION_MODULES = frozenset({"os", "shutil", "np", "numpy", "io", "codecs", "pd", "pandas", "pq", "pyarrow", "json", "pickle"})
COPIES = frozenset({"copy", "copy2", "copyfile", "copytree", "move"})
MODULE_WRITES = frozenset({"save", "savez", "savez_compressed", "savetxt", "remove", "unlink", "rmdir", "removedirs", "rmtree", "rename",
                           "replace", "renames", "write_table"})
TWO_PATHS = frozenset({"rename", "replace", "renames"})
PATH_WRITES = frozenset({"write_text", "write_bytes", "touch", "unlink", "rmdir", "symlink_to", "hardlink_to"})
FRAME_WRITES = frozenset({"to_csv", "to_parquet", "to_json", "to_excel", "to_pickle", "to_feather", "to_hdf", "to_stata", "savefig"})
PATH_KEYWORDS = ("path", "path_or_buf", "file", "fname", "excel_writer", "where", "src", "dst")
STARTS = ("use_scratch", "start_up", "start_up_sec", "no_network", "no_network_on_a_dry_run")
DRY_RUN_FLAGS = ('"--dry-run"', '"--count-only"', "'--dry-run'", "'--count-only'")

# 3.3: the engine cache's bar functions (engine/cache.py), and the doors 3.3's scan does not follow.
CACHE_BARS = frozenset({"get_price_history", "get_bars_for", "get_cached_price_dates", "save_price_bars"})
NOT_FOLLOWED = ("research.lab", "research.lab0")

# 6.7, with session B2's additions: what a workstream's own files may not pass by hand.
OWN_FOLDERS = (Path("research") / "workstreams", Path("research") / "lab" / "features", Path("tests") / "research")
WORKSTREAM_PREFIX = "ws_"
NEW_FEATURE = "new_feature"
BY_HAND_KEYWORDS = frozenset({"freeze", "registry_folder", "control_result", "run", "settings", "refused_names"})
PRIVATE_NAMES = frozenset({"_MADE", "is_own", "labs_own", "_made_as", "_RUNS"})

# The site's lists of today's members (project decision, 27 Dec 2026): the engine's module of them, their folder and their files. The
# module's name is put together here so that this file is not one that names it.
SITES_LISTS = ".".join(("engine", "universe"))
SITES_LIST_FOLDER = ("engine", "data")
SITES_LIST_FILES = re.compile(r"engine[\\/]+data(?!\w)|\bsp[45]00\.txt")
DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)

# The freeze's one place (the owner, 14 Dec 2026): no file under research/workstreams/ names it.
THE_FREEZES_NAMES = ("phase-3.yaml", "P3-FREEZE")


def _python_files(folder: Path) -> list[Path]:
    return sorted(path for path in folder.rglob("*.py") if "__pycache__" not in path.parts) if folder.is_dir() else []


def _call_name(node: ast.Call) -> str:
    func = node.func
    return func.attr if isinstance(func, ast.Attribute) else func.id if isinstance(func, ast.Name) else ""


def _imports(tree: ast.AST) -> list[tuple[int, str]]:
    """[(line, the module named)]: every import, wherever it is written. A relative import names no module of the
    project's packages here: it stays inside its own package."""
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out += [(node.lineno, alias.name) for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and not node.level and node.module:
            out.append((node.lineno, node.module))
            out += [(node.lineno, f"{node.module}.{alias.name}") for alias in node.names]
    return out


def _under(module: str, package: str) -> bool:
    return module == package or module.startswith(package + ".")


def _workstream_files(root: Path) -> list[Path]:
    return _python_files(root / WORKSTREAMS)


def _is_a_script(text: str) -> bool:
    return RUN_LINE in text


def _segment(text: str, node: ast.AST | None) -> str:
    return (ast.get_source_segment(text, node) or "") if node is not None else ""


def _in_results(node: ast.AST | None, names: set[str]) -> bool:
    """Whether an expression is a path in a results folder: a string that names one ("results/x.json"), a name that
    holds one, or a path built from one (a "/" or "+" join, Path(...), str(...), os.path.join(...), .parent,
    .with_suffix(...), .glob(...), an item of a list, tuple or dict of them, either side of an "if")."""
    if node is None:
        return False
    if isinstance(node, ast.Constant):
        return isinstance(node.value, str) and bool(RESULTS_IN_A_PATH.search(node.value))
    if isinstance(node, ast.JoinedStr):
        return any(_in_results(part.value if isinstance(part, ast.FormattedValue) else part, names) for part in node.values)
    if isinstance(node, ast.Name):
        return node.id in names
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Div, ast.Add)):
        return _in_results(node.left, names) or _in_results(node.right, names)
    if isinstance(node, ast.Attribute):
        return node.attr in PATH_PARTS and _in_results(node.value, names)
    if isinstance(node, ast.Subscript):
        return _in_results(node.value, names)
    if isinstance(node, ast.IfExp):
        return _in_results(node.body, names) or _in_results(node.orelse, names)
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return any(_in_results(item, names) for item in node.elts)
    if isinstance(node, ast.Dict):
        return any(_in_results(item, names) for item in node.values)
    if isinstance(node, ast.Call):
        func = node.func
        if isinstance(func, ast.Attribute) and func.attr in PATH_METHODS:
            return _in_results(func.value, names) or any(_in_results(arg, names) for arg in node.args)
        if _call_name(node) in PATH_MAKERS:
            return any(_in_results(arg, names) for arg in node.args)
    return False


def _results_names(tree: ast.AST, text: str = "") -> set[str]:
    """The names in a file that hold a path in a results folder (`_in_results`): assigned one, or looping over
    some. Read to a fixed point, so a name made from such a name is one too."""
    pairs = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value is not None:
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            pairs.append(([t.id for target in targets for t in ast.walk(target) if isinstance(t, ast.Name)], node.value))
        elif isinstance(node, (ast.For, ast.comprehension)):
            pairs.append(([t.id for t in ast.walk(node.target) if isinstance(t, ast.Name)], node.iter))
    found: set[str] = set()
    while True:
        more = {name for names, value in pairs if _in_results(value, found) for name in names} - found
        if not more:
            return found
        found |= more


def _write_targets(node: ast.Call) -> list[ast.AST]:
    """The path expressions a call writes, renames or removes; [] for a call that does none of that.

    open(path, "w"), io.open(...)          the path, when the mode writes ("w", "x", "a" or "+")
    Path(...).open("w")                    the path it is called on, likewise
    os.remove(path), np.save(path, ...)    a module's function: the first argument (both for a rename)
    shutil.copy(source, destination)       both arguments
    Path(...).write_text(...), .unlink()   the path it is called on
    Path(...).rename(target)               the path and the target (one argument, no keyword: str.replace has two)
    frame.to_csv(path), .to_parquet(...)   the first argument, or the path by keyword"""
    name = _call_name(node)
    func = node.func
    keywords = {keyword.arg: keyword.value for keyword in node.keywords if keyword.arg}
    by_keyword = [keywords[key] for key in PATH_KEYWORDS if key in keywords]
    of_a_module = isinstance(func, ast.Name) or (isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name)
                                                 and func.value.id in FILE_FUNCTION_MODULES)
    if name == "open":
        if of_a_module:
            mode, paths = (node.args[1] if len(node.args) > 1 else keywords.get("mode")), list(node.args[:1]) + by_keyword
        else:
            mode, paths = (node.args[0] if node.args else keywords.get("mode")), [func.value]
        return paths if isinstance(mode, ast.Constant) and isinstance(mode.value, str) and set(mode.value) & set("wxa+") else []
    if of_a_module:
        if name in COPIES:
            return list(node.args[:2]) + by_keyword
        if name in MODULE_WRITES:
            return list(node.args[:2] if name in TWO_PATHS else node.args[:1]) + by_keyword
        return []
    if name in PATH_WRITES:
        return [func.value]
    if name in TWO_PATHS and len(node.args) == 1 and not node.keywords:
        return [func.value, node.args[0]]
    if name in FRAME_WRITES:
        return list(node.args[:1]) + by_keyword
    return []


def result_writes(root) -> dict[str, list[str]]:
    """{file: each write into a results folder in it} for every .py under research/workstreams/, sub-folders too
    (the owner, 14 Dec 2026, 4.7 and 1.4). A write is one that does not go through the results door
    (research.lab.results.write_new, write_new_table; research.lab.harness.write): a file written, opened for
    writing, copied or moved there, renamed or removed. A path is in a results folder when its expression names a
    results folder in a string, or a name that holds one. {} where there is none."""
    root = Path(root).resolve()
    out: dict[str, list[str]] = {}
    for path in _workstream_files(root):
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text, filename=str(path))
        names = _results_names(tree)
        found = sorted({(node.lineno, f"line {node.lineno}: {_call_name(node)}(") for node in ast.walk(tree) if isinstance(node, ast.Call)
                        and any(_in_results(target, names) for target in _write_targets(node))})
        if found:
            out[path.relative_to(root).as_posix()] = [what for _, what in found]
    return dict(sorted(out.items()))


def _calls(tree: ast.AST) -> set[str]:
    return {_call_name(node) for node in ast.walk(tree) if isinstance(node, ast.Call)}


def without_a_start(root) -> list[str]:
    """Every script under research/workstreams/ (a file with a run line, sub-folders too) that calls neither the
    scratch start (research.lab0.guard.use_scratch; a pull's start_up or start_up_sec) nor no_network
    (research.lab.pull.no_network, or no_network_on_a_dry_run) anywhere in it (the owner, 14 Dec 2026, 4.7: "a script
    with neither the scratch start nor no_network"). [] where there is none."""
    root = Path(root).resolve()
    out = []
    for path in _workstream_files(root):
        text = path.read_text(encoding="utf-8")
        if _is_a_script(text) and not (_calls(ast.parse(text, filename=str(path))) & set(STARTS)):
            out.append(path.relative_to(root).as_posix())
    return sorted(out)


def dry_runs_with_the_network(root) -> list[str]:
    """Every script under research/workstreams/ with a dry run (it names "--dry-run" or "--count-only") that does not
    call no_network_on_a_dry_run (the owner, 5 Dec 2026: "A dry run makes no network call, with a test"; his ruling 1.4 of
    14 Dec 2026 carries it to every folder). [] where there is none."""
    root = Path(root).resolve()
    out = []
    for path in _workstream_files(root):
        text = path.read_text(encoding="utf-8")
        if _is_a_script(text) and any(flag in text for flag in DRY_RUN_FLAGS) and "no_network_on_a_dry_run" not in _calls(ast.parse(text)):
            out.append(path.relative_to(root).as_posix())
    return sorted(out)


def _asks_the_cache(path: Path) -> list[str]:
    """[what in a file asks the engine's cache for bars]: a call of one of its bar functions, or one imported by name."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found = [f"line {node.lineno}: {_call_name(node)}(" for node in ast.walk(tree) if isinstance(node, ast.Call) and _call_name(node) in CACHE_BARS]
    found += [f"line {node.lineno}: imports {node.module}.{alias.name}" for node in ast.walk(tree)
              if isinstance(node, ast.ImportFrom) and node.module == "engine.cache" for alias in node.names if alias.name in CACHE_BARS]
    return found


def asks_for_bars_outside_no_network(root) -> dict[str, list[str]]:
    """{script: how it asks the engine for bars} for every script under research/workstreams/ that asks the engine
    for bars and does not call no_network (the owner, 14 Dec 2026, 3.3: "Any script that asks the engine for bars runs inside
    no_network"). no_network_on_a_dry_run alone is not enough: it leaves a real run on the network.

    ASKS THE ENGINE FOR BARS, the lead's reading (his to change): the script, or a workstream module it imports (a helper
    script by its bare name), reaches the engine's price code (research.lab.script_scan.PRICE_CODE: engine.price_history
    and what it fetches with), however far down through the engine's own modules (engine.screener reaches it); or calls
    or imports by name one of the engine cache's bar functions (CACHE_BARS). The lab's doors and Phase 0's code are not
    followed: the lab's price door hands out the saved files, and the existing score's features are handed their bars.
    {} where there is none."""
    from research.lab import script_scan

    root = Path(root).resolve()
    files, graph = script_scan._graph(root)
    out: dict[str, list[str]] = {}
    for name, path in files.items():
        if not _under(name, "research.workstreams") or not _is_a_script(path.read_text(encoding="utf-8")):
            continue
        if "no_network" in _calls(ast.parse(path.read_text(encoding="utf-8"), filename=str(path))):
            continue
        seen, todo = {name}, [name]
        while todo:
            for found in graph.get(todo.pop(), ()):
                if found not in seen and not any(_under(found, door) for door in NOT_FOLLOWED):
                    seen.add(found)
                    todo.append(found)
        how = [f"reaches {code}" for code in sorted(set(script_scan.PRICE_CODE) & seen)]
        for module in sorted(module for module in seen if _under(module, "research.workstreams")):
            how += [f"{'' if module == name else files[module].relative_to(root).as_posix() + ', '}{what}" for what in _asks_the_cache(files[module])]
        if how:
            out[path.relative_to(root).as_posix()] = how
    return dict(sorted(out.items()))


def _workstreams_own_files(root: Path) -> list[Path]:
    """The .py files of every workstream's own folders that hold code (PROGRAM.md Section 9, the owner's ruling 6.5):
    research/workstreams/ws_XX/, research/lab/features/ws_XX/ and tests/research/ws_XX/, sub-folders too."""
    out = []
    for parent in OWN_FOLDERS:
        folder = root / parent
        if folder.is_dir():
            for own in sorted(path for path in folder.iterdir() if path.is_dir() and path.name.startswith(WORKSTREAM_PREFIX)):
                out += _python_files(own)
    return out


def _purpose_is_new_feature(value: ast.AST) -> bool:
    if isinstance(value, ast.Constant):
        return value.value == NEW_FEATURE
    return (isinstance(value, ast.Attribute) and value.attr == "NEW_FEATURE") or (isinstance(value, ast.Name) and value.id == "NEW_FEATURE")


def passed_by_hand(root) -> dict[str, list[str]]:
    """{file: each setting it passes by hand} for a workstream's own files (the owner, 14 Dec 2026, C1: "the scans of 6.1,
    6.7 (with B2's additions)"): a keyword in BY_HAND_KEYWORDS; the lab's private names in PRIVATE_NAMES, as a name, an
    attribute, a keyword or a string; a Config built by hand; dataclasses.replace (on anything: the scan cannot tell a
    Config from another object); and a purpose that is not "new_feature" written out or harness.NEW_FEATURE. {} where
    there is none."""
    root = Path(root).resolve()
    out: dict[str, list[str]] = {}
    for path in _workstreams_own_files(root):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        from_dataclasses = {alias.asname or alias.name for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
                            and node.module == "dataclasses" for alias in node.names if alias.name == "replace"}
        found = []
        for node in ast.walk(tree):
            line = getattr(node, "lineno", 0)
            if isinstance(node, ast.keyword) and node.arg:
                if node.arg in BY_HAND_KEYWORDS or node.arg in PRIVATE_NAMES:
                    found.append((line, f"{node.arg}="))
                elif node.arg == "purpose" and not _purpose_is_new_feature(node.value):
                    found.append((line, f"purpose={ast.unparse(node.value)}"))
            elif isinstance(node, ast.Name) and node.id in PRIVATE_NAMES:
                found.append((line, node.id))
            elif isinstance(node, ast.Attribute) and node.attr in PRIVATE_NAMES:
                found.append((line, node.attr))
            elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in PRIVATE_NAMES:
                found.append((line, repr(node.value)))
            elif isinstance(node, ast.Call):
                name = _call_name(node)
                if name == "Config":
                    found.append((line, "Config( built by hand"))
                elif name == "replace" and ((isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name)
                                             and node.func.value.id == "dataclasses") or (isinstance(node.func, ast.Name) and node.func.id in from_dataclasses)):
                    found.append((line, "dataclasses.replace("))
        if found:
            out[path.relative_to(root).as_posix()] = [f"line {line}: {what}" for line, what in sorted(set(found))]
    return dict(sorted(out.items()))


def names_the_freeze(root) -> list[str]:
    """Every file under research/workstreams/, of any kind and in any sub-folder, that names phase-3.yaml or P3-FREEZE,
    in any case (the owner, 14 Dec 2026, his word on session B1's first reading: "a scan fails if any file under
    research/workstreams/ names phase-3.yaml or P3-FREEZE"). The freeze is read from one recorded place, by the lab
    (research.lab.locks). [] where there is none."""
    root = Path(root).resolve()
    folder = root / WORKSTREAMS
    out = []
    if folder.is_dir():
        for path in sorted(folder.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                text = path.read_bytes().decode("utf-8", errors="ignore").lower()
                if any(name.lower() in text for name in THE_FREEZES_NAMES):
                    out.append(path.relative_to(root).as_posix())
    return out


def reaches_behind_the_view(root) -> dict[str, list[str]]:
    """{feature module: each private name it asks of something it was handed} for every .py under research/lab/features/,
    sub-folders too (the owner, 20 Dec 2026, his ruling 2d on report 01c: "The feature scan names _panel and any view._ in a
    feature module"). Named: `_panel`, as a name, an attribute or a string; a name that starts with one underscore, and
    `__dict__`, asked of anything but `self`, `cls` or something the module imports (a view may go by any name); and
    the same asked by getattr. {} where there is none."""
    root = Path(root).resolve()
    out: dict[str, list[str]] = {}
    for path in _python_files(root / FEATURES):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        its_own = {"self", "cls"} | {(alias.asname or alias.name).split(".")[0] for node in ast.walk(tree)
                                     if isinstance(node, (ast.Import, ast.ImportFrom)) for alias in node.names}
        found = []
        for node in ast.walk(tree):
            line = getattr(node, "lineno", 0)
            if isinstance(node, ast.Attribute):
                private = node.attr == "__dict__" or (node.attr.startswith("_") and not node.attr.startswith("__"))
                if node.attr == "_panel" or (private and not (isinstance(node.value, ast.Name) and node.value.id in its_own)):
                    found.append((line, ast.unparse(node)))
            elif isinstance(node, (ast.Name, ast.arg)) and (node.id if isinstance(node, ast.Name) else node.arg) == "_panel":
                found.append((line, "_panel"))
            elif isinstance(node, ast.Constant) and node.value == "_panel":
                found.append((line, repr(node.value)))
            elif isinstance(node, ast.Call) and _call_name(node) == "getattr" and len(node.args) > 1 and isinstance(node.args[1], ast.Constant) \
                    and str(node.args[1].value).startswith("_"):
                found.append((line, ast.unparse(node)))
        if found:
            out[path.relative_to(root).as_posix()] = [f"line {line}: {what}" for line, what in sorted(set(found))]
    return dict(sorted(out.items()))


def _project_names(tree: ast.AST) -> dict[str, str]:
    """{a name in the file: the dotted name an import bound it to}, wherever the import is written."""
    out: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                out[alias.asname or alias.name.split(".")[0]] = alias.name if alias.asname else alias.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom) and not node.level and node.module:
            for alias in node.names:
                out[alias.asname or alias.name] = f"{node.module}.{alias.name}"
    return out


def _dotted_uses(tree: ast.AST, names: dict[str, str]) -> set[tuple[int, str]]:
    """{(line, dotted name)}: every module or member an import names, and every a.b.c whose first part an import bound."""
    out = set(_imports(tree))
    for node in ast.walk(tree):
        parts, at = [], node
        while isinstance(at, ast.Attribute):
            parts.append(at.attr)
            at = at.value
        if parts and isinstance(at, ast.Name) and at.id in names:
            out.add((node.lineno, ".".join([names[at.id], *reversed(parts)])))
    return out


def _the_engines_routes(root: Path) -> set[str]:
    """The dotted name of every function or class of the engine that uses the site's lists (SITES_LISTS), itself or through
    another, however far down; and SITES_LISTS itself. A module whose own top lines use them is named whole."""
    uses: dict[str, set[str]] = {}
    for path in _python_files(root / "engine"):
        module = ".".join(path.relative_to(root).with_suffix("").parts).removesuffix(".__init__")
        if module == SITES_LISTS:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        names, own = _project_names(tree), {node.name for node in tree.body if isinstance(node, DEFINITIONS)}
        for part in tree.body:
            if isinstance(part, (ast.Import, ast.ImportFrom)):
                continue                                                            # an import alone reads nothing
            who = f"{module}.{part.name}" if isinstance(part, DEFINITIONS) else module
            found = uses.setdefault(who, set())
            found |= {name for _, name in _dotted_uses(part, names)}
            for node in ast.walk(part):
                if isinstance(node, ast.Name):
                    found.add(f"{module}.{node.id}" if node.id in own else names.get(node.id, ""))
    routes = {SITES_LISTS}
    while True:
        more = {who for who, found in uses.items() if who not in routes and any(_on_a_route(name, routes) for name in found)}
        if not more:
            return routes
        routes |= more


def _on_a_route(name: str, routes: set[str]) -> bool:
    parts = name.split(".")
    return any(".".join(parts[:n]) in routes for n in range(1, len(parts) + 1))


def _names_the_lists_files(tree: ast.AST) -> list[tuple[int, str]]:
    """[(line, what)]: a string that names the lists' folder, a list's file or the engine's module of them; or a path joined
    from the folder's two names. Docstrings are words and are not read."""
    words = {id(node.body[0].value) for node in ast.walk(tree) if isinstance(node, (ast.Module, *DEFINITIONS)) and node.body
             and isinstance(node.body[0], ast.Expr)}
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in words:
            if SITES_LIST_FILES.search(node.value) or SITES_LISTS in node.value:
                out.append((node.lineno, f"names {node.value[:60]!r}"))
        joined = ([node.left.right if isinstance(node.left, ast.BinOp) else node.left, node.right]
                  if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div) else node.args if isinstance(node, ast.Call) else [])
        said = [part.value if isinstance(part, ast.Constant) else None for part in joined]
        if any(tuple(said[at:at + 2]) == SITES_LIST_FOLDER for at in range(len(said))):
            out.append((node.lineno, "joins the lists' folder"))
    return out


def reads_the_sites_lists(root) -> dict[str, list[str]]:
    """{file: how} for every .py under research/ that can read the site's lists of today's members (engine/universe.py and
    its two files), which follow the index and so change. The lab reads its own copy (research.lab.stock_lists).

    By any of these routes: the engine's module of them, imported or named in a string; a function of the engine that uses
    them, however many calls down (engine.screener is used by the lab, and one of its functions reads them); the files, by
    their folder or name; or a module under research/ that does one of those, imported however far down. NOT SEEN: a script
    another starts by its path, and a file name put together at the run. {} where there is none."""
    from research.lab import script_scan

    root = Path(root).resolve()
    routes = _the_engines_routes(root)
    files, graph = script_scan._graph(root)
    ours = {name: path for name, path in files.items() if _under(name, "research")}
    how: dict[str, list[str]] = {}
    for name, path in ours.items():
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        found = _names_the_lists_files(tree) + [(line, f"uses {used}") for line, used in _dotted_uses(tree, _project_names(tree))
                                                if _under(used, "engine") and _on_a_route(used, routes)]
        if found:
            how[name] = [f"line {line}: {what}" for line, what in sorted(set(found))]
    only_ours = {name: {found for found in graph[name] if found in ours} for name in ours}
    out = dict(how)
    for name in ours.keys() - how.keys():
        through = sorted(set(how) & script_scan._reached(name, only_ours))
        if through:
            out[name] = [f"through {ours[one].relative_to(root).as_posix()}" for one in through]
    return {ours[name].relative_to(root).as_posix(): out[name] for name in sorted(out)}


def features_that_open(root) -> dict[str, list[str]]:
    """{feature module: what in it opens a file} for every .py under research/lab/features/, sub-folders too
    (the owner, 14 Dec 2026, 6.1). {} where none does."""
    root = Path(root).resolve()
    folder = root / FEATURES
    out: dict[str, list[str]] = {}
    for path in _python_files(folder):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        found = [f"line {node.lineno}: {_call_name(node)}(" for node in ast.walk(tree)
                 if isinstance(node, ast.Call) and _call_name(node) in OPENING_CALLS]
        a_workstreams = path.parent != folder
        for line, module in _imports(tree):
            if module.split(".")[0] in FILE_MODULES:
                found.append(f"line {line}: imports {module}")
            elif a_workstreams and not _under(module, WORKSTREAM_MAY_IMPORT) and any(_under(module, door) for door in WORKSTREAM_MAY_NOT_IMPORT):
                found.append(f"line {line}: imports {module}")
        if found:
            out[path.relative_to(root).as_posix()] = sorted(set(found), key=lambda text: (int(text.split(":")[0][5:]), text))
    return dict(sorted(out.items()))
