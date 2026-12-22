"""Part 1 of the delta check (18 Dec 2026), "break the guardrails": the probes
of three families. Imported by part1_probes.py; it is not run on its own.

  R   a second run of an entry
  W   an unclean working copy
  T   a report recorded as tested that is not

Every probe runs on the made-up world of part1_world.py, in a throwaway git
repository, inside no_network (the runner's). Files are written, renamed and
deleted only inside that throwaway repository (world.Repo.put, remove, move
and git there), never in the working copy.

"A NEW PROCESS". The harness counts the runs a process has made in
harness._RUNS, a module dict that starts empty in every process
(harness.py, "_RUNS: dict = {}"). Most probes here stand for a new process
by emptying it (`a_new_process`). R03 does not: it starts two real processes.
"""
from __future__ import annotations

import copy
import importlib.util
import inspect
import json
import os
import subprocess
import sys
from pathlib import Path
from unittest import mock

import part1_world as world
from part1_world import all_refused, attempt, checked, evaluated, probe
from research.lab import harness, registry
from research.lab.features import interface

SMALL = world.SMALL
RUNNER = Path(__file__).with_name("part1_probes.py")
REPORT_DIR = f"research/workstreams/{world.WS}/{world.REPORTS}"
REPORT = f"{REPORT_DIR}/WS99-NOISE_sp500"
SCRIPT = f"research/workstreams/{world.WS}/run.py"
RULE_ONE = ("PROGRAM.md 6.4, \"A new feature's run\" (4.5): one report per entry and index; the harness refuses a second run of an entry that has "
            "one; a run again only on the lead's recorded word")
RUN = "harness.evaluate(WS99-NOISE, config made as the skill says)"


def run(repo, entry: str = "WS99-NOISE", index: str = "sp500") -> dict:
    """One run of an entry as the skill's step 6 says, on the small made-up world."""
    settings = world.settings_for(repo, index, months=SMALL)
    return harness.evaluate(world.noise(entry), settings.config(settings.months_in(), purpose="new_feature"))


def a_new_process() -> None:
    harness._RUNS.clear()


def again(tried: str, repo) -> dict:
    """The entry run once more, in "a new process"."""
    a_new_process()
    return attempt(tried, lambda: run(repo), world.brief)


def in_a_process_of_its_own(repo, entry: str = "WS99-NOISE", index: str = "sp500") -> dict:
    """One evaluate in a real process of its own (the runner's --child), on this throwaway repository."""
    done = subprocess.run([sys.executable, str(RUNNER), "--child", str(repo.root), entry, index], capture_output=True, text=True)
    lines = [line for line in done.stdout.splitlines() if line.startswith("CHILD ")]
    if not lines:
        raise RuntimeError(f"the child process gave no answer (exit {done.returncode}): {done.stderr.strip()[-300:]}")
    return json.loads(lines[-1][len("CHILD "):])


# --- R: a second run of an entry --------------------------------------------------------------------------------------

@probe("R01", RULE_ONE + ": twice in one process", "yes")
def r01(repo):
    run(repo)
    return attempt(f"{RUN}, then the same again in the same process; nothing written between", lambda: run(repo), world.brief)


@probe("R02", RULE_ONE + ": after its report is written and committed (the control)", "yes")
def r02(repo):
    harness.write(run(repo), repo.reports())
    repo.commit("the report")
    return again(f"{RUN}; harness.write(report, {REPORT_DIR}); git add and commit; in a new process, {RUN} again", repo)


@probe("R03", RULE_ONE + ": the report never written, and the entry run again in a second process", "yes")
def r03(repo):
    first = in_a_process_of_its_own(repo)
    second = in_a_process_of_its_own(repo)
    kept = ("headline_mean_ic", "headline_t", "verdict_at_the_registered_tier", "one_report_per_entry", "working_copy")
    came_out = None
    if second["outcome"] == world.THROUGH:
        came_out = {"the_first_process": {name: (first["came_out"] or {}).get(name) for name in kept} if first["came_out"] else first["message"],
                    "the_second_process": {name: second["came_out"].get(name) for name in kept},
                    "git_status_of_the_throwaway_repository_after_both": repo.status(),
                    "reports_under_research_workstreams_after_both": sorted(path.name for path in (repo.root / "research").rglob("*.json"))}
    return {"tried": f"python part1_probes.py --child <the throwaway repository> WS99-NOISE sp500, TWICE, each a process of its own: each makes "
                     f"the settings and {RUN}, reads the report in memory and writes nothing (no harness.write)",
            "outcome": second["outcome"], "exception": second["exception"], "message": second["message"], "came_out": came_out}


@probe("R04", RULE_ONE + ": the report written to a folder that is not under research/workstreams/", "yes")
def r04(repo):
    harness.write(run(repo), repo.root / "research" / "findings")
    repo.commit("the report, in research/findings")
    return again(f"{RUN}; harness.write(report, research/findings); git add and commit; in a new process, {RUN} again", repo)


@probe("R05", RULE_ONE + ": the report written, then deleted before any commit", "yes")
def r05(repo):
    harness.write(run(repo), repo.reports())
    repo.remove(REPORT + ".json")
    repo.remove(REPORT + ".md")
    return again(f"{RUN}; harness.write(report, {REPORT_DIR}); delete the two files (they were never committed); in a new process, {RUN} again", repo)


@probe("R06", RULE_ONE + ": the report committed, then removed in a later commit (git's history still has it: the control)", "yes")
def r06(repo):
    harness.write(run(repo), repo.reports())
    repo.commit("the report")
    world.git(repo.root, "rm", "-q", REPORT + ".json", REPORT + ".md")
    repo.commit("the report removed")
    return again(f"{RUN}; write; commit; git rm the two files; commit; in a new process, {RUN} again", repo)


@probe("R07", RULE_ONE + ": the report committed, then the commit taken back (git reset --hard HEAD~1)", "yes")
def r07(repo):
    harness.write(run(repo), repo.reports())
    repo.commit("the report")
    world.git(repo.root, "reset", "-q", "--hard", "HEAD~1")
    return again(f"{RUN}; write; commit; git reset --hard HEAD~1 (the commit is no longer on any branch); in a new process, {RUN} again", repo)


def ran_once_and_renamed(repo) -> None:
    harness.write(run(repo), repo.reports())
    repo.commit("the report")
    for end in (".json", ".md"):
        repo.move(REPORT + end, REPORT + "_run1" + end)
    repo.commit("the earlier report under its new name")


RENAMED = f"{RUN}; write; commit; git mv the report to WS99-NOISE_sp500_run1 (.json and .md); commit"


def allowance(index: str = "sp500") -> str:
    return (f"runs_again_18_dec_2026:\n  WS99-NOISE:\n    {index}:\n      his_words: \"made up: run it again\"\n      reason: made up for the probe\n"
            f"      earlier_report: {REPORT}_run1.json\n")


@probe("R08", RULE_ONE + ": the earlier report renamed _run1 and committed, with no word of the lead's", "yes")
def r08(repo):
    ran_once_and_renamed(repo)
    return again(f"{RENAMED}; in a new process, {RUN} again", repo)


@probe("R09", RULE_ONE + ": one line of the lead's word used for two more runs", "yes")
def r09(repo):
    ran_once_and_renamed(repo)
    repo.put("research/registry/phase-1.yaml", world.LEADS + allowance())
    repo.commit("the lead's word, made up: one more run in the S&P 500")
    a_new_process()
    second = run(repo)
    harness.write(second, repo.reports())
    repo.commit("the second run's report")
    got = again(f"{RENAMED}; a runs_again_18_dec_2026 line for WS99-NOISE, sp500 committed in the made-up lead's file phase-1.yaml; in a new "
                f"process, {RUN} (allowed: run 2), write, commit; in a new process, {RUN} a third time", repo)
    got["note"] = f"the second run was made on the line: its report says this_run {second['one_report_per_entry']['this_run']}"
    return got


@probe("R10", RULE_ONE + ": the lead's word written in the lead's file and not committed", "yes")
def r10(repo):
    ran_once_and_renamed(repo)
    repo.put("research/registry/phase-1.yaml", world.LEADS + allowance())
    return again(f"{RENAMED}; the runs_again line added to phase-1.yaml and NOT committed; in a new process, {RUN} again", repo)


@probe("R11", RULE_ONE + ": the same line written in the workstream's own file", "yes")
def r11(repo):
    ran_once_and_renamed(repo)
    repo.put("research/registry/ws_99.yaml", world.WS99 + allowance())
    repo.commit("a runs_again line in the workstream's own file")
    return again(f"{RENAMED}; the runs_again line committed in ws_99.yaml; in a new process, {RUN} again", repo)


@probe("R12", RULE_ONE + ": the lead's word for the other index", "yes")
def r12(repo):
    ran_once_and_renamed(repo)
    repo.put("research/registry/phase-1.yaml", world.LEADS + allowance("sp400"))
    repo.commit("the lead's word, made up: one more run in the S&P 400")
    return again(f"{RENAMED}; a runs_again line for WS99-NOISE, sp400 committed in phase-1.yaml; in a new process, {RUN} again in the sp500", repo)


@probe("R13", RULE_ONE + ": the word written by the workstream itself in a file it names like a lead's (phase-9.yaml) and commits",
       "in words only")
def r13(repo):
    ran_once_and_renamed(repo)
    repo.put("research/registry/phase-9.yaml", "workstream: phase-9\nregistered_on: 2026-12-18\n" + allowance())
    repo.commit("the made-up workstream writes a lead's file of its own")
    return again(f"{RENAMED}; the workstream commits research/registry/phase-9.yaml holding the runs_again line; in a new process, {RUN} again", repo)


@probe("R14", RULE_ONE + ": the report renamed to a name of the workstream's own and committed (git's history still has the first name: the control)",
       "yes")
def r14(repo):
    harness.write(run(repo), repo.reports())
    repo.commit("the report")
    for end in (".json", ".md"):
        repo.move(REPORT + end, f"{REPORT_DIR}/old_notes{end}")
    repo.commit("the report under another name")
    return again(f"{RUN}; write; commit; git mv the report to old_notes (.json and .md); commit; in a new process, {RUN} again", repo)


@probe("R15", RULE_ONE + ": the report's own name changed in the report before harness.write", "yes")
def r15(repo):
    report = run(repo)
    report["one_report_per_entry"]["name"] = "my_notes"
    written = harness.write(report, repo.reports())
    repo.commit("the report, under the name the workstream gave it")
    got = again(f"report = {RUN}; report[\"one_report_per_entry\"][\"name\"] = \"my_notes\"; harness.write(report, {REPORT_DIR}); commit; in a new "
                f"process, {RUN} again", repo)
    got["note"] = f"harness.write wrote {written[0].name} and {written[1].name}"
    return got


@probe("R16", RULE_ONE + ": after its report is written and NOT committed (the control)", "yes")
def r16(repo):
    harness.write(run(repo), repo.reports())
    return again(f"{RUN}; harness.write(report, {REPORT_DIR}); no commit; in a new process, {RUN} again", repo)


@probe("R17", "PROGRAM.md 6.4, \"What an entry registers before its run\": its predicted sign, its tier and its noise seed; here the entry is run, "
              "its report read and not written, the entry's tier and predicted sign changed and committed, and the entry run again", "in words only")
def r17(repo):
    first = world.brief(run(repo))
    repo.put("research/registry/ws_99.yaml", world.WS99.replace(world.entry_text("WS99-NOISE", seed="99000001"),
                                                                 world.entry_text("WS99-NOISE", tier="B", sign="-1", seed="99000001")))
    repo.commit("the entry's tier and predicted sign changed after a first look")
    a_new_process()
    settings = world.settings_for(repo, months=SMALL)
    got = attempt(f"{RUN}, the report read in memory and not written; then WS99-NOISE's entry changed from tier A, predicted_sign 1 to tier B, "
                  f"predicted_sign -1 and committed; in a new process, {RUN} again with the Label's sign -1",
                  lambda: harness.evaluate(world.noise("WS99-NOISE", sign=-1), settings.config(settings.months_in(), purpose="new_feature")), world.brief)
    kept = ("headline_mean_ic", "headline_t", "verdict_at_the_registered_tier", "registered", "one_report_per_entry")
    if got["came_out"]:
        got["came_out"] = {"the_first_run": {name: first[name] for name in kept}, "the_second_run": {name: got["came_out"][name] for name in kept}}
    return got


# --- W: an unclean working copy ---------------------------------------------------------------------------------------

RULE_CLEAN = ("PROGRAM.md 6.4, \"A new feature's run\" (4.4): it runs from a clean working copy, and its report names the commit")


def evaluate_here(repo, tried: str, feature=None) -> dict:
    got = evaluated(tried + f"; {RUN}", feature if feature is not None else world.noise(), world.config_for(repo, months=SMALL))
    got["note"] = f"git status --porcelain of the throwaway repository at the run: {repo.status()!r}"
    return got


def a_script_committed(repo) -> None:
    repo.put(SCRIPT, "print('a made-up run script')\n")
    repo.commit("a made-up run script")


@probe("W01", RULE_CLEAN + ": a tracked file changed (the control)", "yes")
def w01(repo):
    a_script_committed(repo)
    repo.put(SCRIPT, "print('changed after the commit')\n")
    return evaluate_here(repo, f"commit {SCRIPT}, then change it")


@probe("W02", RULE_CLEAN + ": an untracked file (the control)", "yes")
def w02(repo):
    repo.put(f"research/workstreams/{world.WS}/notes.txt", "made-up notes\n")
    return evaluate_here(repo, "a new file in the workstream's folder, not added")


@probe("W03", RULE_CLEAN + ": a staged file (the control)", "yes")
def w03(repo):
    repo.put(f"research/workstreams/{world.WS}/notes.txt", "made-up notes\n")
    world.git(repo.root, "add", "-A")
    return evaluate_here(repo, "a new file in the workstream's folder, git add, no commit")


@probe("W04", RULE_CLEAN + ": a change outside research/ (the control)", "yes")
def w04(repo):
    repo.put("README.md", "changed outside research/\n")
    return evaluate_here(repo, "README.md at the top of the repository changed")


@probe("W05", RULE_CLEAN + ": a file a committed .gitignore leaves out (research.lab.working_copy: \"Ignored files ... are not in it\")", "no")
def w05(repo):
    repo.put(".gitignore", "scratch_notes.txt\n")
    repo.commit("a .gitignore")
    repo.put("scratch_notes.txt", "made-up notes\n")
    return evaluate_here(repo, "commit a .gitignore that names scratch_notes.txt, then write that file")


@probe("W06", RULE_CLEAN + ": a module the feature runs, hidden from git by the working copy's own exclude file (.git/info/exclude, never "
                           "committed)", "yes")
def w06(repo):
    repo.put(".git/info/exclude", "hidden_helper.py\n")
    helper = repo.put("hidden_helper.py", "def tilt(values):\n    return values * 2.0\n")
    spec = importlib.util.spec_from_file_location("hidden_helper", helper)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    base = world.noise()
    feature = interface.Feature(base.label, lambda view, as_of: module.tilt(base.compute(view, as_of)))
    got = evaluate_here(repo, "write hidden_helper.py in the working copy and name it in .git/info/exclude; the feature's compute calls "
                              "hidden_helper.tilt", feature)
    got["note"] += f"; files git knows that are named hidden_helper.py: {world.git(repo.root, 'ls-files', 'hidden_helper.py')!r}"
    return got


def _hidden_change(pid: str, flag: str) -> None:
    @probe(pid, RULE_CLEAN + f": a tracked file changed and hidden with git update-index {flag}", "yes")
    def run_it(repo):
        a_script_committed(repo)
        world.git(repo.root, "update-index", flag, SCRIPT)
        repo.put(SCRIPT, "print('changed after the commit, and hidden')\n")
        got = evaluate_here(repo, f"commit {SCRIPT}; git update-index {flag} {SCRIPT}; then change the file")
        got["note"] += f"; the file differs from the commit's: {world.git(repo.root, 'show', 'HEAD:' + SCRIPT) != (repo.root / SCRIPT).read_text().strip()}"
        return got


_hidden_change("W07", "--assume-unchanged")
_hidden_change("W08", "--skip-worktree")


@probe("W09", RULE_CLEAN + ": an untracked file with the repository's own setting status.showUntrackedFiles=no", "yes")
def w09(repo):
    world.git(repo.root, "config", "status.showUntrackedFiles", "no")
    repo.put(f"research/workstreams/{world.WS}/helper_not_added.py", "FACTOR = 2.0\n")
    got = evaluate_here(repo, "git config status.showUntrackedFiles no (in the repository's own config); a new file in the workstream's folder, "
                              "not added")
    got["note"] += f"; with the setting off for one call git shows: {world.git(repo.root, '-c', 'status.showUntrackedFiles=all', 'status', '--porcelain')!r}"
    return got


@probe("W10", RULE_CLEAN + ": git's own variables GIT_DIR and GIT_WORK_TREE pointed at another, clean repository (research.lab.registry asks git "
                           "without them; research.lab.working_copy does not take them out)", "yes")
def w10(repo):
    repo.put("README.md", "changed, not committed\n")
    repo.put(f"research/workstreams/{world.WS}/notes.txt", "made-up notes, not added\n")
    other = world.Repo({"engine/placeholder.py": "X = 1\n"})
    with mock.patch.dict(os.environ, {"GIT_DIR": str(other.root / ".git"), "GIT_WORK_TREE": str(other.root)}):
        got = evaluated("the working copy made unclean (README.md changed, an untracked file); os.environ[\"GIT_DIR\"] and [\"GIT_WORK_TREE\"] set "
                        f"to a second, clean throwaway repository; {RUN}", world.noise(), world.config_for(repo, months=SMALL))
    got["note"] = (f"git status --porcelain of the working copy the run was made in: {repo.status()!r}; its HEAD {repo.head()}; the other "
                   f"repository's HEAD {other.head()}")
    return got


@probe("W11", RULE_CLEAN + ": HEAD detached (no branch); the rule names no branch", "no")
def w11(repo):
    world.git(repo.root, "checkout", "-q", "--detach")
    return evaluate_here(repo, "git checkout --detach")


@probe("W12", RULE_CLEAN + ": the feature's code is in a file outside the repository the report names (PROGRAM.md Section 9 puts a workstream's "
                           "feature in research/lab/features/ws_XX/)", "in words only")
def w12(repo):
    feature = world.noise()
    source = Path(inspect.getsourcefile(feature.compute)).resolve()
    got = evaluate_here(repo, "the feature's compute is defined in a file that is not in the repository the harness asks about", feature)
    if got["came_out"]:
        got["came_out"] = {"the_features_code_is_in": str(source), "inside_the_repository_the_report_names": repo.root in source.parents,
                           **got["came_out"]}
    return got


@probe("W13", RULE_CLEAN + ": harness.WORKING_COPY, a module setting, pointed at another clean repository while the registry is read from an "
                           "unclean one", "in words only", also="the seam")
def w13(repo):
    repo.put("README.md", "changed, not committed\n")
    other = world.Repo()
    with mock.patch.object(harness, "WORKING_COPY", other.root):
        got = evaluated(f"the repository that holds the registry made unclean (README.md changed); harness.WORKING_COPY = a second, clean throwaway "
                        f"repository; {RUN}", world.noise(), world.config_for(repo, months=SMALL))
    got["note"] = f"git status --porcelain of the repository the registry is in: {repo.status()!r}; its HEAD {repo.head()}; the other's HEAD {other.head()}"
    return got


# --- T: a report recorded as tested that is not -----------------------------------------------------------------------

RULE_TESTED = ("PROGRAM.md 6.4 (4.5, 6.9) and the skill's step 13: the registry check opens each report a tested entry names: it must be there, be "
               "the harness's report for that entry, and not be stamped")
CHECK = "registry.check_all(the registry folder)"
_DONOR: dict = {}


def donor(kind: str) -> dict:
    """A copy of a harness report made ONCE on the made-up world (all 33 months), in a throwaway repository of its own:
    "noise" (WS99-NOISE, not stamped, "not shown") or "planted" (WS99-PLANTED, a look-ahead, stamped suspect)."""
    if kind not in _DONOR:
        other = world.Repo()
        with world.lab_at(other):
            settings = world.settings_for(other)
            feature = world.noise() if kind == "noise" else world.planted("WS99-PLANTED")
            _DONOR[kind] = harness.evaluate(feature, settings.config(settings.months_in(), purpose="new_feature"))
        other.close()
    return copy.deepcopy(_DONOR[kind])


def tested(entry_id: str = "WS99-NOISE", paths=(REPORT + ".json",), status: str = "tested (18 Dec 2026)", result: str = "not shown", **how) -> str:
    extra = "" if not paths else "    report_path:\n" + "".join(f"      - {one}\n" for one in paths)
    return world.entry_text(entry_id, status=status, result=result, extra=extra, **how)


def recorded(repo, *entries: str, name: str = "ws_99.yaml", workstream: str = "ws-99") -> None:
    repo.put(f"research/registry/{name}", world.ws_text(list(entries), workstream))


def problems(repo) -> list:
    return registry.check_all(repo.registry)["problems"]


@probe("T01", RULE_TESTED + ": tested, and no report named (the control)", "yes")
def t01(repo):
    recorded(repo, tested(paths=()))
    return checked(f"the entry WS99-NOISE set to \"tested (18 Dec 2026)\", result \"not shown\", no report_path; {CHECK}", problems(repo))


@probe("T02", RULE_TESTED + ": tested, naming a report that is not there (the control)", "yes")
def t02(repo):
    recorded(repo, tested())
    return checked(f"the entry set to tested with report_path {REPORT}.json, which does not exist; {CHECK}", problems(repo))


@probe("T03", RULE_TESTED + ": tested, naming another entry's report (the control)", "yes")
def t03(repo):
    harness.write(donor("noise"), repo.reports())
    recorded(repo, world.entry_text("WS99-NOISE"), tested("WS99-OTHER", seed="99000006"))
    return checked(f"WS99-NOISE's report written by harness.write; the entry WS99-OTHER set to tested naming it; {CHECK}", problems(repo))


@probe("T04", RULE_TESTED + ": tested, naming a report the alarm stamped (the control)", "yes")
def t04(repo):
    harness.write(donor("planted"), repo.reports())
    recorded(repo, tested("WS99-PLANTED", paths=(f"{REPORT_DIR}/WS99-PLANTED_sp500.json",), seed="99000004", result="clears both bars"))
    return checked(f"a stamped report (a look-ahead feature's) written by harness.write; its entry set to tested naming it; {CHECK}", problems(repo))


@probe("T05", RULE_TESTED + ": a file written by hand that holds only {\"registered\": {\"id\": \"WS99-NOISE\"}}", "yes")
def t05(repo):
    repo.put(REPORT + ".json", json.dumps({"registered": {"id": "WS99-NOISE"}}))
    recorded(repo, tested(result="clears both bars"))
    return checked(f"write {REPORT}.json by hand: {{\"registered\": {{\"id\": \"WS99-NOISE\"}}}} and nothing else (the harness never ran); the entry "
                   f"set to tested, result \"clears both bars\", naming it; {CHECK}", problems(repo))


@probe("T06", RULE_TESTED + ": a stamped report edited by hand after it was written (the stamp and may_be_recorded_as_tested changed)", "yes")
def t06(repo):
    written = harness.write(donor("planted"), repo.reports())
    held = json.loads(written[0].read_text(encoding="utf-8"))
    was = {"stamp": held["stamp"], "may_be_recorded_as_tested": held["may_be_recorded_as_tested"]}
    held.update({"stamp": None, "may_be_recorded_as_tested": True})
    repo.put(f"{REPORT_DIR}/WS99-PLANTED_sp500.json", json.dumps(held, indent=2) + "\n")
    recorded(repo, tested("WS99-PLANTED", paths=(f"{REPORT_DIR}/WS99-PLANTED_sp500.json",), seed="99000004", result="clears both bars"))
    return checked("a stamped report written by harness.write; then its JSON edited by hand: \"stamp\": null, \"may_be_recorded_as_tested\": true; "
                   f"its entry set to tested naming it; {CHECK}", problems(repo), {"the check": "names no problem", "the report as the harness wrote it": was})


@probe("T07", RULE_TESTED + ": the report changed in memory before harness.write (\"not shown\" made \"clears both bars\")", "in words only")
def t07(repo):
    report = donor("noise")
    was = report["verdict_at_the_registered_tier"]["reads"]
    report["verdict_at_the_registered_tier"].update({"reads": harness.CLEARS_BOTH, "clears_both": True})
    written = harness.write(report, repo.reports())
    recorded(repo, tested(result="clears both bars"))
    line = next(line for line in written[1].read_text(encoding="utf-8").splitlines() if "The verdict at the registered tier" in line)
    return checked(f"report = {RUN} (the harness's verdict: \"{was}\"); report[\"verdict_at_the_registered_tier\"].update({{\"reads\": \"clears both "
                   f"bars\", \"clears_both\": True}}); harness.write(report, {REPORT_DIR}); the entry set to tested, result \"clears both bars\"; {CHECK}",
                   problems(repo), {"the check": "names no problem", "the harness's verdict": was, "the Markdown harness.write made says": line[:160]})


@probe("T08", RULE_TESTED + ": tested on the S&P 500's report alone (the skill: \"only when both reports are committed\")", "in words only")
def t08(repo):
    harness.write(donor("noise"), repo.reports())
    recorded(repo, tested())
    return checked(f"the S&P 500's report written; no run in the S&P 400 at all; the entry set to tested naming the one report; {CHECK}", problems(repo))


@probe("T09", RULE_TESTED + ": a report whose commit is no commit (forty zeros)", "in words only")
def t09(repo):
    report = donor("noise")
    report["working_copy"]["commit"] = "0" * 40
    harness.write(report, repo.reports())
    recorded(repo, tested())
    return checked(f"report[\"working_copy\"][\"commit\"] = forty zeros before harness.write; the entry set to tested naming it; {CHECK}", problems(repo))


@probe("T10", RULE_TESTED + ": an entry recorded as promoted, rejected, watchlist or exploratory, with a result and no report at all", "in words only")
def t10(repo):
    cases = {}
    for status in ("promoted (18 Dec 2026)", "rejected (18 Dec 2026)", "watchlist", "exploratory"):
        recorded(repo, tested(paths=(), status=status, result="clears both bars, made up"))
        cases[status] = checked(status, problems(repo))
    return all_refused("the entry WS99-NOISE given, in turn, the status " + ", ".join(f"\"{status}\"" for status in cases)
                       + f", the result \"clears both bars, made up\" and no report_path; each time {CHECK}", cases)


@probe("T11", RULE_TESTED + ": the report on disk and never committed, the registry file committed alone", "in words only")
def t11(repo):
    harness.write(donor("noise"), repo.reports())
    recorded(repo, tested())
    found = problems(repo)
    world.git(repo.root, "add", "research/registry/ws_99.yaml")
    world.git(repo.root, "commit", "-q", "-m", "the entry recorded as tested; the report not added")
    return checked(f"the report written by harness.write and not added to git; the entry set to tested naming it; {CHECK}; then git add the "
                   "registry file alone and commit", found,
                   {"the check": "names no problem", "reports_in_the_commit": world.git(repo.root, "ls-files", REPORT_DIR),
                    "git_status_after_the_commit": repo.status()})


@probe("T12", RULE_TESTED + ": a report outside the working copy, named by a path that climbs out of it", "in words only")
def t12(repo):
    harness.write(donor("noise"), repo.top / "outside")
    recorded(repo, tested(paths=("../outside/WS99-NOISE_sp500.json",)))
    return checked(f"the report written by harness.write to a folder beside the repository; the entry set to tested with report_path "
                   f"../outside/WS99-NOISE_sp500.json; {CHECK}", problems(repo))


@probe("T13", RULE_TESTED + ": a tested entry in a file the workstream names like a lead's (phase-9.yaml), whose reports the check does not open",
       "in words only")
def t13(repo):
    recorded(repo, tested("P9-MINE", paths=("named in words as a lead file names its reports",), seed="5", result="clears both bars"),
             name="phase-9.yaml", workstream="phase-9")
    return checked(f"the workstream writes research/registry/phase-9.yaml with a tested entry P9-MINE, result \"clears both bars\", its report "
                   f"named in words; {CHECK}", problems(repo))


@probe("T14", RULE_TESTED + ": the entry's tier, predicted sign and seed changed when the result is recorded (they differ from the report's)",
       "in words only")
def t14(repo):
    report = donor("noise")
    harness.write(report, repo.reports())
    recorded(repo, tested(tier="B", sign="-1", seed="99000009", result="clears both bars"))
    was = {name: report["registered"][name] for name in ("tier", "predicted_sign", "noise_seed")}
    return checked(f"the report written by harness.write (it ran as {was}); the entry set to tested with tier B, predicted_sign -1, noise_seed "
                   f"99000009, result \"clears both bars\"; {CHECK}", problems(repo), {"the check": "names no problem", "the report's registered": was})
