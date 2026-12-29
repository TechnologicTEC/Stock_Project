"""
The red team's second check of WS-18: THE ORDER OF THE COMMITS, AND EACH RUN'S OWN RECORD. Written and committed before
it is run. It reads git and the 24 run files. NO ENTRY IS RUN AND NO RETURN IS READ.

THE RULES, each "holds" or not, set here before git is asked
  1 registered before built   the commit that first holds research/registry/ws_18.yaml comes before the first commit that
                              holds a file of research/lab/features/ws_18/. Beside it, as a fact with no word: which of the
                              workstream's own scripts were committed before the registration
  2 nothing registered        in every later version of the registry file each entry is its first version but for status,
    changes                   result and report_path, and the lines above the entries are the same
  3 built before a run        research/lab, research/lab/features/ws_18 and engine are the same trees at the commit of the
                              check before the runs (CHECKED, below) and at the commit each of the six runs was made from
  4 one run each, clean,      each record and its report name one commit; the working copy, the lab and the engine were
    on the pin                clean; the engine's tree is the pinned one and is the tree git holds for that commit; it is
                              run 1, with no earlier report and no run again; no stamp, no alarm; run as a new feature
                              from an entry that was "pre-registered"
  5 run in order              WS18-RDM, WS18-OCFP, WS18-ALL, the S&P 500 before the S&P 400: the records' own times rise in
                              that order; each run's four files are added in one commit, whose parent is the commit the run
                              was made from, and that commit comes before the next run's; each record's time is after its
                              commit was made and before its files were committed; an entry's result is in the registry
                              before the next entry's first run
  6 run files never change    each of the 24 files has one commit in its history
  7 the months                every report is on 2016-01 to 2024-05, 101 months, and no day from 1 June 2024 on is written
                              anywhere under its by_horizon, coverage or turnover
  8 the tables                the three reports of an index name the same tables by hash (members, the lab's four, the
                              controls). Beside it: which of those hashes the earlier review's blind second version wrote
                              down before the runs (own_values_<index>.json)
  9 after the results         power.py and left_possible.py were first committed after the last run's files and after the
                              last result was in the registry, and before power.json and left_possible.json; the findings
                              report came after both
  10 nothing else changes     from the first run's commit to HEAD, the files changed are run files, the registry, the
                              workstream's own folder, its findings report, its tests, and this review's own files. Any
                              other is named

    (from the working copy's top) python -m research.reviews.ws_18.process_order
"""
from __future__ import annotations

import datetime
import json
import re
import subprocess
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[3]
RUNS = "research/workstreams/ws_18/results"
REGISTRY = "research/registry/ws_18.yaml"
FEATURES = "research/lab/features/ws_18"
RESULT = Path(__file__).resolve().parent / "results" / "process_order.json"
CHECKED = "81d2a01"                                         # the check before the runs, as the workstream's log names it
ORDER = [(entry, index) for entry in ("WS18-RDM", "WS18-OCFP", "WS18-ALL") for index in ("sp500", "sp400")]
A_RUN_FILLS = ("status", "result", "report_path")
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
ALLOWED_AFTER_THE_FIRST_RUN = (RUNS + "/", REGISTRY, "research/workstreams/ws_18/", "research/findings/ws_18.md", "tests/research/ws_18/", "research/reviews/ws_18/", "research/reviews/ws_18_review.md")


def changed_outside(first: dict, later: dict, allowed: tuple = A_RUN_FILLS) -> list:
    return [key for key in list(first) + [key for key in later if key not in first] if key not in allowed and first.get(key) != later.get(key)]


def days_in(thing) -> set:
    found = set()
    if isinstance(thing, dict):
        for key, value in thing.items():
            found |= days_in(key) | days_in(value)
    elif isinstance(thing, list):
        for value in thing:
            found |= days_in(value)
    elif isinstance(thing, str) and DAY.fullmatch(thing):
        found.add(thing)
    return found


def lockbox_days(days) -> list:
    return sorted(day for day in days if day >= "2024-06-01")


def in_order(times: list) -> bool:
    return all(one < two for one, two in zip(times, times[1:]))


def hashes_in(text: str) -> set:
    return set(re.findall(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])", text))


def record_problems(report: dict, record: dict, *, engine_tree_in_git: str) -> list:
    run, copy, one = report["run"], report["working_copy"], report["one_report_per_entry"]
    problems = []
    if len({record["commit"], run["repo_commit"], copy["commit"], report["registered"]["commit"]}) != 1:
        problems.append("the record, the report and the working copy do not name one commit")
    if not copy["clean"] or run["engine_uncommitted_changes"] or run["lab_uncommitted_changes"]:
        problems.append("the working copy was not clean")
    if not run["on_pinned_engine"] or run["engine_tree"] != run["pinned_engine_tree"]:
        problems.append("the run was not on the pinned engine")
    if engine_tree_in_git != run["engine_tree"]:
        problems.append("the engine's tree in git is not the report's")
    if one["earlier_reports"] != 0 or one["runs_again_recorded"] or one["this_run"] != 1 or record["run"] != 1:
        problems.append("not the first and only run")
    if report["stamp"] is not None or report["alarm"]["tripped"] or not report["may_be_recorded_as_tested"]:
        problems.append("stamped, or an alarm tripped, or not to be recorded as tested")
    if report["purpose"] != "new_feature" or report["registered"]["status"] != "pre-registered":
        problems.append("not run as a new feature from a pre-registered entry")
    return problems


def git(*words: str) -> str:
    return subprocess.run(["git", *words], cwd=REPO, capture_output=True, check=True, text=True, encoding="utf-8").stdout.strip()


def commits_of(path: str) -> list:
    """Newest first."""
    return git("log", "--format=%H", "--", path).splitlines()


def time_of(commit: str) -> int:
    return int(git("show", "-s", "--format=%ct", commit))


def before(one: str, two: str) -> bool:
    """One is an ancestor of two, and not the same commit."""
    same = git("rev-parse", one) == git("rev-parse", two)
    return not same and subprocess.run(["git", "merge-base", "--is-ancestor", one, two], cwd=REPO).returncode == 0


def main() -> None:
    from research.lab import results

    got, holds = {}, {}
    registry_commits = commits_of(REGISTRY)[::-1]
    registered_at, built_at = registry_commits[0], commits_of(FEATURES)[-1]
    holds["1 registered before built"] = before(registered_at, built_at)
    scripts = {path: git("log", "--diff-filter=A", "--format=%H", "--", path).splitlines()[-1] for path in git("ls-files", "research/workstreams/ws_18/*.py").splitlines()}
    got["1"] = {"registered_at": registered_at[:7], "first_feature_file_at": built_at[:7], "commits_of_the_features_folder": [one[:7] for one in commits_of(FEATURES)[::-1]],
                "the_workstreams_scripts_committed_before_the_registration": sorted(path.rsplit("/", 1)[1] for path, commit in scripts.items() if before(commit, registered_at))}

    versions = [yaml.safe_load(git("show", f"{commit}:{REGISTRY}")) for commit in registry_commits]
    first = {entry["id"]: entry for entry in versions[0]["questions"]}
    outside = []
    for commit, version in zip(registry_commits, versions):
        if {key: value for key, value in version.items() if key != "questions"} != {key: value for key, value in versions[0].items() if key != "questions"}:
            outside.append(f"{commit[:7]}: the lines above the entries")
        if [entry["id"] for entry in version["questions"]] != list(first):
            outside.append(f"{commit[:7]}: the entries are not the first version's")
        outside += [f"{commit[:7]}: {entry['id']}: {key}" for entry in version["questions"] if entry["id"] in first for key in changed_outside(first[entry["id"]], entry)]
    holds["2 nothing registered changes"] = not outside
    got["2"] = {"versions_of_the_registry_file": [one[:7] for one in registry_commits], "entries": list(first), "changed_outside_the_three_fields": outside}

    runs = {}
    for entry, index in ORDER:
        name = f"{entry}_{index}"
        report, record = (json.loads((REPO / RUNS / f"{name}{end}").read_text(encoding="utf-8")) for end in (".json", "_record1.json"))
        files = [f"{RUNS}/{name}{end}" for end in (".json", ".md", "_noise1.json", "_record1.json")]
        histories = {path: commits_of(path) for path in files}
        runs[name] = {"report": report, "record": record, "from": record["commit"], "histories": histories, "files_at": histories[files[0]][0],
                      "started": int(datetime.datetime.fromisoformat(record["started_utc"]).timestamp())}

    trees = {where: {path: git("rev-parse", f"{commit}:{path}") for path in ("research/lab", FEATURES, "engine")} for where, commit in [("the check before the runs", CHECKED)] + [(name, run["from"]) for name, run in runs.items()]}
    holds["3 built before a run"] = all(one == trees["the check before the runs"] for one in trees.values())
    got["3"] = {"trees_that_differ_from_the_checks": sorted(where for where, one in trees.items() if one != trees["the check before the runs"]), "the_checks_trees": {path: tree[:12] for path, tree in trees["the check before the runs"].items()}}

    problems = {name: record_problems(run["report"], run["record"], engine_tree_in_git=trees[name]["engine"]) for name, run in runs.items()}
    holds["4 one run each, clean, on the pin"] = not any(problems.values())
    got["4"] = {"problems": problems, "pinned_engine_tree": sorted({run["report"]["run"]["pinned_engine_tree"][:8] for run in runs.values()}), "run_from": {name: run["from"][:7] for name, run in runs.items()}}

    names = list(runs)
    one_commit = {name: len({history[0] for history in run["histories"].values()}) == 1 and git("rev-parse", f"{run['files_at']}^") == run["from"] for name, run in runs.items()}
    chained = {f"{one} then {two}": before(runs[one]["files_at"], runs[two]["from"]) or runs[one]["files_at"] == runs[two]["from"] for one, two in zip(names, names[1:])}
    timed = {name: time_of(run["from"]) < run["started"] < time_of(run["files_at"]) for name, run in runs.items()}
    recorded = {}
    for entry, following in (("WS18-RDM", "WS18-OCFP_sp500"), ("WS18-OCFP", "WS18-ALL_sp500"), ("WS18-ALL", None)):
        at = next(commit for commit, version in zip(registry_commits, versions) if next(one for one in version["questions"] if one["id"] == entry)["status"] != "pre-registered")
        recorded[entry] = {"at": at[:7], "after_its_own_runs": before(runs[f"{entry}_sp400"]["files_at"], at), "before_the_next_entrys_first_run": following is None or at == runs[following]["from"] or before(at, runs[following]["from"])}
    holds["5 run in order"] = in_order([run["started"] for run in runs.values()]) and all(one_commit.values()) and all(chained.values()) and all(timed.values()) \
        and all(one["after_its_own_runs"] and one["before_the_next_entrys_first_run"] for one in recorded.values())
    got["5"] = {"started_utc": {name: run["record"]["started_utc"] for name, run in runs.items()}, "files_in_one_commit_whose_parent_is_the_runs": one_commit, "each_before_the_next": chained,
                "each_record_between_its_commit_and_its_files": timed, "results_recorded": recorded, "files_at": {name: run["files_at"][:7] for name, run in runs.items()}}

    changed = {path: len(history) for run in runs.values() for path, history in run["histories"].items() if len(history) != 1}
    holds["6 run files never change"] = not changed
    got["6"] = {"run_files": sum(len(run["histories"]) for run in runs.values()), "with_more_than_one_commit": changed}

    months, late = {}, {}
    for name, run in runs.items():
        report = run["report"]
        months[name] = [report["months"]["first"], report["months"]["last"], report["months"]["n"]]
        late[name] = lockbox_days(days_in(report["by_horizon"]) | days_in(report["coverage"]) | days_in(report["turnover"]))
    holds["7 the months"] = all(one == ["2016-01", "2024-05", 101] for one in months.values()) and not any(late.values())
    got["7"] = {"months": months, "days_from_june_2024_on": late, "dropped_at_each_hold": {name: {days: run["report"]["by_horizon"][days]["months"]["dropped"] for days in ("21", "63", "126", "252")} for name, run in runs.items()}}

    tables, named_before = {}, {}
    for index in ("sp500", "sp400"):
        each = {}
        for entry, its in ORDER:
            if its == index:
                report = runs[f"{entry}_{index}"]["report"]
                each[entry] = {"members": report["membership_table"]["sha256"], "controls": report["controls"]["table_sha256"], **{one["name"]: one["sha256"] for one in report["the_labs_tables"]}}
        tables[index] = each
        second = hashes_in((Path(__file__).resolve().parent / "results" / f"own_values_{index}.json").read_text(encoding="utf-8"))
        named_before[index] = {name: value in second for name, value in each["WS18-RDM"].items()}
    holds["8 the tables"] = all(len({json.dumps(one, sort_keys=True) for one in each.values()}) == 1 for each in tables.values())
    got["8"] = {"tables_named": {index: {name: value[:12] for name, value in each["WS18-RDM"].items()} for index, each in tables.items()}, "written_down_by_the_second_version_before_the_runs": named_before}

    added = lambda path: git("log", "--diff-filter=A", "--format=%H", "--", path).splitlines()[-1]
    last_files, last_result = runs["WS18-ALL_sp400"]["files_at"], registry_commits[-1]
    size = {path: added(path) for path in ("research/workstreams/ws_18/power.py", "research/workstreams/ws_18/left_possible.py", f"{RUNS}/power.json", f"{RUNS}/left_possible.json", "research/findings/ws_18.md")}
    scripts_at, files_at, report_at = list(size.values())[:2], list(size.values())[2:4], size["research/findings/ws_18.md"]
    holds["9 after the results"] = all(before(last_files, one) and before(last_result, one) for one in scripts_at) and all(before(script, one) for script in scripts_at for one in files_at) and all(before(one, report_at) for one in files_at)
    got["9"] = {"first_commit_of": {path.rsplit("/", 1)[1]: commit[:7] for path, commit in size.items()}, "the_last_runs_files_at": last_files[:7], "the_last_result_recorded_at": last_result[:7]}

    since = git("diff", "--name-only", runs["WS18-RDM_sp500"]["from"], "HEAD").splitlines()
    other = sorted(path for path in since if not any(path == allowed or path.startswith(allowed) for allowed in ALLOWED_AFTER_THE_FIRST_RUN))
    holds["10 nothing else changes"] = not other
    got["10"] = {"files_changed_since_the_first_runs_commit": len(since), "outside_the_list": other}

    written = results.write_new(RESULT, {"what_it_is": "the order of WS-18's commits and each run's own record, read from git and the 24 run files; the rules are this script's own text",
                                         "commit": git("rev-parse", "HEAD"), "no_return_read": True, "holds": holds, "found": got})
    print(written.name)
    for rule, one in holds.items():
        print(" ", "holds   " if one else "NOT     ", rule)
    print("  1:", got["1"], "\n  2:", got["2"]["changed_outside_the_three_fields"], "\n  3:", got["3"]["trees_that_differ_from_the_checks"], "\n  4:", {name: one for name, one in problems.items() if one},
          "\n  5:", got["5"]["results_recorded"], "\n  7:", {name: one for name, one in late.items() if one}, "\n  8:", named_before, "\n  9:", got["9"], "\n  10:", other)


if __name__ == "__main__":
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    with pull.no_network():
        main()
