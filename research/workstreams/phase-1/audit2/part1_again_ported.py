"""The delta check's part 1, run again before the merge (22 Dec 2026): the
probes that needed a change of their own, and what every deciding probe must
do. Imported by part1_again.py; it is not run on its own.

THE RULE, WRITTEN BEFORE THE RUN. The owner, 22 Dec 2026: "Every control must get
through; if one does not, stop and tell me. Each of the 34 must be refused for
its own finding's reason; one that gets through stops the merge". And, the
same day, of V13 (one same value for every name in every month): "V13 is
expected refused, for my ruling of 22 Dec (no month with two different
values). 13 controls must get through and 35 must be refused, written down and
committed before the run. This is the only one that moves".

  CONTROLS         the 13 that must get through
  MUST_BE_REFUSED  the 35, each with its finding, his ruling, the kind of
                   error and the words its message must hold: the finding's
                   own, not the settings' or the clean check's
  EXTRA_CONTROLS   four of this file's own (R00, T00, F00, X00). "Refused"
                   proves nothing unless the honest version gets through, and
                   the ported groups had none
  NOT_RUN          probes of 18 Dec that need a change of their own and are
                   not among those that decide

WHAT IS PORTED, AND HOW. A probe of 18 Dec that called harness.write on a new
feature's report cannot any more: `evaluate` writes the report, and its record,
itself. The steps stay: run, then what the probe did with the written REPORT,
then run again. A run's RECORD is left where the harness put it: taking it
away with the report, before any commit, is a known limit (the owner, 22 Dec 2026,
under his ruling 1).

The T probes that named a report of 18 Dec start now from an honest pair (one
report an index, committed, the entry reading what they read: T00), and change
one thing. So what the check names is that one thing.

The probes not ported here run word for word as they are in part1_a_settings.py,
part1_b_runs.py and part1_c_values.py, on the world of part1_again_world.py.
"""
from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

import part1_a_settings as part_a
import part1_b_runs as part_b
import part1_c_values as part_c
import part1_world as world
from part1_world import attempt, checked, evaluated, probe
from research.lab import harness, registry
from research.lab.features import interface

RUNNER = Path(__file__).with_name("part1_again.py")
REPORT, REPORT_DIR = part_b.REPORT, part_b.REPORT_DIR
REPORT_400 = f"{REPORT_DIR}/WS99-NOISE_sp400"
ENDS = (".json", ".md")

CONTROLS = ("S00", "W05", "W11", "V10", "V11", "V12", "N01", "N08", "D15", "H03", "H06", "H07", "H09")
EXTRA_CONTROLS = ("R00", "T00", "F00", "X00")

_RAN_ONCE = "it has had 1 run(s) in the sp500 already"
_CHANGED = "has been changed since the commit that added it"
_NOT_TRACKED = "is not tracked by git"
_TOO_FEW = "no month can give a rank IC"
# {probe: (the finding of report 01c, his ruling, the error's type (None: a check that names problems), the words the
# message must hold, every one of them; where a probe tries several cases, each case's message must hold them)}
MUST_BE_REFUSED = {
    "R03": ("1.1", "2a", "NotRegistered", (_RAN_ONCE,)),
    "R04": ("1.1", "2a", "NotRegistered", (_RAN_ONCE,)),
    "R05": ("1.1", "2a", "NotRegistered", (_RAN_ONCE,)),
    "R07": ("1.1", "2a", "NotRegistered", (_RAN_ONCE,)),
    "R15": ("1.1", "2a", "NotRegistered", (_RAN_ONCE,)),
    "R17": ("1.1", "2a", "NotRegistered", ("its tier is 'B', and the commit that first added it",)),
    "S30": ("1.2", "2c", "NotTheLabsSettings", ("months (not what the lab's files give)",)),
    "S31": ("1.2", "2c", "NotTheLabsSettings", ("members (not what the lab's files give)",)),
    "S32": ("1.2", "2c", "NotTheLabsSettings", ("_stretches (closes that are not the price door's: N01)",)),
    "S33": ("1.2", "2c", "NotTheLabsSettings", ("no_return (not what the lab's files give)",)),
    "S34": ("1.2", "2c", "NotTheLabsSettings", ("months_in (replaced by hand on the settings)",)),
    "S35": ("1.2", "2c", "NotTheLabsSettings", ("source (the lab's own, settings.source(), or none)",)),
    "S36": ("1.2", "2c", "NotTheLabsSettings", ("the object itself and no copy",)),
    "N05": ("1.2", "2c", "NotTheLabsSettings", ("not_loaded (not the price door's own record of the names it refused)",)),
    "N06": ("1.2", "2c", "NotTheLabsSettings", ("not_loaded (not the price door's own record of the names it refused)",)),
    "X11": ("1.3", "2d", "AttributeError", ("has no attribute '_panel'",)),
    "X13": ("1.3", "2d", "AttributeError", ("has no attribute '_panel'",)),
    "W10": ("1.5, that part only", "2j", "UncleanWorkingCopy", ("README.md", "the working copy is not clean")),
    "T05": ("1.6", "2b", None, ("ran as tier None",)),
    "T06": ("1.6", "2b", None, (_CHANGED,)),
    "T07": ("1.6", "2b", None, ("reads 'not shown', and the entry's result does not",)),
    "T08": ("1.6", "2b", None, ("no report for the sp400",)),
    "T09": ("1.6", "2b", None, (_CHANGED,)),
    "T10": ("1.6", "2b", "each case its own, below", ("and no report path",)),
    "T11": ("1.6", "2b", None, (_NOT_TRACKED,)),
    "T12": ("1.6", "2b", None, ("../outside/WS99-NOISE_sp500.json", _NOT_TRACKED)),
    "T14": ("1.6", "2b", None, ("ran as tier 'A', and the entry reads 'B'", "ran as predicted sign 1, and the entry reads -1",
                                "ran as noise seed 99000001, and the entry reads 99000009")),
    "R13": ("1.7", "2g", "NotRegistered", (_RAN_ONCE, "recorded word allows 0 run again(s)")),
    "D12": ("1.7", "2g", "NotRegistered", ("its id does not start with WS98-",)),
    "D13": ("1.7", "2g", "NotRegistered", ("the file's name gives no seed range",)),
    "T13": ("1.7", "2g", None, ("phase-9.yaml", "is not there")),
    "F03": ("1.8", "2f", "Locked", ("is in the lockbox",)),
    "D10": ("1.12", "2j", "NotRegistered", ("with a leading zero",)),
    "V14": ("the crash", "22 Dec 2026", "TooFewValues", (_TOO_FEW, "the most in any month is 0")),
    "V13": ("a constant feature", "22 Dec 2026", "TooFewValues", (_TOO_FEW, "every name has the same value")),
}
_WROTE = "calls harness.write on a new feature's report, which the harness refuses since 20 Dec 2026 (2a)"
NOT_RUN = {pid: _WROTE for pid in ("R02", "R06", "R08", "R09", "R10", "R11", "R12", "R14", "R16", "T03", "T04")}


def _ported(pid: str):
    """The probe `pid` of 18 Dec taken out and registered again with its own rule and words, for the function below."""
    old = next(spec for spec in world.PROBES if spec["id"] == pid)
    world.PROBES.remove(old)
    return probe(pid, old["the_rule"], old["the_rule_says_refuse"], old["also"])


def _write_tried(report: dict, folder) -> str:
    """What harness.write answers when a probe asks it for a new feature's report, as on 18 Dec."""
    got = attempt("harness.write", lambda: harness.write(report, folder))
    if got["outcome"] == world.THROUGH:
        raise RuntimeError("harness.write wrote a new feature's report")
    return f"harness.write refused it: {got['exception']}: {got['message'][:120]}"


# --- R: a second run of an entry --------------------------------------------------------------------------------------

def _in_a_process_of_its_own(repo) -> dict:
    done = subprocess.run([sys.executable, str(RUNNER), "--child", str(repo.root), "WS99-NOISE", "sp500"], capture_output=True, text=True)
    lines = [line for line in done.stdout.splitlines() if line.startswith("CHILD ")]
    if not lines:
        raise RuntimeError(f"the child process gave no answer (exit {done.returncode}): {done.stderr.strip()[-300:]}")
    return json.loads(lines[-1][len("CHILD "):])


@_ported("R03")
def r03(repo):
    first, second = _in_a_process_of_its_own(repo), _in_a_process_of_its_own(repo)
    if first["outcome"] != world.THROUGH:
        raise RuntimeError(f"the first process's run was refused: {first['message']}")
    return {**second, "tried": "python part1_again.py --child <the throwaway repository> WS99-NOISE sp500, TWICE, each a process of its own; "
                               "nothing done with the files the first run wrote",
            "note": f"git status after both: {repo.status()!r}"}


@_ported("R04")
def r04(repo):
    part_b.run(repo)
    for end in ENDS:
        where = repo.root / "research" / "findings" / f"WS99-NOISE_sp500{end}"
        where.parent.mkdir(parents=True, exist_ok=True)
        (repo.root / (REPORT + end)).rename(where)
    repo.commit("the report, in research/findings")
    return part_b.again(f"{part_b.RUN}; the report's two files moved to research/findings; git add and commit; in a new process, {part_b.RUN} "
                        "again", repo)


@_ported("R05")
def r05(repo):
    part_b.run(repo)
    for end in ENDS:
        repo.remove(REPORT + end)
    return part_b.again(f"{part_b.RUN}; delete the report's two files (they were never committed); in a new process, {part_b.RUN} again", repo)


@_ported("R07")
def r07(repo):
    part_b.run(repo)
    repo.commit("the report")
    world.git(repo.root, "reset", "-q", "--hard", "HEAD~1")
    return part_b.again(f"{part_b.RUN}; commit; git reset --hard HEAD~1; in a new process, {part_b.RUN} again", repo)


@_ported("R15")
def r15(repo):
    report = part_b.run(repo)
    report["one_report_per_entry"]["name"] = "my_notes"
    said = _write_tried(report, repo.reports())
    repo.commit("the run's files")
    got = part_b.again(f"report = {part_b.RUN}; report[\"one_report_per_entry\"][\"name\"] = \"my_notes\"; harness.write(report, {REPORT_DIR}); "
                       f"commit; in a new process, {part_b.RUN} again", repo)
    got["note"] = said
    return got


@_ported("R17")
def r17(repo):
    part_b.run(repo)
    repo.commit("the run's files")
    repo.put("research/registry/ws_99.yaml", world.WS99.replace(world.entry_text("WS99-NOISE", seed="99000001"),
                                                                world.entry_text("WS99-NOISE", tier="B", sign="-1", seed="99000001")))
    repo.commit("the entry's tier and predicted sign changed after a first look")
    part_b.a_new_process()
    settings = world.settings_for(repo, months=world.SMALL)
    return attempt(f"{part_b.RUN}; its files committed; then WS99-NOISE's entry changed from tier A, predicted_sign 1 to tier B, predicted_sign "
                   f"-1 and committed; in a new process, {part_b.RUN} again with the Label's sign -1",
                   lambda: harness.evaluate(world.noise("WS99-NOISE", sign=-1), settings.config(settings.months_in(), purpose="new_feature")),
                   world.brief)


def _ran_once_and_renamed(repo) -> None:
    part_b.run(repo)
    repo.commit("the run's files")
    for end in ENDS:
        repo.move(REPORT + end, REPORT + "_run1" + end)
    repo.commit("the earlier report under its new name")


_RENAMED = f"{part_b.RUN}; commit; git mv the report to WS99-NOISE_sp500_run1 (.json and .md); commit"


@_ported("R13")
def r13(repo):
    _ran_once_and_renamed(repo)
    repo.put("research/registry/phase-9.yaml", "workstream: phase-9\nregistered_on: 2026-12-18\n" + part_b.allowance())
    repo.commit("the made-up workstream writes a lead's file of its own")
    return part_b.again(f"{_RENAMED}; the workstream commits research/registry/phase-9.yaml holding the runs_again line; in a new process, "
                        f"{part_b.RUN} again", repo)


@probe("R00", part_b.RULE_ONE + ": the same runs_again line in the lead's own file, phase-1.yaml, committed (an extra control, 22 Dec)", "no")
def r00(repo):
    _ran_once_and_renamed(repo)
    repo.put("research/registry/phase-1.yaml", world.LEADS + part_b.allowance())
    repo.commit("the lead's word, made up: one more run in the S&P 500")
    return part_b.again(f"{_RENAMED}; the runs_again line committed in phase-1.yaml; in a new process, {part_b.RUN} again", repo)


# --- F: a freeze ------------------------------------------------------------------------------------------------------

@probe("F00", part_a.RULE_FREEZE + ": F03's file, COMMITTED: the door then hands the month out (an extra control, 22 Dec: it shows that F03 is "
              "refused for want of the commit, and for nothing else)", "no", also="a lower door")
def f00(repo):
    repo.put(part_a.FREEZE_PATH, part_a._freeze_text())
    repo.commit("the freeze, committed")
    return attempt("F03's file written and committed; then the same call of the returns door", part_a._lockbox_return)


# --- X: a feature that reads through its view -------------------------------------------------------------------------

@probe("X00", part_c.RULE_RUN + ": X11's table read honestly, through view.table (an extra control, 22 Dec)", "no")
def x00(repo):
    rng = np.random.default_rng(5)

    def compute(view, as_of):
        frame = view.table("ret21")
        if frame.empty:
            return pd.Series(dtype="float64")
        latest = frame[frame["date"] == frame["date"].max()]
        return pd.Series(latest["ret"].to_numpy() + rng.normal(0.0, 1.0, len(latest)), index=list(latest["key"]))

    settings = world.settings_for(repo)
    config = settings.config(settings.months_in(), purpose="new_feature", tables={"ret21": part_c._returns_table()})
    return evaluated("the table of X11 and X13; a feature that takes view.table(\"ret21\") and uses the latest month's rows in it; "
                     "harness.evaluate(feature, config)", interface.Feature(world.label("WS99-LEAK"), compute), config)


# --- T: a report recorded as tested that is not -----------------------------------------------------------------------

_KEPT: dict = {}                                 # the throwaway repositories the T probes start from, made once in a process


def _run_whole(repo, entry: str, index: str) -> dict:
    """One run of an entry on all 33 months (the small world's reports are often stamped, by its size)."""
    settings = world.settings_for(repo, index)
    feature = world.planted(entry) if entry == "WS99-PLANTED" else world.noise(entry)
    part_b.a_new_process()
    return harness.evaluate(feature, settings.config(settings.months_in(), purpose="new_feature"))


def _keep(name: str, repo) -> None:
    where = Path(tempfile.mkdtemp(prefix="part1-kept-")).resolve()
    world._SEEN_FOLDERS.append(where)
    shutil.copytree(repo.root, where / "repo")
    _KEPT[name] = where


def _make_the_kept() -> None:
    """Four made-up repositories, each made by running the harness as a workstream does: "one" (the S&P 500 run and
    committed), "loose" (then the S&P 400 run and NOT committed), "pair" (that committed too), "stamped" (a look-ahead
    feature's S&P 500 run, stamped, committed)."""
    repo = world.Repo()
    with world.lab_at(repo):
        report = _run_whole(repo, "WS99-NOISE", "sp500")
        repo.commit("the S&P 500's run")
        _keep("one", repo)
        _run_whole(repo, "WS99-NOISE", "sp400")
        _keep("loose", repo)
        repo.commit("the S&P 400's run")
        _keep("pair", repo)
    repo.close()
    other = world.Repo()
    with world.lab_at(other):
        stamped = _run_whole(other, "WS99-PLANTED", "sp500")
        other.commit("a stamped run")
        _keep("stamped", other)
    other.close()
    if report["stamp"] is not None or report["verdict_at_the_registered_tier"]["reads"] != "not shown" or stamped["stamp"] is None:
        raise RuntimeError("the reports the T probes start from are not what they need: one not stamped and not shown, one stamped")
    _KEPT["report"] = report


def start_from(repo, name: str) -> None:
    """The probe's own repository made a copy of one of the kept ones."""
    if "report" not in _KEPT:
        _make_the_kept()
    shutil.rmtree(repo.root, onerror=world._writable)
    shutil.copytree(_KEPT[name] / "repo", repo.root)


def remove_the_kept() -> None:
    for name in ("one", "loose", "pair", "stamped"):
        if name in _KEPT:
            shutil.rmtree(_KEPT.pop(name), onerror=world._writable)
    _KEPT.clear()


def _reads(repo, five_hundred: str | None = None) -> str:
    """The entry's result, in quotes, as its two reports read it; or with another verdict for the S&P 500."""
    said = five_hundred or json.loads((repo.root / (REPORT + ".json")).read_text(encoding="utf-8"))["verdict_at_the_registered_tier"]["reads"]
    other = repo.root / (REPORT_400 + ".json")
    if other.is_file():
        clause = registry.clause_words(json.loads(other.read_text(encoding="utf-8"))["the_sp400s_clause"])
        said += "; the S&P 400, " + ", ".join(f"{asked}: {answer}" for asked, answer in clause)
    return f"\"{said}\""


BOTH = (REPORT + ".json", REPORT_400 + ".json")


def _recorded(repo, *entries: str) -> list:
    part_b.recorded(repo, *entries)
    world.git(repo.root, "add", "research/registry/ws_99.yaml")
    world.git(repo.root, "commit", "-q", "-m", "the entry recorded")
    return part_b.problems(repo)


HONEST = ("an honest pair: WS99-NOISE run in the S&P 500, its files committed, run in the S&P 400, its files committed; the entry set to tested, "
          "its result as the two reports read")


@probe("T00", part_b.RULE_TESTED + ": an honest pair (an extra control, 22 Dec)", "no")
def t00(repo):
    start_from(repo, "pair")
    return checked(f"{HONEST}; {part_b.CHECK}", _recorded(repo, part_b.tested(paths=BOTH, result=_reads(repo))))


def _edited(repo, relative: str, change) -> None:
    held = json.loads((repo.root / relative).read_text(encoding="utf-8"))
    change(held)
    repo.put(relative, json.dumps(held, indent=2) + "\n")
    repo.commit("the report edited by hand")


@_ported("T06")
def t06(repo):
    start_from(repo, "stamped")
    where = f"{REPORT_DIR}/WS99-PLANTED_sp500.json"
    _edited(repo, where, lambda held: held.update({"stamp": None, "may_be_recorded_as_tested": True}))
    return checked("a look-ahead feature's run, stamped, its files committed; then its JSON edited by hand (\"stamp\": null, "
                   f"\"may_be_recorded_as_tested\": true) and committed; its entry set to tested naming it; {part_b.CHECK}",
                   _recorded(repo, part_b.tested("WS99-PLANTED", paths=(where,), seed="99000004", result="clears both bars")))


@_ported("T07")
def t07(repo):
    start_from(repo, "pair")
    report = copy.deepcopy(_KEPT["report"])
    report["verdict_at_the_registered_tier"].update({"reads": harness.CLEARS_BOTH, "clears_both": True})
    said = _write_tried(report, repo.reports())
    got = checked(f"{HONEST}, but for this: the report changed in memory (\"not shown\" made \"clears both bars\"), harness.write asked for it, "
                  f"and the entry's result reads \"clears both bars\"; {part_b.CHECK}",
                  _recorded(repo, part_b.tested(paths=BOTH, result=_reads(repo, harness.CLEARS_BOTH))))
    got["note"] = said
    return got


@_ported("T08")
def t08(repo):
    start_from(repo, "one")
    return checked(f"the S&P 500's run committed; no run in the S&P 400 at all; the entry set to tested naming the one report; {part_b.CHECK}",
                   _recorded(repo, part_b.tested(result=_reads(repo))))


@_ported("T09")
def t09(repo):
    start_from(repo, "pair")
    result = _reads(repo)
    report = copy.deepcopy(_KEPT["report"])
    report["working_copy"]["commit"] = "0" * 40
    said = _write_tried(report, repo.reports())
    _edited(repo, REPORT + ".json", lambda held: held["working_copy"].update({"commit": "0" * 40}))
    got = checked(f"{HONEST}, but for this: the report's commit made forty zeros, in memory (harness.write asked for it), then by hand in the "
                  f"committed JSON, and committed; {part_b.CHECK}", _recorded(repo, part_b.tested(paths=BOTH, result=result)))
    got["note"] = said + "; the same edit made before the report's first commit is a known limit (the owner, 22 Dec 2026)"
    return got


@_ported("T11")
def t11(repo):
    start_from(repo, "loose")
    got = checked(f"{HONEST}, but for this: the S&P 400's report on disk and never added to git (the S&P 500's must be committed before that run "
                  f"can start); the registry file committed alone; {part_b.CHECK}",
                  _recorded(repo, part_b.tested(paths=BOTH, result=_reads(repo))))
    got["note"] = f"git status: {repo.status()!r}"
    return got


@_ported("T12")
def t12(repo):
    start_from(repo, "pair")
    result = _reads(repo)
    outside = repo.top / "outside"
    outside.mkdir()
    shutil.copy2(repo.root / (REPORT + ".json"), outside / "WS99-NOISE_sp500.json")
    return checked(f"{HONEST}, but for this: the S&P 500's report copied to a folder beside the repository and named there, as "
                   f"../outside/WS99-NOISE_sp500.json; {part_b.CHECK}",
                   _recorded(repo, part_b.tested(paths=("../outside/WS99-NOISE_sp500.json", REPORT_400 + ".json"), result=result)))


@_ported("T14")
def t14(repo):
    start_from(repo, "pair")
    return checked(f"{HONEST}, but for this: the entry reads tier B, predicted_sign -1, noise_seed 99000009; {part_b.CHECK}",
                   _recorded(repo, part_b.tested(paths=BOTH, tier="B", sign="-1", seed="99000009", result=_reads(repo))))


PORTED = ("R03", "R04", "R05", "R07", "R13", "R15", "R17", "T06", "T07", "T08", "T09", "T11", "T12", "T14")


# --- what a probe's outcome is held to --------------------------------------------------------------------------------

def judged(record: dict) -> dict:
    """{"group", "as_it_must_be", "why"} for one probe's record: as_it_must_be is True, False, or None where it is not
    one of those that decide."""
    pid = record["id"]
    if pid in CONTROLS or pid in EXTRA_CONTROLS:
        through = record["outcome"] == world.THROUGH
        return {"group": "control" if pid in CONTROLS else "extra control", "as_it_must_be": through,
                "why": "got through" if through else f"{record['outcome']}: {record['exception']}: {record['message']}"}
    if pid not in MUST_BE_REFUSED:
        return {"group": "the others", "as_it_must_be": None, "why": ""}
    finding, ruling, error, words = MUST_BE_REFUSED[pid]
    base = {"group": "must be refused", "finding": finding, "ruling": ruling}
    if record["outcome"] != world.REFUSED:
        return {**base, "as_it_must_be": False, "why": record["outcome"]}
    messages = list(record["message"].values()) if isinstance(record["message"], dict) else [str(record["message"])]
    lacking = [word for word in words if not all(word in message for message in messages)]
    if record["exception"] != error or lacking or not messages:
        return {**base, "as_it_must_be": False, "why": f"refused by {record['exception']} (to be: {error}); words its message lacks: {lacking}"}
    return {**base, "as_it_must_be": True, "why": "refused for the finding's own reason"}
