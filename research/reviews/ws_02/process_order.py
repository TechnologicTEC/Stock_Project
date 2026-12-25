"""
The red team's fourth question on WS-02's findings report: the order in which things were done, read from git and from the run
files. Written and committed before it is run.

NO RETURN IS READ and nothing is run again. The inputs are git's own record of this branch, the registry file at each of its
commits, the 16 reports with their records, and the result files the workstream committed before its first run.

WHAT IS ASKED, each with the rule that it is held to
  1 registered before built      the commit that first holds research/registry/ws_02.yaml holds all eight entries and comes before
                                 the first commit of research/lab/features/ws_02/
  2 nothing registered changes   in every later version of the registry file, an entry differs from its first version only in
                                 `status`, `result` and `report_path`; the file's words above the entries are the same
  3 built before a run           the last commit that changes a feature file, or anything under research/lab, research/lab0, engine
                                 or db, is an ancestor of the commit every run was made from, and is earlier than the first record
  4 the tables, before a result  the tables were made again after registration. Each report names its four tables with their
                                 hashes: every report of an index names the same ones; they are the hashes that the workstream's
                                 `features_match` and the check's `compare` wrote down on those tables, in files committed before
                                 the first run; and no report, record or noise file of WS-02 is in any commit before that one
  5 one run each                 each entry has, in each index, one record, one report, one Markdown report and one file of noise
                                 values; the record and the report say run 1, no earlier report and no run again; the record's
                                 commit is the report's, the working copy was clean, and the record's time is after that commit's
  6 run in order                 the records' times follow the registry's order, the S&P 500 before the S&P 400, WS02-ALL last; and
                                 each run's files were committed (the commit's first parent is the commit it ran from) before the
                                 next record's time
  7 nothing changes after        each of the 64 run files was added once and never changed since; and between the commit the first
    a result                     run was made from and the branch's head, no file changes outside this list: the run files; the
                                 registry (rule 2); the workstream's own folder, its findings report and its tests; this review's
                                 folder
  8 the months                   every report is on 101 months, 2016-01 to 2024-05, and holds no date after May 2024 at any hold
  9 what was fixed after the     the script that settles what "ruled out" means (power.py) was committed before its result, and so
    results were known           was tag_share.py. Both were written after all 16 reports: listed with their times, since a line
                                 set once the months and bars are known is not blind to them
Each rule gives "holds" or the list of what does not. Nothing is changed.

    (from the working copy's top) python -m research.reviews.ws_02.process_order
"""
from __future__ import annotations

import json
import subprocess
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
RUNS_AT = "research/workstreams/ws_02/results"
RUNS = REPO / RUNS_AT
REGISTRY_AT = "research/registry/ws_02.yaml"
FEATURES_AT = "research/lab/features/ws_02"
BUILT_FROM = (FEATURES_AT, "research/lab", "research/lab0", "engine", "db")
RESULT = Path(__file__).resolve().parent / "results" / "process_order.json"
INDEXES = ("sp500", "sp400")
MAY_CHANGE = ("status", "result", "report_path")
MAY_CHANGE_AFTER = (RUNS_AT + "/", REGISTRY_AT, "research/workstreams/ws_02/", "research/findings/ws_02.md", "tests/research/ws_02/", "research/reviews/ws_02")
BEFORE_THE_FIRST_RUN = {"sp500": ("research/workstreams/ws_02/results/features_match_sp500.json", "research/reviews/ws_02/results/compare_sp500.json"),
                        "sp400": ("research/workstreams/ws_02/results/features_match_sp400.json", "research/reviews/ws_02/results/compare_sp400.json")}


def git(*words: str) -> str:
    return subprocess.run(["git", *words], cwd=REPO, capture_output=True, check=True, text=True, encoding="utf-8").stdout


def when(commit: str) -> datetime:
    return datetime.fromisoformat(git("log", "-1", "--format=%cI", commit).strip())


def commits_of(*paths: str, since: str | None = None) -> list:
    """The commits that change any of the paths, oldest first, on the first-parent line and through merges alike."""
    return [line for line in git("log", "--reverse", "--format=%H", *([f"{since}..HEAD"] if since else []), "--", *paths).split()]


def is_ancestor(old: str, new: str) -> bool:
    return subprocess.run(["git", "merge-base", "--is-ancestor", old, new], cwd=REPO).returncode == 0


def every_hash_in(value) -> set:
    """Every 64-letter hash anywhere in a result."""
    if isinstance(value, dict):
        return set().union(*[every_hash_in(one) for one in value.values()]) if value else set()
    if isinstance(value, list):
        return set().union(*[every_hash_in(one) for one in value]) if value else set()
    return {value} if isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value) else set()


def main() -> None:
    import yaml

    from research.lab import results

    found, not_held = {}, {}

    def rule(name: str, wrong: list, **facts) -> None:
        found[name] = {"holds": not wrong, "what_does_not": wrong, **facts}
        if wrong:
            not_held[name] = wrong

    # 1 and 2: the registry
    registry_commits = commits_of(REGISTRY_AT)
    first = registry_commits[0]
    at_first = yaml.safe_load(git("show", f"{first}:{REGISTRY_AT}"))
    ids = [entry["id"] for entry in at_first["questions"]]
    feature_commits = commits_of(FEATURES_AT)
    wrong = []
    if len(ids) != 8:
        wrong.append(f"the first commit of the registry holds {len(ids)} entries")
    if git("ls-tree", "-r", "--name-only", first, "--", FEATURES_AT).strip():
        wrong.append("a feature file is in the commit that registers")
    if not (is_ancestor(first, feature_commits[0]) and first != feature_commits[0]):
        wrong.append("the first commit of a feature is not after the registration")
    rule("1 registered before built", wrong, registered=first[:7], registered_at=when(first).isoformat(), entries=ids,
         first_feature_commit=feature_commits[0][:7], first_feature_commit_at=when(feature_commits[0]).isoformat())
    wrong, head_of = [], lambda text: text.split("questions:")[0]
    for commit in registry_commits[1:] + ["HEAD"]:
        text = git("show", f"{commit}:{REGISTRY_AT}")
        if head_of(text) != head_of(git("show", f"{first}:{REGISTRY_AT}")):
            wrong.append(f"{commit[:7]}: the words above the entries differ")
        later = {entry["id"]: entry for entry in yaml.safe_load(text)["questions"]}
        if list(later) != ids:
            wrong.append(f"{commit[:7]}: the entries are {list(later)}")
        for entry in at_first["questions"]:
            for field in sorted(set(entry) | set(later.get(entry["id"], {}))):
                if field not in MAY_CHANGE and entry.get(field) != later.get(entry["id"], {}).get(field):
                    wrong.append(f"{commit[:7]}: {entry['id']}: {field} differs from the first version")
    rule("2 nothing registered changes", wrong, versions=len(registry_commits))

    # the runs
    runs, registered_order = {}, [(entry, index) for entry in ids for index in INDEXES]
    for entry, index in registered_order:
        name = f"{entry}_{index}"
        files = sorted(path.name for path in RUNS.glob(f"{name}*"))
        report = json.loads((RUNS / f"{name}.json").read_text(encoding="utf-8"))
        record = json.loads((RUNS / f"{name}_record1.json").read_text(encoding="utf-8"))
        added = {file: git("log", "--format=%H", "--", f"{RUNS_AT}/{file}").split() for file in files}
        runs[name] = {"files": files, "report": report, "record": record, "added": added, "started": datetime.fromisoformat(record["started_utc"])}

    # 3: built before a run
    built = commits_of(*BUILT_FROM)
    last_built = built[-1]
    first_run = min(runs.values(), key=lambda one: one["started"])
    wrong = [f"{name}: the last change to what a run is built from ({last_built[:7]}) is not in the commit it ran from"
             for name, one in runs.items() if not is_ancestor(last_built, one["record"]["commit"])]
    if when(last_built) >= first_run["started"]:
        wrong.append("the last change to what a run is built from is not earlier than the first record")
    rule("3 built before a run", wrong, last_change_to_the_features=feature_commits[-1][:7], last_change_to_the_features_at=when(feature_commits[-1]).isoformat(),
         last_change_to_features_lab_or_engine=last_built[:7], last_change_at=when(last_built).isoformat(), first_record_at=first_run["started"].isoformat())

    # 4: the tables
    wrong, tables = [], {}
    for index in INDEXES:
        named = {name: {one["name"]: one["sha256"] for one in run["report"]["the_labs_tables"]} | {"membership": run["report"]["membership_table"]["sha256"],
                                                                                                    "controls": run["report"]["controls"]["table_sha256"]}
                 for name, run in runs.items() if name.endswith(index)}
        one_set = next(iter(named.values()))
        wrong += [f"{name}: its tables are not those of the index's first report" for name, got in named.items() if got != one_set]
        tables[index] = {"named_by_every_report": one_set, "written_down_before_the_first_run": {}}
        for path in BEFORE_THE_FIRST_RUN[index]:
            commit = commits_of(path)[-1]
            seen = every_hash_in(json.loads(git("show", f"{commit}:{path}")))
            missing = sorted(name for name in ("filed_figures", "filed_for", "sic_codes") if one_set[name] not in seen)
            if missing:
                wrong.append(f"{path}: does not hold the hash of {', '.join(missing)}")
            if not (is_ancestor(commit, first_run["record"]["commit"]) and when(commit) < first_run["started"]):
                wrong.append(f"{path}: its last commit {commit[:7]} is not before the first run")
            tables[index]["written_down_before_the_first_run"][path] = {"commit": commit[:7], "at": when(commit).isoformat(), "tables_missing": missing}
    merge = next(line.split()[0] for line in git("log", "--merges", "--reverse", "--format=%H %s", f"{first}..HEAD").splitlines() if "Merge main into WS-02" in line)
    earliest_run_file = min((when(commit) for run in runs.values() for commits in run["added"].values() for commit in commits))
    in_the_merge = [line for line in git("ls-tree", "-r", "--name-only", merge, "--", RUNS_AT).split() if "/WS02-" in line]
    if in_the_merge:
        wrong.append(f"run files are already in the merge that brought the new tables: {in_the_merge[:3]}")
    if not (when(first) < when(merge) < first_run["started"]):
        wrong.append("the merge that brought the new tables is not between the registration and the first record")
    rule("4 the tables, before a result", wrong, the_merge_that_brought_them=merge[:7], the_merge_at=when(merge).isoformat(),
         the_earliest_commit_of_a_run_file_at=earliest_run_file.isoformat(), tables=tables)

    # 5: one run each
    wrong = []
    for name, run in runs.items():
        report, record = run["report"], run["record"]
        if run["files"] != [f"{name}.json", f"{name}.md", f"{name}_noise1.json", f"{name}_record1.json"]:
            wrong.append(f"{name}: its files are {run['files']}")
        one = report["one_report_per_entry"]
        if (record["run"], one["this_run"], one["earlier_reports"], one["runs_again_recorded"]) != (1, 1, 0, []):
            wrong.append(f"{name}: run {record['run']}, this run {one['this_run']}, earlier reports {one['earlier_reports']}, runs again {one['runs_again_recorded']}")
        if not (record["commit"] == report["run"]["repo_commit"] == report["working_copy"]["commit"] == report["registered"]["commit"]) or not report["working_copy"]["clean"]:
            wrong.append(f"{name}: the record's commit is not the report's, or the working copy was not clean")
        if report["run"]["engine_uncommitted_changes"] or report["run"]["lab_uncommitted_changes"] or not report["run"]["on_pinned_engine"] or report["stamp"] is not None:
            wrong.append(f"{name}: uncommitted changes, another engine or a stamp")
        if run["started"] <= when(record["commit"]):
            wrong.append(f"{name}: its record is not later than the commit it ran from")
        if report["registered"]["status"] != "pre-registered":
            wrong.append(f"{name}: at its run the entry's status was {report['registered']['status']}")
    rule("5 one run each", wrong, runs=len(runs))

    # 6: in order
    wrong, by_time, order = [], sorted(runs, key=lambda name: runs[name]["started"]), []
    if by_time != [f"{entry}_{index}" for entry, index in registered_order]:
        wrong.append(f"the records' times give the order {by_time}")
    for earlier, later in zip(by_time, by_time[1:]):
        commit = runs[earlier]["added"][f"{earlier}.json"][-1]
        parent = git("rev-parse", f"{commit}^").strip()
        order.append({"run": earlier, "started_utc": runs[earlier]["record"]["started_utc"], "ran_from": runs[earlier]["record"]["commit"][:7], "committed": commit[:7],
                      "committed_at": when(commit).isoformat()})
        if parent != runs[earlier]["record"]["commit"]:
            wrong.append(f"{earlier}: the commit of its files does not follow the commit it ran from")
        if when(commit) >= runs[later]["started"]:
            wrong.append(f"{earlier}: its files were not committed before {later} began")
        if not is_ancestor(commit, runs[later]["record"]["commit"]):
            wrong.append(f"{later}: did not run from a commit that holds {earlier}'s files")
    for entry in ids:                                # an entry's result is in the registry before the next entry's first run
        recorded = next(commit for commit in registry_commits[1:] if entry in git("show", "--format=", "--unified=0", commit, "--", REGISTRY_AT)
                        and yaml.safe_load(git("show", f"{commit}:{REGISTRY_AT}"))["questions"][ids.index(entry)].get("result"))
        nxt = ids.index(entry) + 1
        if nxt < len(ids) and not is_ancestor(recorded, runs[f"{ids[nxt]}_sp500"]["record"]["commit"]):
            wrong.append(f"{entry}: its result was not in the registry when {ids[nxt]} ran")
    rule("6 run in order", wrong, order=order + [{"run": by_time[-1], "started_utc": runs[by_time[-1]]["record"]["started_utc"]}])

    # 7: nothing changes after a result
    wrong = [f"{name}: {file} has {len(commits)} commits" for name, run in runs.items() for file, commits in run["added"].items() if len(commits) != 1]
    ran_from = first_run["record"]["commit"]
    changed = [line.split("\t") for line in git("diff", "--name-status", ran_from, "HEAD").splitlines()]
    outside = sorted(parts[-1] for parts in changed if not parts[-1].startswith(MAY_CHANGE_AFTER))
    wrong += [f"changed since the first run, outside the list: {path}" for path in outside]
    not_added = sorted(parts[-1] for parts in changed if parts[-1].startswith(RUNS_AT + "/") and parts[0] != "A")
    wrong += [f"a result file changed and not added since the first run: {path}" for path in not_added]
    kinds = {}
    for parts in changed:
        place = next((prefix for prefix in MAY_CHANGE_AFTER if parts[-1].startswith(prefix)), "outside")
        kinds.setdefault(place, {}).setdefault(parts[0][0], 0)
        kinds[place][parts[0][0]] += 1
    rule("7 nothing changes after a result", wrong, the_first_run_was_made_from=ran_from[:7], files_changed_since_by_place_and_kind=kinds,
         changed_and_not_added_in_the_workstreams_folder=sorted(parts[-1] for parts in changed if parts[-1].startswith("research/workstreams/ws_02/")
                                                                and not parts[-1].startswith(RUNS_AT) and parts[0] != "A"))

    # 8: the months
    wrong = []
    for name, run in runs.items():
        months = run["report"]["months"]
        if (months["first"], months["last"], months["n"]) != ("2016-01", "2024-05", 101):
            wrong.append(f"{name}: months {months}")
        last = max(max(part["ic"]["by_date"]) for part in run["report"]["by_horizon"].values() if part["ic"].get("by_date"))
        if last[:7] > "2024-05":
            wrong.append(f"{name}: a date of {last}")
    rule("8 the months", wrong)

    # 9: what was fixed after the results were known
    last_run_file = max(when(commit) for run in runs.values() for commits in run["added"].values() for commit in commits)
    after, wrong = {}, []
    for script, result in (("research/workstreams/ws_02/power.py", f"{RUNS_AT}/power.json"), ("research/workstreams/ws_02/tag_share.py", f"{RUNS_AT}/tag_share_sp500.json")):
        a, b = commits_of(script)[0], commits_of(result)[0]
        after[script] = {"committed": a[:7], "at": when(a).isoformat(), "its_result": b[:7], "its_result_at": when(b).isoformat(),
                         "after_the_last_run_file": bool(when(a) > last_run_file), "later_commits_of_the_script": len(commits_of(script)) - 1}
        if not (is_ancestor(a, b) and a != b):
            wrong.append(f"{script}: not committed before its result")
    rule("9 what was fixed after the results were known", wrong, the_last_run_file_at=last_run_file.isoformat(), scripts=after)

    head = git("rev-parse", "HEAD").strip()
    path = results.write_new(RESULT, {"what_it_is": "the order of WS-02's work, read from git and the run files; each rule is this script's own text",
                                      "commit": head, "no_return_read": True, "every_rule_holds": not not_held, "rules": found})
    print(path.name, "| every rule holds:", not not_held)
    for name, one in found.items():
        print(f"  {name}: {'holds' if one['holds'] else 'DOES NOT HOLD'}", *(one["what_does_not"][:5]), sep="\n      " if one["what_does_not"] else " ")


if __name__ == "__main__":
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    with pull.no_network():
        main()
