"""
THE PROGRAM'S FALSE-DISCOVERY STEP (PROGRAM.md Section 6.4; rulings F20, L6 and L8, word for word in the logs). Made
once, over 65 tests. The rule is this text, committed before the script is run. It was written on 30 Dec 2026, when
every result of the program was known, the p of each of the 24 entries among them.

THE FAMILY: every registered test of the program, the failures included. 41 of WS-00's, 13 of WS-06's, 8 of WS-02's
and 3 of WS-18's. The count is held to the registry's own (research.lab.registry.test_count): another total stops the
script. A harness check, the known nulls among them, is outside (Section 6.4).

EACH TEST'S p
  WS-06, WS-02, WS-18   `fdr_input` of the entry's S&P 500 report: the larger of the headline's two-sided Student's p
                        and the share of the 20,000 noise features at or beyond its |t|. It is worked out again from
                        the report's own t and share, and a report that does not agree with itself stops the script.
  WS-00's 41            Ruling L8: "the p its record gives, if it has an S&P 500 headline rank IC at one month with a
                        t: the larger of its Student's p and its noise share, where a noise share was recorded. Any
                        other has a p of 1". Which has one is ws00_tests.csv, one row a test with the reason,
                        committed with this text. HOW "HEADLINE" IS READ THERE: what the test was registered to
                        measure is itself the mean rank IC of a score with the return that follows. A difference
                        between two rank ICs is not one, nor is what is left of one after other factors, a return, a
                        count or a coverage. By that two of the 41 have one: WS00-F1, and WS00-H2016's finished run.

THE STEP: Benjamini and Hochberg's, at 10%. The tests are put in order of p. The line of rank k is 0.10 x k / 65. The
largest p at or under its own line passes, and so does every smaller one. Equal p's share the highest rank among them.

TWO READINGS, by ruling L8
  as_recorded           the p's above.
  ws00_at_0             the same with all 41 of WS-00's at a p of 0. No smaller p can be had, and a smaller p for one
                        test never takes a pass from another. So where the two readings give one answer for an entry,
                        every other way of reading WS-00's 41 gives it too.
If the two give another answer for any entry of WS-06, WS-02 or WS-18, the result says so, the script ends with an
error, and the work stops.

WHAT IT DOES NOT GIVE. The step stands beside a tier's bars and does not replace them (Section 6.4). An entry that
passes it and has not cleared its bars is not promoted.

NO ENTRY IS RUN AND NO RETURN IS READ: only reports already committed. The script refuses to run while this text, the
table or a report it reads has an uncommitted change, and it writes its result once.

    (from the working copy's top) python -m research.workstreams.phase_3.false_discovery
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
REGISTRY = REPO / "research" / "registry"
TABLE = HERE / "ws00_tests.csv"
RESULT = HERE / "results" / "false_discovery.json"
FILES = ("ws_06.yaml", "ws_02.yaml", "ws_18.yaml")
TESTS, LEVEL = 65, 0.10
SAME = 1e-12


def benjamini_hochberg(ps: dict, level: float = LEVEL) -> dict:
    """{name: {"p", "rank", "line", "passes"}}, in the order given."""
    for name, p in ps.items():
        if not isinstance(p, (int, float)) or isinstance(p, bool) or not 0.0 <= p <= 1.0:
            raise ValueError(f"{name}: {p!r} is not a p")
    ranks = {name: sum(other <= p for other in ps.values()) for name, p in ps.items()}
    lines = {name: level * rank / len(ps) for name, rank in ranks.items()}
    largest = max((p for name, p in ps.items() if p <= lines[name]), default=-1.0)
    return {name: {"p": p, "rank": ranks[name], "line": lines[name], "passes": p <= largest} for name, p in ps.items()}


def ws00_rows() -> list[dict]:
    with open(TABLE, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _at(data, path: str):
    for key in path.split("/"):
        data = data[key]
    return data


def ws00_p(row: dict, root=REPO) -> dict:
    """The p of one of WS-00's tests by ruling L8, with what it was made from."""
    from research.lab import stats

    if row["has_a_headline"] != "yes":
        return {"p": 1.0, "why": row["why"]}
    data = json.loads((Path(root) / row["file"]).read_text(encoding="utf-8"))
    ic = _at(data, row["path"])
    t = ic["t"] if "t" in ic else ic["t_stat"]
    months = ic.get("n_dates_eff", ic.get("n_dates"))        # at one month the holds do not overlap: the two are the same number
    students = stats.students_p(t, months - 1)
    share = _at(data, row["noise_path"]) if row["noise_path"] else None
    return {"p": students if share is None else max(students, share), "students_p": students, "noise_share": share, "t": t, "months": months,
            "mean_ic": ic["mean"] if "mean" in ic else ic["mean_ic"], "file": row["file"], "path": row["path"], "why": row["why"]}


def entries() -> dict:
    """{id: its predicted sign, its tier and its two reports}, for WS-06, WS-02 and WS-18, from the registry."""
    from research.lab import registry

    out = {}
    for name in FILES:
        data, problem = registry._read(REGISTRY / name)
        if problem:
            raise ValueError(f"{name}: {problem}")
        for _, _, entry in registry.entries(data):
            by_index = {path.rsplit("_", 1)[1].removesuffix(".json"): path for path in registry._report_paths(entry)}
            out[entry["id"]] = {"predicted_sign": entry["predicted_sign"], "tier": entry["tier"], "sp500": by_index["sp500"], "sp400": by_index["sp400"]}
    return out


def entry_p(name: str, report: dict) -> dict:
    """An entry's p, from its S&P 500 report; refused where the report is another's or does not agree with itself."""
    from research.lab import stats

    found, ic = report["fdr_input"], report["by_horizon"]["21"]["ic"]
    if report["universe"] != "sp500":
        raise ValueError(f"{name}: the step reads the S&P 500's report, and this one is {report['universe']}'s")
    if report["registered"]["id"] != name:
        raise ValueError(f"{name}: the report is of {report['registered']['id']}")
    if report["registered"]["harness_check"] or found["outside_the_family"]:
        raise ValueError(f"{name}: a harness check is outside the family")
    if report["stamp"]:
        raise ValueError(f"{name}: the report is stamped {report['stamp']!r}")
    if found["t"] != ic["t"]:
        raise ValueError(f"{name}: the step's t {found['t']} is not the headline's {ic['t']}")
    students, share = stats.students_p(ic["t"], ic["n_dates_eff"] - 1), found["share_of_noise_at_or_beyond_the_t"]
    if abs(found["p"] - max(students, share)) > SAME:
        raise ValueError(f"{name}: its p {found['p']} is not the larger of {students} and {share}")
    return {"p": found["p"], "students_p": students, "noise_share": share, "t": ic["t"], "months": ic["n_dates_eff"], "mean_ic": ic["mean"]}


def two_readings(ws00: dict, others: dict) -> dict:
    return {"as_recorded": benjamini_hochberg({**ws00, **others}), "ws00_at_0": benjamini_hochberg({**dict.fromkeys(ws00, 0.0), **others})}


def parted_on(readings: dict, names) -> list[str]:
    """The entries that pass in one reading and not in the other."""
    return [name for name in names if readings["as_recorded"][name]["passes"] != readings["ws00_at_0"][name]["passes"]]


def lone_entry(tests: int, months: int, level: float = LEVEL) -> dict:
    """What an entry that stands alone needs: its p, and the |t| that p is at so many months."""
    from research.lab import stats

    return {"p": level / tests, "months": months, "t": stats.students_t_bar(months - 1, alpha=level / tests)}


def held(paths) -> dict:
    """{path: the file's hash}; an error where git does not show one committed and unchanged. Line ends are read as git stores them."""
    from research.lab import registry

    out = {}
    for path in paths:
        why = registry.not_committed(REPO / path)
        if why:
            raise SystemExit(f"{path}: {why}. The rule and what it reads are committed before the step is made.")
        out[path] = hashlib.sha256((REPO / path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    return out


def build() -> dict:
    from research.lab import registry

    counted = registry.test_count(sorted(REGISTRY.glob("*.yaml")))
    rows, others = ws00_rows(), entries()
    if not counted["total"] == TESTS == len(rows) + len(others) or counted["by_file"]["ws-00.yaml"] != len(rows):
        raise SystemExit(f"the registry counts {counted['total']} tests ({counted['by_file']}); the step has {len(rows)} and {len(others)}, and {TESTS} are asked for")
    ours = [path.relative_to(REPO).as_posix() for path in (Path(__file__).resolve(), TABLE)]
    read = held([*ours, *(row["file"] for row in rows if row["file"]), *(one["sp500"] for one in others.values())])
    ws00 = {row["test"]: ws00_p(row) for row in rows}
    theirs = {name: entry_p(name, json.loads((REPO / one["sp500"]).read_text(encoding="utf-8"))) for name, one in others.items()}
    for name, one in theirs.items():
        one.update(file=others[name]["sp500"], tier=others[name]["tier"])
    readings = two_readings({name: one["p"] for name, one in ws00.items()}, {name: one["p"] for name, one in theirs.items()})
    parted = parted_on(readings, theirs)
    return {"what_it_is": __doc__, "commit": registry._git(REPO, "rev-parse", "HEAD")[1].strip(), "tests": TESTS, "level": LEVEL, "counted_by_the_registry": counted["by_file"],
            "inputs": {**ws00, **theirs}, "readings": readings,
            "passes": {reading: [name for name, one in found.items() if one["passes"]] for reading, found in readings.items()},
            "entries_that_pass": {reading: [name for name in theirs if found[name]["passes"]] for reading, found in readings.items()},
            "the_two_readings_part_on": parted, "the_work_stops": bool(parted), "a_lone_entry_needs": lone_entry(TESTS, 101), "read": read}


def main() -> None:
    from research.lab import results
    from research.lab.pull import no_network

    with no_network():
        found = build()
    results.write_new(RESULT, found)
    for reading, names in found["entries_that_pass"].items():
        print(f"{reading}: {len(found['passes'][reading])} of {TESTS} pass; of the 24 entries: {names or 'none'}")
    if found["the_work_stops"]:
        sys.exit(f"STOP (ruling L8): the two readings give another answer for {found['the_two_readings_part_on']}")
    print("the two readings give the same answer for every one of the 24")


if __name__ == "__main__":
    main()
