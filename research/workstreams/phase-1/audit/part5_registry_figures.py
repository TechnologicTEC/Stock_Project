"""Does each figure a registry entry records agree with the result file the
entry names? (The audit's part 5, job B3, 13 Dec 2026.) Written before it is
run. It reads YAML, JSON and text only. No return, no score, no price. No call.
It judges nothing by itself: it sorts the figures into those a result file
holds and those it does not, and the audit reads the second kind by hand.

THE ENTRIES. research/registry/phase-1.yaml and research/registry/ws-00.yaml
(not the archive). An entry is any mapping that has a text field "result" or
"what_the_counts_show" or "reported" AND at least one field whose name starts
with "report_path". Its text is every string in the mapping under those
names. Entries with figures and no named result file are counted apart.

THE RESULT FILES. Every path in the report_path fields that ends in .json or
.md, written in full (research/...) or as a bare file name (a word ending in
.json) in the same folder as the full path before it; and every "results/
<name>.json" the entry's own text names, read in research/workstreams/phase-1/
(added before the first run was kept, because WS00-H2016's report_path names
Phase 0's report and its result file is named in its text only). A file that
is not there is listed.

THE FIGURES. Numbers in the text with a decimal point, and whole numbers of
three digits or more (commas read away), after dates, times, years and
identifiers have been blanked out. A figure with a % is also looked for as a
share (divided by 100). Each is held to every numeric leaf of the named JSON
files: it AGREES when a leaf rounds to it at the figure's own decimals (the
sign must match), it AGREES IN SIZE ONLY when the leaf matches but with the
other sign, and it is NOT FOUND otherwise. For a .md file the figure's text
must be in the file. NOT FOUND is not a fault: a count or a derived figure
is not a leaf. The audit reads each by hand.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit/part5_registry_figures.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, ".")

from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "part5_registry_figures.json"
REGISTRIES = ["research/registry/phase-1.yaml", "research/registry/ws-00.yaml"]
TEXT_KEYS = ("result", "what_the_counts_show", "reported")

MONTHS = "Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec"
BLANK = [re.compile(p) for p in (
    r"\b\d{1,2}(?::\d\d)?\s?(?:am|pm)\b", r"\b\d{1,2}\s(?:" + MONTHS + r")[a-z]*\.?(?:\s20\d\d)?", r"\b(?:" + MONTHS + r")[a-z]*\.?\s\d{1,2}\b",
    r"\b20\d\d-\d\d(?:-\d\d)?\b", r"\b20\d\d\b", r"\b[A-Za-z][A-Za-z0-9.]*-[A-Za-z0-9-]*\d[A-Za-z0-9-]*\b", r"\b\d+[a-z][A-Za-z0-9]*\b",
    r"\b[0-9a-f]{7,40}\b", r"\b\d{10}-\d\d-\d{6}\b", r"\bgrid [A-Z]\b")]
TOKEN = re.compile(r"(?<![\w.])([+-]?)(\d[\d,]*\.\d+|\d{1,3}(?:,\d{3})+|\d{3,})(%?)(?![\w])")
PATH = re.compile(r"research/[\w./-]+\.(?:json|md)")
BARE = re.compile(r"(?<![/\w-])([\w-]+\.json)\b")
IN_TEXT = re.compile(r"\bresults/([\w-]+\.json)")

_leaf_cache: dict = {}


def leaves(obj):
    stack = [obj]
    while stack:
        item = stack.pop()
        if isinstance(item, dict):
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)
        elif isinstance(item, (int, float)) and not isinstance(item, bool):
            yield float(item)


def numbers_of(path: str) -> list[float]:
    if path not in _leaf_cache:
        _leaf_cache[path] = sorted(set(leaves(json.loads(Path(path).read_text(encoding="utf-8")))))
    return _leaf_cache[path]


def files_named(text: str) -> list[str]:
    found, folder = [], None
    for part in re.split(r"[;\n]", text):
        for match in re.finditer(PATH.pattern + "|" + BARE.pattern, part):
            word = match.group(0)
            bare = BARE.match(word)
            if bare and folder:
                found.append(folder + bare.group(1))
            elif PATH.fullmatch(word):
                found.append(word)
                folder = word.rsplit("/", 1)[0] + "/"
    return list(dict.fromkeys(found))


def figures_of(text: str) -> list[dict]:
    for pattern in BLANK:
        text = pattern.sub(lambda m: " " * len(m.group(0)), text)
    out = []
    for match in TOKEN.finditer(text):
        sign, digits, percent = match.groups()
        decimals = len(digits.split(".")[1]) if "." in digits else 0
        out.append({"as_written": match.group(0), "value": (-1 if sign == "-" else 1) * float(digits.replace(",", "")),
                    "decimals": decimals, "percent": bool(percent)})
    return out


def judge(figure: dict, numbers: list[float]) -> str:
    half = 10 ** (-figure["decimals"]) / 2
    for want in ([figure["value"], figure["value"] / 100] if figure["percent"] else [figure["value"]]):
        scale_half = half if want == figure["value"] else half / 100
        if any(abs(round(n, 10) - want) < scale_half + 1e-12 for n in numbers):
            return "agrees"
        if any(abs(abs(n) - abs(want)) < scale_half + 1e-12 for n in numbers):
            return "agrees in size only"
    return "not found"


def entries(node, where="", out=None):
    out = [] if out is None else out
    if isinstance(node, dict):
        if any(key.startswith("report_path") for key in node) and any(key in node for key in TEXT_KEYS):
            out.append((where, node))
        for key, value in node.items():
            entries(value, f"{where}/{key}", out)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            entries(value, f"{where}/{i}", out)
    return out


def main() -> int:
    guard.use_scratch(paths.scratch_db())
    report, totals = [], {"entries": 0, "figures": 0, "agrees": 0, "agrees in size only": 0, "not found": 0, "entries_with_no_file_read": 0}
    for registry in REGISTRIES:
        tree = yaml.safe_load(Path(registry).read_text(encoding="utf-8"))
        for where, entry in entries(tree):
            texts = [str(entry[key]) for key in TEXT_KEYS if key in entry]
            named = " ; ".join(str(value) for key, value in entry.items() if key.startswith("report_path"))
            files = files_named(named) + [f"research/workstreams/phase-1/results/{n}" for n in IN_TEXT.findall(" ".join(texts))]
            files = list(dict.fromkeys(files))
            missing = [name for name in files if not Path(name).exists()]
            jsons = [name for name in files if name.endswith(".json") and Path(name).exists()]
            mds = [name for name in files if name.endswith(".md") and Path(name).exists()]
            numbers = sorted({n for name in jsons for n in numbers_of(name)})
            md_text = " ".join(Path(name).read_text(encoding="utf-8") for name in mds)
            rows = []
            for figure in figures_of(" ".join(texts)):
                verdict = judge(figure, numbers) if jsons else "not found"
                if verdict == "not found" and mds and figure["as_written"].lstrip("+").replace(",", "") in md_text.replace(",", ""):
                    verdict = "agrees"
                rows.append({"figure": figure["as_written"], "verdict": verdict})
                totals["figures"] += 1
                totals[verdict] += 1
            totals["entries"] += 1
            totals["entries_with_no_file_read"] += 0 if (jsons or mds) else 1
            report.append({"registry": registry, "where": where, "id": entry.get("id") or entry.get("name"), "files": files, "files_missing": missing,
                           "figures": len(rows), "not_found": [r["figure"] for r in rows if r["verdict"] == "not found"],
                           "size_only": [r["figure"] for r in rows if r["verdict"] == "agrees in size only"],
                           "agree": sum(r["verdict"] == "agrees" for r in rows)})
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "the audit's sort of registry figures against the named result files; the audit reads 'not found' by hand",
           "totals": totals, "entries": report}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"   {totals} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
