"""Phase 1 audit, part 3 (reproducibility): each re-run's result beside the
saved result it re-makes, field by field. Written before it is run, and before
any re-run's result is compared.

THE PAIRS. Every file results/part3_<name> in the audit's folder, other than
the runner's logs (part3_runlog_*) and this script's own result, is the
re-run of research/workstreams/phase-1/results/<name> in THIS working copy
(the saved result as it stands at the working copy's HEAD). A re-run with no
saved file of that name is listed, not compared.

THE COMPARISON (JSON). Both files are read and walked together: a dict key by
key, a list position by position, a leaf by equality. Every place they differ
is one difference, with its path, both values and, for two numbers, the gap.
A key on one side only, and a list of another length, are differences too
(the extra positions counted, not walked).

STAMPS. A difference is a STAMP when its path passes through a key that names
when, where or from what commit a run was made: any key in STAMP_KEYS below
or any key with "minutes" in it. Stamps are counted apart and decide nothing.

ROUNDING. Two numbers that differ by no more than 1e-9 are counted apart as
"rounding", and shown; they are not called identical.

VERDICT A FILE.
  identical                          no difference of any kind
  identical apart from stamps        every difference is a stamp
  different                          any other difference (listed: the
                                     first 200 by path, and the count)
A .md file: identical, or different with the number of lines that differ.

THE VERDICTS INSIDE. Every leaf whose key is "passes", "every_gate_passes" or
starts with "passes" is listed side by side (saved, re-run), so that a gate
whose verdict changes is seen first.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit/part3_compare.py [--print-only]

--print-only prints the summary and writes nothing.
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths, pull, results  # noqa: E402  (importing the lab puts the price-source guard in place)
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from pathlib import Path  # noqa: E402

AUDIT = Path(__file__).resolve().parent
NEW = AUDIT / "results"
SAVED = AUDIT.parent / "results"
OUT = NEW / "part3_compare.json"
PREFIX = "part3_"
STAMP_KEYS = {"run", "today", "started_nz", "finished_nz", "seconds", "elapsed"}
ROUNDING = 1e-9
SHOWN = 200


def is_stamp(path: tuple) -> bool:
    return any(isinstance(part, str) and (part in STAMP_KEYS or "minutes" in part) for part in path)


def walk(a, b, path: tuple, out: list) -> None:
    if isinstance(a, dict) and isinstance(b, dict):
        for key in sorted(set(a) | set(b), key=str):
            if key not in a:
                out.append({"path": path + (key,), "kind": "only in the re-run", "saved": None, "rerun": b[key]})
            elif key not in b:
                out.append({"path": path + (key,), "kind": "only in the saved", "saved": a[key], "rerun": None})
            else:
                walk(a[key], b[key], path + (key,), out)
        return
    if isinstance(a, list) and isinstance(b, list):
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, path + (i,), out)
        if len(a) != len(b):
            out.append({"path": path, "kind": "list length", "saved": len(a), "rerun": len(b)})
        return
    if a == b and type(a) is type(b):
        return
    numbers = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (a, b))
    if numbers and a == b:
        return                                   # 1 and 1.0: the same number
    item = {"path": path, "kind": "value", "saved": a, "rerun": b}
    if numbers:
        item["gap"] = b - a
        item["kind"] = "rounding" if abs(b - a) <= ROUNDING else "value"
    out.append(item)


def verdicts(value, path: tuple = ()) -> dict:
    found = {}
    if isinstance(value, dict):
        for key, inner in value.items():
            if isinstance(key, str) and (key == "every_gate_passes" or key.startswith("passes")) and not isinstance(inner, (dict, list)):
                found["/".join(map(str, path + (key,)))] = inner
            elif isinstance(key, str) and key == "passes" and isinstance(inner, dict):
                for gate, ok in inner.items():
                    found["/".join(map(str, path + (key, gate)))] = ok
            else:
                found.update(verdicts(inner, path + (key,)))
    elif isinstance(value, list):
        for i, inner in enumerate(value):
            found.update(verdicts(inner, path + (i,)))
    return found


def short(value):
    text = json.dumps(value, default=str)
    return value if len(text) <= 300 else text[:300] + " ...(cut)"


def compare_json(saved_path: Path, new_path: Path) -> dict:
    a = json.loads(saved_path.read_text(encoding="utf-8"))
    b = json.loads(new_path.read_text(encoding="utf-8"))
    diffs: list = []
    walk(a, b, (), diffs)
    stamps = [d for d in diffs if is_stamp(d["path"])]
    rest = [d for d in diffs if not is_stamp(d["path"])]
    rounding = [d for d in rest if d["kind"] == "rounding"]
    real = [d for d in rest if d["kind"] != "rounding"]
    if not diffs:
        verdict = "identical"
    elif not rest:
        verdict = "identical apart from stamps"
    else:
        verdict = "different"
    va, vb = verdicts(a), verdicts(b)
    side = {key: {"saved": va.get(key), "rerun": vb.get(key)} for key in sorted(set(va) | set(vb))}
    return {"verdict": verdict, "differences": len(rest), "of_them_rounding_within_1e-9": len(rounding), "stamps": len(stamps),
            "verdicts_side_by_side": side, "a_verdict_changes": any(v["saved"] != v["rerun"] for v in side.values()),
            "stamps_shown": [{"path": "/".join(map(str, d["path"])), "saved": short(d["saved"]), "rerun": short(d["rerun"])} for d in stamps[:40]],
            "first_differences": [{"path": "/".join(map(str, d["path"])), "kind": d["kind"], "saved": short(d["saved"]), "rerun": short(d["rerun"]),
                                   **({"gap": d["gap"]} if "gap" in d else {})} for d in (real + rounding)[:SHOWN]]}


def compare_text(saved_path: Path, new_path: Path) -> dict:
    a = saved_path.read_text(encoding="utf-8").splitlines()
    b = new_path.read_text(encoding="utf-8").splitlines()
    differ = [i for i, (x, y) in enumerate(zip(a, b), start=1) if x != y]
    return {"verdict": "identical" if a == b else "different", "lines_saved": len(a), "lines_rerun": len(b),
            "lines_that_differ_in_the_shared_part": len(differ), "first_lines_that_differ": differ[:40]}


def main(argv: list[str]) -> int:
    pairs, alone = {}, []
    for new_path in sorted(NEW.glob(f"{PREFIX}*")):
        name = new_path.name[len(PREFIX):]
        if name.startswith("runlog_") or new_path == OUT:
            continue
        saved_path = SAVED / name
        if not saved_path.is_file():
            alone.append(new_path.name)
            continue
        pairs[name] = compare_json(saved_path, new_path) if new_path.suffix == ".json" else compare_text(saved_path, new_path)
    out = {"rule": "this script's docstring, written before it was run", "stamp_keys": sorted(STAMP_KEYS) + ["any key with 'minutes' in it"],
           "pairs": pairs, "rerun_files_with_no_saved_file_of_that_name": alone}
    for name, got in pairs.items():
        changes = {k: v for k, v in got.get("verdicts_side_by_side", {}).items() if v["saved"] != v["rerun"]}
        print(f"{name:45s} {got['verdict']:28s} differences {got.get('differences', got.get('lines_that_differ_in_the_shared_part'))}"
              f"{' | VERDICTS THAT CHANGE: ' + json.dumps(changes) if changes else ''}")
    if alone:
        print(f"no saved file: {alone}")
    if "--print-only" not in argv:
        results.write_new(OUT, out, default=str)
        print(f"wrote {OUT.name}")
    guard.assert_scratch(paths.scratch_db())
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main(sys.argv[1:]))
