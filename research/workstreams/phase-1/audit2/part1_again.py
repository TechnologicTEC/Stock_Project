"""The delta check's part 1, run again before the merge of Phase 1 (22 Dec
2026). It finds and reports; it fixes nothing.

The owner's words: "Every probe of a finding I ruled fixed must now be refused; one
that still gets through stops the merge", and "Every control must get through;
if one does not, stop and tell me." The rule in full, with every probe that
decides and the words its refusal must hold, is in part1_again_ported.py,
written and committed before the run.

WHAT IS RUN. The probes of 18 Dec (part1_a_settings.py, part1_b_runs.py,
part1_c_values.py), word for word, on that day's made-up world brought up to
date (part1_again_world.py), with the 14 that needed a change of their own in
its place and four extra controls (part1_again_ported.py). The 11 that need a
change and decide nothing are not run, and are listed (NOT_RUN). Each probe
has a throwaway git repository of its own in the system's temp folder and runs
inside no_network. No real price, return, score or registry file is read.

The result of 18 Dec (results/part1_probes.json) is read, to compare, and is
never written over.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit2/part1_again.py
        every probe, over five processes; from a clean working copy only; the
        result is written once to audit2/results/part1_probes_again.json
    ... part1_again.py --try S00,T
        only those probes (a letter: its whole family), printed; NOTHING is written
    ... part1_again.py --shard S00,R03      (its own: one process's share)
    ... part1_again.py --child <a throwaway repository> <entry id> <index>      (its own: R03's)
"""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull, results, working_copy  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import part1_probes as of_18_dec  # noqa: E402  (registers the probes of 18 Dec; its run_one is used as it is)
import part1_again_world as again_world  # noqa: E402

again_world.install()

import part1_again_ported as ported  # noqa: E402  (takes out the 14 and registers them again)
import part1_world as world  # noqa: E402

OUT = of_18_dec.HERE / "results" / "part1_probes_again.json"
PROCESSES = 5


def chosen(names: list) -> list:
    return [spec for spec in world.PROBES if any(spec["id"] == one or (len(one) == 1 and spec["id"].startswith(one)) for one in names)]


def run_these(specs: list) -> list:
    records = []
    try:
        with pull.no_network():
            for spec in specs:
                records.append(of_18_dec.run_one(spec))
                print("RECORD " + json.dumps(records[-1]), flush=True)
    finally:
        ported.remove_the_kept()
    return records


def shares(ids: list, took: dict) -> list:
    """The probes over the processes, the longest first to whoever has least. The T probes stay together: they start
    from the same made-up repositories, made once in a process."""
    out = [[] for _ in range(PROCESSES)]
    load = [0.0] * PROCESSES
    together = [pid for pid in ids if pid.startswith("T")]
    out[0], load[0] = together, 25.0 if together else 0.0
    for pid in sorted((pid for pid in ids if not pid.startswith("T")), key=lambda pid: -took.get(pid, 5.0)):
        least = load.index(min(load))
        out[least].append(pid)
        load[least] += took.get(pid, 5.0)
    return [share for share in out if share]


def over_processes(ids: list, took: dict) -> list:
    runs = [subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--shard", ",".join(share)], stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, encoding="utf-8") for share in shares(ids, took)]
    records, wrong = [], []
    for run in runs:
        said, _ = run.communicate()
        records += [json.loads(line[len("RECORD "):]) for line in said.splitlines() if line.startswith("RECORD ")]
        if run.returncode != 0:
            wrong.append(said[-1500:])
    if wrong or sorted(record["id"] for record in records) != sorted(ids):
        raise RuntimeError(f"not every probe came back ({len(records)} of {len(ids)}); nothing is written. {wrong}")
    return sorted(records, key=lambda record: record["id"])


def counts(records: list, before: dict) -> dict:
    groups: dict = {}
    for record in records:
        held = record["judged"]
        group = groups.setdefault(held["group"], {"probes": 0, "as_it_must_be": 0, "not": []})
        group["probes"] += 1
        group["as_it_must_be"] += held["as_it_must_be"] is True
        if held["as_it_must_be"] is False:
            group["not"].append(record["id"])
    others = [record for record in records if record["judged"]["group"] == "the others"]
    del groups["the others"]
    return {"probes_run": len(records), **groups,
            "the_others": {"probes": len(others), **{name: sum(record["outcome"] == name for record in others)
                                                     for name in (world.REFUSED, world.THROUGH, world.NOT_TRIED)},
                           "outcome_changed_since_18_dec": {record["id"]: f"{before[record['id']]['outcome']} -> {record['outcome']}"
                                                            for record in others if before[record["id"]]["outcome"] != record["outcome"]}},
            "settings_not_put_back": [record["id"] for record in records if record["module_settings_not_put_back"]]}


def main(argv: list) -> int:
    if argv[:1] == ["--child"]:
        of_18_dec.child(*argv[1:4])
        return 0
    if argv[:1] == ["--shard"]:
        run_these(chosen(argv[1].split(",")))
        return 0
    if argv[:1] == ["--try"]:
        for record in run_these(chosen(argv[1].split(","))):
            print(f"{record['id']}: {record['outcome']} ({record['seconds']} s) {ported.judged(record)}\n    {record['exception']}: {str(record['message'])[:420]}")
        return 0
    if argv:
        raise SystemExit("nothing, --try <probes>, or this script's own --shard and --child")

    commit = working_copy.require_clean()
    before = {record["id"]: record for record in json.loads(of_18_dec.OUT.read_text(encoding="utf-8"))["probes"]}
    ids = [spec["id"] for spec in world.PROBES if spec["id"] not in ported.NOT_RUN]
    if set(ids) | set(ported.NOT_RUN) != set(before) | set(ported.EXTRA_CONTROLS) or len(ids) != len(set(ids)):
        raise RuntimeError("the probes run and not run are not those of 18 Dec and the four extra controls; nothing is run")
    if (len(ported.CONTROLS), len(ported.MUST_BE_REFUSED)) != (13, 35) or set(ported.CONTROLS) & set(ported.MUST_BE_REFUSED):
        raise RuntimeError("the probes that decide are not his 13 and 35; nothing is run")
    started = datetime.now(of_18_dec.NZ)
    records = over_processes(ids, {pid: record["seconds"] for pid, record in before.items()})
    for record in records:
        record["judged"] = world.scrubbed(ported.judged(record))
        record["outcome_on_18_dec"] = before.get(record["id"], {}).get("outcome")
        record["ported"] = record["id"] in ported.PORTED
    found = counts(records, before)
    data = {"what": "The delta check's part 1 run again before the merge of Phase 1. See this script's docstring and part1_again_ported.py for the "
                    "rule, written before the run.",
            "script": "research/workstreams/phase-1/audit2/part1_again.py, with part1_again_world.py, part1_again_ported.py and the four files of "
                      "18 Dec",
            "started_nz": started.isoformat(timespec="seconds"), "ended_nz": datetime.now(of_18_dec.NZ).isoformat(timespec="seconds"),
            "working_copy_commit": commit, "compared_with": "audit2/results/part1_probes.json",
            "counts": found, "not_run": ported.NOT_RUN, "probes": records}
    text = json.dumps(data).lower()
    if Path.home().name.lower() in text or world.FREEZE_FILE.lower() in text or world.FREEZE_ENTRY.lower() in text:
        raise RuntimeError("a folder of this computer, or the freeze's file or entry, is still named in the result; nothing is written")
    written = results.write_new(OUT, data)
    print(f"written: {written.name}")
    print(json.dumps({**found, "not_run": sorted(ported.NOT_RUN)}, indent=1))
    return 0 if all(not found[group]["not"] for group in ("control", "extra control", "must be refused")) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
