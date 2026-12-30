"""
THE CHECK OF THE CLOSING REPORT (research/reports/03-closing.md), by a session that did not write it. This text is the
rule, committed before the script is run. It shares no code with research/workstreams/phase_3/false_discovery.py,
watchlist.py or closing_report.py, or with tests/research/test_report_03.py, and imports none of them. NO ENTRY IS RUN AND
NO RETURN IS READ: it reads git, the registry, the 48 committed reports, result files already on file, the report's own
text, and the site's files as they stand on the branch.

EACH RULE "holds" OR NOT, set here before anything is read

  A. THE ORDER OF THE COMMITS (git)
     1 rulings first        the commit that first holds ruling L8's words in research/LOG.md comes before the first commit
                            of each rule: false_discovery.py, ws00_tests.csv and watchlist.py
     2 a rule before its    each rule's first commit comes before its result's; each result names, as the commit it was
       result               made from, the parent of the commit that added it
     3 each step once       each result file has one commit in its history and no earlier run beside it; each rule file
                            has one commit; the rule's text as git holds it has the hash its result wrote down
     4 the step, then the   false_discovery.json comes before watchlist.json, and both before the report
       list, then the report
     5 the earlier rulings  L5, L6 and L7 (research/LOG.md) and F3 and F20 (ws_18/LOG.md) are on main at 2c9844d

  B. NOTHING ELSE CHANGED (git, against 2c9844d)
     1 Section 6            PROGRAM.md Section 6 is the same text
     2 no record changed    from 2c9844d to the branch as handed over (5c06b24) no file of research/registry/,
                            research/findings/, research/reviews/ or research/reports/00 to 02d changed, and no file in a
                            results folder but the two added to phase_3/results/
     3 moved word for word  the archive file, after its own opening, is the old hand-over less the three sections the new
                            one keeps, to the letter
     4 only the check since from 5c06b24 to HEAD the files changed are this check's own and the lead's three records

  C. THE TWO STEPS, MADE AGAIN FROM THE REPORTS
     1 the count            65 from the registry files: an entry's n_variants_tried where it is a number, else the count a
                            later dated block gives it; a gate or a harness check counts nothing. ws00_tests.csv has one
                            row a test, the rows of an entry as many as its count
     2 each p               an entry's p is the larger of its two-sided Student's p, from its own t at its own months less
                            one, and the share of its 20,000 noise features at or beyond its |t|; WS-00's two with a
                            headline from the file and path the table names. Each agrees with false_discovery.json
     3 the step             Benjamini and Hochberg at 10% over the 65, as recorded and with WS-00's 41 at 0: rank, line and
                            pass agree with false_discovery.json and with every cell of the report's table
     4 any reading          BESIDE IT, DECIDING NOTHING: 10,000 seeded draws of WS-00's 41 p's between 0 and 1 (three in
                            ten set to 0), and all 41 at 1. In how many does any of the 24 entries pass
     5 the watchlist        ruling L5's conditions as ruling L7 reads them, and the other reading: each condition, each
                            entry's place and the two lists agree with watchlist.json and with every cell of the report's
                            table. The line is the one-sided 5% value of Student's t at the entry's own months less one
     6 the ranges           an entry's range of t in the bound of 28 Dec 2026 crosses its line when one end is under it and
                            the other at or over it; the nine and their figures agree with the report's second table
     7 the chances          the lowest and highest chance of each group of Section 4's table, from the three power files
     8 the longer holds     BESIDE IT: of the 96 verdicts at 63 and 126 trading days on the fixed offset, how many clear
                            both bars, and on which side

  D. FIGURES AND QUOTATIONS (held.csv, site_words.csv; committed with this text)
     1 held                 each row's words are in the report and its figure or words are in the source it names. A row
                            marked "differs" holds on both sides too: the review says what the difference is
     2 the site's words     each row's words stand in its file at its lines, on the branch

    (from the working copy's top) python -m research.reviews.closing_report.checks
"""
from __future__ import annotations

import bisect
import csv
import hashlib
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path

import yaml
from scipy import stats

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "checks.json"
REPORT = "research/reports/03-closing.md"
BASE, HANDED_OVER = "2c9844d", "5c06b24"
PHASE_3 = "research/workstreams/phase_3"
STEP, LIST = f"{PHASE_3}/results/false_discovery.json", f"{PHASE_3}/results/watchlist.json"
RULES_OF = {STEP: (f"{PHASE_3}/false_discovery.py", f"{PHASE_3}/ws00_tests.csv"), LIST: (f"{PHASE_3}/watchlist.py",)}
BOUND = "research/workstreams/phase_2/results/returns_d_bound.json"
POWER = {"WS-06": "research/reviews/ws_06/results/power_check.json", "WS-02": "research/workstreams/ws_02/results/power.json",
         "WS-18": "research/workstreams/ws_18/results/power.json"}
WORKSTREAMS = ("ws_06", "ws_02", "ws_18")
KEPT = ("## Open points for the lead", "## Known limits that stand", "## For the lead")
OWN = ("research/reviews/closing_report", "tests/research/test_closing_review.py", "research/HANDOFF.md", "research/LOG.md", "research/CHANGELOG.md")
LEVEL, WATCH_LEVEL, SEED, DRAWS = 0.10, 0.05, 20261230, 10_000


# --- the rules, each a small function -------------------------------------------------------------------------------
def students_p(t: float, months: float) -> float:
    return float(2 * stats.t.sf(abs(t), months - 1))


def one_sided_line(months: float, level: float = WATCH_LEVEL) -> float:
    return float(stats.t.ppf(1 - level, months - 1))


def step_up(ps: dict, level: float = LEVEL) -> dict:
    """Benjamini and Hochberg's step: the tests in order of p, the largest p at or under its own line passes, and so
    does every smaller one. A rank is the place of the last test with that p."""
    ordered = sorted(ps.values())
    cut = max((p for place, p in enumerate(ordered, 1) if p <= level * place / len(ordered)), default=None)
    out = {}
    for name, p in ps.items():
        rank = bisect.bisect_right(ordered, p)
        out[name] = {"p": p, "rank": rank, "line": level * rank / len(ordered), "passes": cut is not None and p <= cut}
    return out


def on_side(mean: float, sign: int) -> bool:
    return mean * sign > 0


def on_the_list(entry: dict) -> dict:
    sign = entry["sign"]
    l7 = (not entry["promoted"] and all(on_side(entry[row], sign) for row in ("discovery", "validation", "incremental", "sp400"))
          and entry["t"] * sign >= one_sided_line(entry["months"]))
    other = l7 and all(on_side(entry[row], sign) for row in ("sp400_discovery", "sp400_validation", "sp400_incremental"))
    return {"as_l7_reads_it": l7, "the_other_reading": other}


def crosses(lowest, highest, line: float) -> bool:
    if lowest is None or highest is None:
        return True
    return lowest < line <= highest


def table_after(text: str, first_cell: str) -> list:
    lines = text.split("\n")
    for at, line in enumerate(lines):
        if line.startswith(f"| {first_cell} |"):
            rows = []
            for row in lines[at + 2:]:
                if not row.startswith("|"):
                    break
                rows.append([cell.strip() for cell in row.strip().strip("|").split("|")])
            return rows
    raise LookupError(f"no table whose first header cell is {first_cell!r}")


def count_tests(registry: dict) -> dict:
    by_file, by_entry, no_count = {}, {}, []
    for name, data in registry.items():
        later = {}
        for block, value in data.items():
            if block.startswith("counts_added") and isinstance(value, dict):
                later.update({entry: row["n_variants_tried"] for entry, row in value.items()})
        by_file[name] = 0
        for block, value in data.items():
            if block == "gates" or not isinstance(value, list):
                continue
            for entry in value:
                if not isinstance(entry, dict) or "id" not in entry or entry.get("harness_check") is True:
                    continue
                tried = entry.get("n_variants_tried")
                if isinstance(tried, bool) or not isinstance(tried, int):
                    tried = later.get(entry["id"])
                if tried is None:
                    no_count.append(entry["id"])
                    continue
                by_entry[entry["id"]] = tried
                by_file[name] += tried
    return {"total": sum(by_file.values()), "by_file": by_file, "by_entry": by_entry, "no_count": no_count}


def cut_section(text: str, heading: str) -> str:
    lines = text.split("\n")
    starts = [at for at, line in enumerate(lines) if line.startswith(heading)]
    if not starts:
        raise LookupError(f"no heading that starts {heading!r}")
    level = len(heading) - len(heading.lstrip("#"))
    end = next((at for at in range(starts[0] + 1, len(lines)) if re.match(r"#{1,%d} " % level, lines[at])), len(lines))
    return "\n".join(lines[starts[0]:end]) + ("\n" if end < len(lines) else "")


def moved_word_for_word(old: str, archive: str, kept: tuple = KEPT) -> dict:
    """The archive, after the line of three dashes that ends its own opening, against the old file less the sections kept."""
    parts = re.split(r"(?m)^(?=## )", old)
    expected = "".join(part for part in parts if not part.startswith(kept)).strip().split("\n")
    found = archive.split("\n---\n", 1)[1].strip().split("\n")
    different = next((at for at in range(max(len(expected), len(found))) if at >= len(expected) or at >= len(found) or expected[at] != found[at]), None)
    first = None if different is None else {"line": different + 1, "expected": expected[different] if different < len(expected) else None,
                                            "found": found[different] if different < len(found) else None}
    return {"word_for_word": different is None, "sections_moved": sum(1 for part in parts[1:] if not part.startswith(kept)), "first_difference": first}


def _squash(text: str) -> str:
    return " ".join(text.split())


def _at(node, path: str):
    for key in path.split("/"):
        node = node[int(key)] if isinstance(node, list) else node[key]
    return node


def held(row: dict, report: str, root: Path) -> dict:
    in_the_report = not row["report_words"] or _squash(row["report_words"]) in _squash(report)
    source = (Path(root) / row["source"]).read_text(encoding="utf-8")
    kind, _, spec = row["kind"].partition(":")
    if kind == "text":
        return {"in_the_report": in_the_report, "in_the_source": _squash(row["expect"]) in _squash(source), "found": None}
    try:
        found = format(_at(json.loads(source) if kind == "json" else yaml.safe_load(source), row["where"]), spec)
    except (KeyError, IndexError, ValueError, TypeError):
        found = "no such path"
    return {"in_the_report": in_the_report, "in_the_source": found == row["expect"], "found": found}


def site_words_held(row: dict, root: Path) -> bool:
    lines = (Path(root) / row["file"]).read_text(encoding="utf-8").split("\n")
    window = "\n".join(lines[int(row["first_line"]) - 1:int(row["last_line"])])
    return _squash(row["words"]) in _squash(re.sub(r"[\"']\s*\n\s*f?[\"']", "", window))


# --- git and the files ----------------------------------------------------------------------------------------------
def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, encoding="utf-8", check=True).stdout


def _commits(path: str) -> list:
    return git("log", "--format=%H", "--", path).split()


def _first(path: str) -> str:
    return _commits(path)[-1]


def _before(earlier: str, later: str) -> bool:
    return earlier != later and subprocess.run(["git", "merge-base", "--is-ancestor", earlier, later], cwd=REPO).returncode == 0


def _json(path: str):
    return json.loads((REPO / path).read_text(encoding="utf-8"))


def _text(path: str) -> str:
    return (REPO / path).read_text(encoding="utf-8")


def the_order() -> dict:
    rulings = git("log", "-S", "L8. In the false-discovery step", "--format=%H", "--", "research/LOG.md").split()[-1]
    rules = [rule for of in RULES_OF.values() for rule in of]
    out = {"commits": {"rulings L8 and L9": rulings, **{path: _first(path) for path in (*rules, STEP, LIST, REPORT)}}}
    out["1 rulings first"] = all(_before(rulings, _first(rule)) for rule in rules)
    made_from = {result: (_json(result)["commit"], git("rev-parse", _first(result) + "^").strip()) for result in RULES_OF}
    out["2 a rule before its result"] = (all(_before(_first(rule), _first(result)) for result, of in RULES_OF.items() for rule in of)
                                         and all(named == parent for named, parent in made_from.values()))
    hashes = {rule: (hashlib.sha256(subprocess.run(["git", "show", f"HEAD:{rule}"], cwd=REPO, capture_output=True, check=True).stdout).hexdigest(),
                     _json(result)["read"].get(rule)) for result, of in RULES_OF.items() for rule in of}
    in_the_folder = git("ls-tree", "--name-only", "HEAD", f"{PHASE_3}/results/").split()
    out["3 each step once"] = (all(len(_commits(path)) == 1 for path in (*rules, STEP, LIST)) and sorted(in_the_folder) == sorted((STEP, LIST))
                               and all(now == written for now, written in hashes.values()))
    out["3 the facts"] = {"commits of each file": {path: len(_commits(path)) for path in (*rules, STEP, LIST)}, "in the results folder": in_the_folder,
                          "a rule's hash now and as its result wrote it": hashes, "made from, and the parent of its commit": made_from}
    out["4 the step, then the list, then the report"] = _before(_first(STEP), _first(LIST)) and _before(_first(LIST), _first(REPORT))
    log, ws_18 = git("show", f"{BASE}:research/LOG.md"), git("show", f"{BASE}:research/workstreams/ws_18/LOG.md")
    out["5 the earlier rulings are on main"] = (all(words in log for words in ("> L5. The watchlist's one rule.", "> L6. The 21 entries", "> L7. In ruling L5"))
                                                and all(words in ws_18 for words in ("- F3. After these entries the search closes", "- F20. The false-discovery step is over 65 tests")))
    return out


def nothing_else_changed() -> dict:
    out = {"1 Section 6": cut_section(git("show", f"{BASE}:research/PROGRAM.md"), "## 6. ") == cut_section(git("show", "HEAD:research/PROGRAM.md"), "## 6. ")}
    changed = [line.split("\t") for line in git("diff", "--name-status", BASE, HANDED_OVER).strip().split("\n")]
    records = [(status, path) for status, path in changed
               if path.startswith(("research/registry/", "research/findings/", "research/reviews/", "research/reports/0"))
               and path != REPORT or "/results/" in path and not (status == "A" and path in (STEP, LIST))]
    out["2 no record changed"] = records == []
    out["2 the facts"] = {"files changed": len(changed), "records among them": records, "every file": [f"{status} {path}" for status, path in changed]}
    moved = moved_word_for_word(git("show", f"{BASE}:research/HANDOFF.md"), git("show", "HEAD:research/archive/closing-handoff.md"))
    out["3 moved word for word"], out["3 the facts"] = moved["word_for_word"], moved
    old, new = git("show", f"{BASE}:research/HANDOFF.md"), git("show", f"{HANDED_OVER}:research/HANDOFF.md")
    out["3 the three sections kept, same words as before"] = {heading: cut_section(old, heading) == cut_section(new, heading) for heading in KEPT}
    since = [line.split("\t")[-1] for line in git("diff", "--name-status", HANDED_OVER, "HEAD").strip().split("\n") if line]
    out["4 only the check since"] = all(path.startswith(OWN) for path in since)
    out["4 the facts"] = since
    return out


def _entries() -> dict:
    out = {}
    for workstream in WORKSTREAMS:
        for entry in yaml.safe_load(_text(f"research/registry/{workstream}.yaml"))["questions"]:
            reports = {index: _json(f"research/workstreams/{workstream}/results/{entry['id']}_{index}.json") for index in ("sp500", "sp400")}
            out[entry["id"]] = {"workstream": workstream, "tier": entry["tier"], "sign": entry["predicted_sign"], **reports}
    return out


def _input(report: dict) -> dict:
    ic = report["by_horizon"]["21"]["ic"]
    student, share = students_p(ic["t"], ic["n_dates_eff"]), ic["tier_b"]["share_of_noise_beyond_the_t"]
    return {"t": ic["t"], "months": ic["n_dates_eff"], "students_p": student, "noise_share": share, "noise_features": ic["tier_b"]["noise_features_with_a_t"],
            "p": max(student, share), "the_reports_own_p": report["fdr_input"]["p"]}


def _close(a, b, by=1e-9) -> bool:
    return a is not None and b is not None and math.isclose(a, b, rel_tol=0, abs_tol=by)


def _cells(found: list, expected: list) -> list:
    """Every cell that differs, as (row, column, the report's, this check's); a row missing on either side too."""
    out = [(row, None, None, "missing") for row in range(len(found), len(expected))] + [(row, None, "one row too many", None) for row in range(len(expected), len(found))]
    for at, (has, wants) in enumerate(zip(found, expected)):
        out += [(at + 1, column + 1, a, b) for column, (a, b) in enumerate(zip(has, wants)) if a != b] + ([(at + 1, None, len(has), len(wants))] if len(has) != len(wants) else [])
    return out


def the_two_steps(report: str) -> dict:
    out, entries = {}, _entries()
    registry = {f"{name}.yaml": yaml.safe_load(_text(f"research/registry/{name}.yaml")) for name in ("ws-00", *WORKSTREAMS)}
    count = count_tests(registry)
    with open(REPO / PHASE_3 / "ws00_tests.csv", encoding="utf-8", newline="") as handle:
        table = list(csv.DictReader(handle))
    rows_of = {entry: sum(1 for row in table if row["entry"] == entry) for entry in {row["entry"] for row in table}}
    ws00 = {entry: tried for entry, tried in count["by_entry"].items() if entry.startswith("WS00-") and tried}
    out["1 the count"] = count["total"] == 65 and count["no_count"] == [] and rows_of == ws00 and len({row["test"] for row in table}) == len(table) == 41
    out["1 the facts"] = {"count": {key: count[key] for key in ("total", "by_file", "no_count")}, "rows of the table by entry": rows_of, "WS-00's counts in the registry": ws00,
                          "with a headline": [row["test"] for row in table if row["has_a_headline"] == "yes"]}

    recorded, inputs = _json(STEP), {}
    for row in table:
        if row["has_a_headline"] != "yes":
            inputs[row["test"]] = {"p": 1.0}
            continue
        source = _json(row["file"])
        node = _at(source, row["path"])
        t, months = node.get("t", node.get("t_stat")), node.get("n_dates_eff", node.get("n_dates"))
        share = _at(source, row["noise_path"]) if row["noise_path"] else None
        inputs[row["test"]] = {"t": t, "months": months, "students_p": students_p(t, months), "noise_share": share, "p": max(students_p(t, months), share or 0.0)}
    inputs.update({entry: _input(both["sp500"]) for entry, both in entries.items()})
    disagree = [name for name, row in inputs.items() if not _close(row["p"], recorded["inputs"][name]["p"]) or ("the_reports_own_p" in row and not _close(row["p"], row["the_reports_own_p"]))]
    out["2 each p"] = disagree == [] and set(inputs) == set(recorded["inputs"]) and len(inputs) == 65
    out["2 the facts"] = {"p's that disagree": disagree, "noise features behind each share": sorted({row["noise_features"] for row in inputs.values() if "noise_features" in row}),
                          "inputs": {name: {key: value for key, value in row.items() if key != "the_reports_own_p"} for name, row in inputs.items() if row["p"] < 1.0}}

    ps = {name: row["p"] for name, row in inputs.items()}
    readings = {"as_recorded": step_up(ps), "ws00_at_0": step_up({name: 0.0 if name.startswith("WS00-") else p for name, p in ps.items()})}
    against_the_file = [(reading, name) for reading, rows in readings.items() for name, row in rows.items()
                        if (row["rank"], row["passes"]) != (recorded["readings"][reading][name]["rank"], recorded["readings"][reading][name]["passes"])
                        or not _close(row["line"], recorded["readings"][reading][name]["line"], 1e-12)]
    shown = sorted((name for name in ps if ps[name] < 1.0), key=lambda name: ps[name])
    expected = [[name, f"{readings['as_recorded'][name]['p']:.4f}", str(readings["as_recorded"][name]["rank"]), f"{readings['as_recorded'][name]['line']:.4f}",
                 "yes" if readings["as_recorded"][name]["passes"] else "no", f"{readings['ws00_at_0'][name]['p']:.4f}", str(readings["ws00_at_0"][name]["rank"]),
                 f"{readings['ws00_at_0'][name]['line']:.4f}", ("yes, set to 0" if name.startswith("WS00-") else "yes") if readings["ws00_at_0"][name]["passes"] else "no"] for name in shown]
    cells = _cells(table_after(report, "Test"), expected)
    passing = {reading: [name for name, row in rows.items() if row["passes"]] for reading, rows in readings.items()}
    of_the_24 = {reading: [name for name in names if name in entries] for reading, names in passing.items()}
    the_rest = {reading: sorted({(rows[name]["rank"], round(rows[name]["line"], 4)) for name in ps if ps[name] == 1.0}) for reading, rows in readings.items()}
    out["3 the step"] = against_the_file == [] and cells == [] and of_the_24 == {"as_recorded": [], "ws00_at_0": []} and passing["as_recorded"] == []
    out["3 the facts"] = {"against false_discovery.json": against_the_file, "cells of the report's table that differ": cells, "rows of the table": len(expected),
                          "passing, as recorded": passing["as_recorded"], "passing with WS-00's at 0": len(passing["ws00_at_0"]), "of the 24": of_the_24,
                          "rank and line of the tests at a p of 1": the_rest, "a lone entry needs a p of": LEVEL / 65}

    draw, passed_in = random.Random(SEED), 0
    for _ in range(DRAWS):
        drawn = {name: (0.0 if draw.random() < 0.3 else draw.random()) if name.startswith("WS00-") else p for name, p in ps.items()}
        passed_in += any(row["passes"] for name, row in step_up(drawn).items() if name in entries)
    at_1 = [name for name, row in step_up({name: 1.0 if name.startswith("WS00-") else p for name, p in ps.items()}).items() if row["passes"]]
    out["4 any reading (beside it)"] = {"draws": DRAWS, "seed": SEED, "draws in which any of the 24 passes": passed_in, "passing with all 41 at 1": at_1}

    step, places, watch = readings["as_recorded"], {}, _json(LIST)
    for name, both in entries.items():
        split, ic, other = both["sp500"]["by_horizon"]["21"]["by_split"], both["sp500"]["by_horizon"]["21"]["ic"], both["sp400"]["by_horizon"]["21"]
        row = {"sign": both["sign"], "promoted": bool(both["sp500"]["verdict_at_the_registered_tier"]["clears_both"]) and step[name]["passes"],
               "discovery": split["discovery"]["mean"], "validation": split["validation"]["mean"], "incremental": both["sp500"]["by_horizon"]["21"]["incremental"]["ic"]["mean"],
               "sp400": other["ic"]["mean"], "t": ic["t"], "months": ic["n_dates_eff"], "sp400_discovery": other["by_split"]["discovery"]["mean"],
               "sp400_validation": other["by_split"]["validation"]["mean"], "sp400_incremental": other["incremental"]["ic"]["mean"]}
        places[name] = {**row, "line": one_sided_line(row["months"]), **on_the_list(row)}
    lists = {reading: [name for name, row in places.items() if row[reading]] for reading in ("as_l7_reads_it", "the_other_reading")}

    def word(holds: bool) -> str:
        return "yes" if holds else "no"

    def place(on: bool) -> str:
        return "**on**" if on else "not on"

    expected = [[name, *(f"{word(on_side(row[key], row['sign']))} ({row[key]:+.4f})" for key in ("discovery", "validation", "incremental", "sp400")),
                 f"{word(row['t'] * row['sign'] >= row['line'])} ({row['t']:+.2f}; line {row['line']:.2f})",
                 " / ".join(f"{row[key]:+.4f}" for key in ("sp400_discovery", "sp400_validation", "sp400_incremental")),
                 f"{place(row['as_l7_reads_it'])}; {place(row['the_other_reading'])}"] for name, row in places.items()]
    cells = _cells(table_after(report, "Entry | Discovery"), expected)
    out["5 the watchlist"] = (cells == [] and lists["as_l7_reads_it"] == watch["on_the_list"]["ruling_l5_as_l7_reads_it"]
                              and lists["the_other_reading"] == watch["on_the_list"]["the_other_reading"] and not any(row["promoted"] for row in places.values()))
    out["5 the facts"] = {"on the list": lists, "in watchlist.json": watch["on_the_list"], "cells of the report's table that differ": cells, "rows of the table": len(expected),
                          "the entries the choice changes": {name: {key: places[name][key] for key in ("sp400_discovery", "sp400_validation", "sp400_incremental")}
                                                             for name in lists["as_l7_reads_it"] if name not in lists["the_other_reading"]},
                          "by the signs alone, of the 24": {"every S&P 500 sign and the S&P 400's headline": sum(all(on_side(row[key], row["sign"]) for key in ("discovery", "validation", "incremental", "sp400")) for row in places.values()),
                                                            "the three more of the other reading as well": sum(all(on_side(row[key], row["sign"]) for key in ("discovery", "validation", "incremental", "sp400", "sp400_discovery", "sp400_validation", "sp400_incremental")) for row in places.values())}}

    bound, ranges = _json(BOUND)["indexes"]["sp500"]["entries"], []
    for name, row in places.items():
        if name not in bound:
            continue
        low, high = bound[name]["headline_21"]["t_lowest"], bound[name]["headline_21"]["t_highest"]
        if crosses(low, high, row["line"]):
            ranges.append([name, f"{row['t']:+.2f}", f"{row['line']:.2f}", "any" if math.isinf(low) and math.isinf(high) else f"{low:+.2f} to {high:+.2f}"])
    cells = _cells(table_after(report, "Entry | Its t in the S&P 500"), ranges)
    out["6 the ranges"] = cells == [] and [row[0] for row in ranges] == watch["ranges_that_cross_the_line"]
    out["6 the facts"] = {"the ranges that cross": ranges, "cells of the report's table that differ": cells, "entries of the 24 that are not in the bound": [name for name in places if name not in bound]}

    try:
        chances = {}
        for workstream, path in POWER.items():
            for name, row in _json(path)["each"].items():
                by_size = row["formula"] if "formula" in row else row["sp500"]["by_formula"]
                chances.setdefault((workstream, row["tier"]), []).append([float(by_size[size][row["tier"]] if isinstance(by_size[size], dict) else by_size[size])
                                                                          for size in ("0.01", "0.02", "0.03", "0.05")])

        def pair(values: list) -> str:
            low, high = (f"{100 * value:.1f}%" if round(100 * value, 1) <= 99.9 else "over 99.9%" for value in (min(values), max(values)))
            return low if len(values) == 1 else f"{low} to {high}"

        expected = [[workstream, tier, str(len(rows)), *(pair([row[at] for row in rows]) for at in range(4))] for (workstream, tier), rows in sorted(chances.items(), key=lambda item: (list(POWER).index(item[0][0]), item[0][1]))]
        cells = _cells(table_after(report, "Workstream"), expected)
        out["7 the chances"], out["7 the facts"] = cells == [], {"cells of the report's table that differ": cells, "as this check has them": expected}
    except (KeyError, TypeError, ValueError) as problem:
        out["7 the chances"], out["7 the facts"] = False, f"the power files could not be read as written here: {problem!r}"

    longer = []
    for name, both in entries.items():
        for index in ("sp500", "sp400"):
            for hold in ("63", "126"):
                bars = both[index]["by_horizon"][hold]["ic"]["non_overlapping"]["both_bars"]
                longer.append({"entry": name, "index": index, "hold": int(hold), "t": round(bars["t"], 2), "bars": [round(bars["students_bar"], 2), round(bars["noise_bar"], 2)],
                               "clears_both": bool(bars["clears_both"]), "side": "predicted" if on_side(bars["t"], both["sign"]) else "not predicted"})
    cleared = [row for row in longer if row["clears_both"]]
    out["8 the longer holds (beside it)"] = {"verdicts": len(longer), "clear both bars": len(cleared), "on the predicted side": sum(row["side"] == "predicted" for row in cleared),
                                             "which": cleared, "what luck alone gives at 5%": round(0.05 * len(longer), 1)}
    return out


def figures_and_quotations(report: str) -> dict:
    with open(HERE / "held.csv", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    results = {row["id"]: held(row, report, REPO) for row in rows}
    fails = {key: value for key, value in results.items() if not (value["in_the_report"] and value["in_the_source"])}
    with open(HERE / "site_words.csv", encoding="utf-8", newline="") as handle:
        places = list(csv.DictReader(handle))
    not_there = [row["id"] for row in places if not site_words_held(row, REPO)]
    return {"1 held": fails == {}, "1 the facts": {"rows": len(rows), "marked as differing from the source": sorted(row["id"] for row in rows if row["differs"]), "not held": fails},
            "2 the site's words": not_there == [], "2 the facts": {"rows": len(places), "not at their lines": not_there}}


def main() -> int:
    report = _text(REPORT)
    result = {"what_it_is": __doc__, "commit": git("rev-parse", "HEAD").strip(), "the_working_copy_was_clean": git("status", "--porcelain").strip() == "",
              "A the order of the commits": the_order(), "B nothing else changed": nothing_else_changed(), "C the two steps": the_two_steps(report),
              "D figures and quotations": figures_and_quotations(report)}
    rules = {f"{part[0]} {rule}": holds for part, body in result.items() if isinstance(body, dict) for rule, holds in body.items() if isinstance(holds, bool)}
    result["rules"], result["rules_that_do_not_hold"] = rules, [rule for rule, holds in rules.items() if not holds]
    from research.lab import results
    results.write_new(RESULT, result)
    print(f"{sum(rules.values())} of {len(rules)} rules hold. Not holding: {result['rules_that_do_not_hold'] or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
