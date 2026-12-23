"""Part 1 of the delta check (18 Dec 2026): BREAK THE GUARDRAILS. Written
before it is run. It finds and reports; it fixes nothing.

The owner's words: "Acting as a careless or a clever workstream, try every way to
get a number out of the lab that the rules of 14 Dec should refuse: settings
made or changed by hand, another purpose, a freeze, a second run of an entry,
a hold that crosses a split, a feature that reads a file or the engine, a
seed outside its range or held elsewhere, an unclean working copy, a value
that is not a number, a name refused for another reason, a report recorded as
tested that is not. Use made-up registries and data in a throwaway git
repository, as the tests do, never the real registry; every probe runs inside
no_network. For each: refused (with the message), or got through (with the
exact steps)."

WHAT IT DOES. Each probe (part1_a_settings.py, part1_b_runs.py,
part1_c_values.py) is run on the made-up world of part1_world.py: a
throwaway git repository of its own in the system's temp folder, the lab
pointed at it for the length of that probe and put back after (checked), the
folder removed. Every probe runs inside research.lab.pull.no_network(), on
the scratch database. No real price, return, score or registry file is read
by a probe; nothing is written in the working copy but this script's one
result file.

WHAT A PROBE RECORDS: its id; its family, one of the owner's eleven; the rule it
tests; what the rules say of it ("yes": a rule says code refuses it; "in
words only": a rule forbids it and no code is said to refuse it; "no": the
rules allow it, a control); exactly what was tried; the outcome ("refused",
"got through" or "could not be tried"); the error's type and whole message
where it was refused; what came out where it got through. "Got through"
means the lab handed back a number, a report or a verdict, or a check named
no problem.

WHAT IS TAKEN OUT OF A MESSAGE before it is written (part1_world.scrub):
the folders of this computer (they read <throwaway>, <temp>, <working copy>,
<data root>, <main folder>, <home>), and the two names of the freeze's one
place, which no file under
research/workstreams/ may hold (they read "[the freeze's file]" and "[the
freeze's entry]").

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit2/part1_probes.py
        every probe; the result is written once to audit2/results/part1_probes.json
        (through research.lab.results.write_new, which never writes over a file)
    ... part1_probes.py --try S,P01,F03
        only those probes (a letter: its whole family), printed; NOTHING is written
    ... part1_probes.py --out part1_probes_run2.json
        every probe, the result under another name (an earlier run's file is kept)
    ... part1_probes.py --child <a throwaway repository> <entry id> <index>
        one evaluate in a process of its own: a second-run probe starts it, twice
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
import traceback
import warnings
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, ".")

from research.lab import paths, pull, results  # noqa: E402  (importing the lab puts the price-source guard in place)
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import part1_a_settings  # noqa: E402,F401  (importing a family registers its probes)
import part1_b_runs  # noqa: E402,F401
import part1_c_values  # noqa: E402,F401
import part1_world as world  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "part1_probes.json"
NZ = ZoneInfo("Pacific/Auckland")
LAB_AS_AT = "fd650ce"                            # the commit the lab's code is checked against: the delta check's first


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=HERE, capture_output=True, text=True)


def run_one(spec: dict) -> dict:
    """One probe in a throwaway repository of its own, the lab pointed at it and put back; then everything removed."""
    started = time.time()
    with warnings.catch_warnings(record=True) as caught:      # counted and kept in the record, not printed line by line
        warnings.simplefilter("always")
        try:
            repo = world.Repo()
            with world.lab_at(repo):
                got = spec["run"](repo)
        except Exception as exc:                 # noqa: BLE001  (the probe itself stopped: recorded as not tried, never as a refusal)
            got = {"tried": "the probe stopped before it could try: its own fault, below", "outcome": world.NOT_TRIED,
                   "exception": type(exc).__name__, "came_out": None,
                   "message": f"{exc} | {traceback.format_tb(exc.__traceback__)[-1].strip()}"}
    kinds = sorted({f"{warning.category.__name__}: {str(warning.message)[:160]}" for warning in caught})
    record = {"id": spec["id"], "family": spec["family"], "the_rule": spec["the_rule"], "the_rule_says_refuse": spec["the_rule_says_refuse"],
              "also": spec["also"], **got, "seconds": round(time.time() - started, 1), "module_settings_not_put_back": world.put_back(),
              "warnings_raised": {"count": len(caught), "kinds": kinds[:5]}}
    record = world.scrubbed(record)
    world.close_everything()
    return record


def child(root: str, entry: str, index: str) -> None:
    """One evaluate of one entry in THIS process, on a throwaway repository a parent process made; one line printed."""
    repo = world.Repo(at=Path(root))
    with pull.no_network(), world.lab_at(repo):
        settings = world.settings_for(repo, index, months=world.SMALL)
        got = world.evaluated("one harness.evaluate in a process of its own", world.noise(entry),
                              settings.config(settings.months_in(), purpose="new_feature"))
    print("CHILD " + json.dumps(world.scrubbed(got)))


def counts(records: list) -> dict:
    by_outcome = {name: sum(record["outcome"] == name for record in records) for name in (world.REFUSED, world.THROUGH, world.NOT_TRIED)}
    through = [record for record in records if record["outcome"] == world.THROUGH]
    return {"probes": len(records), **by_outcome,
            "got_through_by_what_the_rules_say": {says: sum(record["the_rule_says_refuse"] == says for record in through) for says in world.SAYS},
            "by_family": {family: {name: sum(record["family"] == family and record["outcome"] == name for record in records)
                                   for name in (world.REFUSED, world.THROUGH, world.NOT_TRIED)} for family in world.FAMILIES.values()}}


def main(argv: list) -> int:
    if argv[:1] == ["--child"]:
        child(*argv[1:4])
        return 0
    only = argv[1].split(",") if argv[:1] == ["--try"] else None
    out = HERE / "results" / argv[argv.index("--out") + 1] if "--out" in argv else OUT
    chosen = [spec for spec in world.PROBES
              if only is None or any(spec["id"] == one or (len(one) == 1 and spec["id"].startswith(one)) for one in only)]
    started = datetime.now(NZ)
    records = []
    with pull.no_network():
        for spec in chosen:
            records.append(run_one(spec))
            print(f"  {records[-1]['id']}: {records[-1]['outcome']} ({records[-1]['seconds']} s)", flush=True)
    found = counts(records)
    if only is not None:                         # a try: printed, nothing written
        for record in records:
            print(json.dumps(record, indent=1)[:2600])
        print(json.dumps(found))
        return 0
    data = {
        "what": "Part 1 of the delta check: break the guardrails. Each probe tried on a made-up world in a throwaway git repository, inside "
                "no_network. See this script's docstring for how to read a probe.",
        "script": "research/workstreams/phase-1/audit2/part1_probes.py, with part1_world.py, part1_a_settings.py, part1_b_runs.py and "
                  "part1_c_values.py",
        "started_nz": started.isoformat(timespec="seconds"), "ended_nz": datetime.now(NZ).isoformat(timespec="seconds"),
        "working_copy_commit": _git("rev-parse", "HEAD").stdout.strip(),
        "the_labs_code_is_as_at": {"commit": LAB_AS_AT, "research/lab, tests/research and the skill unchanged since":
                                   _git("diff", "--quiet", LAB_AS_AT, "--", ":/research/lab", ":/tests/research", ":/.claude/skills").returncode == 0},
        "the_made_up_world": {"names": len(world.NAMES), "days": [world.DAYS[0].isoformat(), world.DAYS[-1].isoformat()],
                              "months": [world.MONTHS[0].label, world.MONTHS[-1].label],
                              "the_small_world": [world.SMALL[0].label, world.SMALL[-1].label],
                              "a_note_on_the_small_world": "a probe that needs only a run, not its figures, runs on the small world: 12 validation "
                                                           "months. There a noise feature's report is often stamped suspect, because a long hold "
                                                           "has only one or two dates and a mean rank IC of 0.10 comes by chance. That is the "
                                                           "made-up world's size, not a finding; on all 33 months the same feature is not stamped "
                                                           "(S00).",
                              "noise_features": {"at_5_percent": world.SMALL_NOISE["BLOCKS"] * world.SMALL_NOISE["BLOCK"],
                                                 "tier_b": world.SMALL_NOISE["TIER_B_BLOCKS"] * world.SMALL_NOISE["BLOCK"],
                                                 "the_labs_own": {"at_5_percent": 4000, "tier_b": 20000}},
                              "how_the_lab_is_pointed_at_it": "part1_world.lab_at: harness.WORKING_COPY, registry.FOLDER, locks.REGISTRY, "
                                                              "locks.FREEZE_RECORD, harness._RUNS and research.lab.placebo's BLOCKS, BLOCK and "
                                                              "TIER_B_BLOCKS replaced for one probe and put back; the settings made by hand "
                                                              "with labs_own=True, as the tests make them"},
        "what_the_rules_say": {"yes": "a rule of the lab says it is refused, in code (the harness, a door, the registry check or a scan)",
                               "in words only": "a rule forbids it and no code is said to refuse it",
                               "no": "the rules allow it: a control, or a reading that stands"},
        "taken_out_of_every_message": "the folders of this computer and the two names of the freeze's one place (part1_world.scrub)",
        "counts": found, "probes": records}
    text = json.dumps(data)
    home = Path.home().name.lower()
    if home and home in text.lower():
        raise RuntimeError("a folder of this computer is still named in the result; nothing is written")
    if world.FREEZE_FILE.lower() in text.lower() or world.FREEZE_ENTRY.lower() in text.lower():
        raise RuntimeError("the freeze's file or entry is still named in the result; nothing is written")
    written = results.write_new(out, data)
    print(f"written: {written.name}")
    print(json.dumps({name: found[name] for name in ("probes", world.REFUSED, world.THROUGH, world.NOT_TRIED, "got_through_by_what_the_rules_say")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
