"""Faults planted in the lab, to show that the test files made faster on 25 Dec 2026 still catch what they were written to catch.

THE METHOD, written before it was run. Each fault below is one change to the lab's code that the named tests are there to catch. It
is planted in memory (hook_fault_plant.py; no file is changed), and the tests are run twice: in a working copy at the commit before the
files were changed, and in this one.

THE RULE. A fault passes where (a) at least one test fails with it in each copy, and (b) every test that both copies have and that
failed before fails after. The run as a whole passes where every fault does, and where with NO fault planted every test passes in both
copies. Of the tests that were themselves changed, those that no fault made fail are named, before and after.

The repairs' own faults (the registry check in an unfinished merge, a red team's result files) and the sharing's own are planted in this
copy alone, since the tests that catch them are new: there the rule is (a) for this copy.

Which tests are run for a fault: for the largest file, every test of it whose text was changed, and the ones named; for the others the
whole file.

    (from the working copy's top) python -m research.workstreams.phase_2.hook_faults <name of the run> <the copy at the earlier commit> [second]

It writes results/hook_faults_<name>.json. Six runs at a time, each one process."""
from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from research.lab import pull, results

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "results"
HARNESS, REGISTRY, LOADER, HOOK = "research/lab/harness.py", "research/lab/registry.py", "research/lab/loader.py", "research/lab/hook_set.py"
T = "tests/research/"
RUNS = T + "test_lab_harness_registry.py"
KNOWN_NULLS = [T + "test_known_null_run.py", T + "test_known_null_2_run.py", T + "test_known_null_3_run.py"]
CHECK, TAKEN, COMBINED = [T + "test_lab_registry.py"], [T + "test_lab_registered.py"], [T + "test_lab_registry_combination.py"]
TWELVE = [T + "ws_06/test_the_twelve.py"]
NOISE = [T + "test_lab_noise_file.py"]
CHANGED = "the changed tests of the largest file"
OFF = "if False:"
AT_ONCE = 6


def _named(*names: str) -> list[str]:
    return [f"{RUNS}::{name}" for name in names]


# (what is wrong, [(module, the text, the text in its place)], the tests). A text in two forms, before and after, is given as a pair of both.
FAULTS = [
    # --- a run, and its report
    ("the noise is made from another seed than the entry's", [(HARNESS, 'noise_seed=entry["noise_seed"], tier_b=True', 'noise_seed=entry["noise_seed"] + 1, tier_b=True')], [CHANGED]),
    ("Tier B's Student's bar is the 5% one", [(HARNESS, 'students_t_bar(found["n_dates_eff"] - 1, alpha=TIER_B_ALPHA)', 'students_t_bar(found["n_dates_eff"] - 1, alpha=0.05)')], [CHANGED]),
    ("the report counts one month too few", [(HARNESS, '"n": len(config.months)}', '"n": len(config.months) - 1}')], [CHANGED]),
    ("the member months are the months", [(HARNESS, '"member_months": sum(len(keys) for keys in members)}', '"member_months": len(members)}')], [CHANGED]),
    ("the report names another commit", [(HARNESS, '{"commit": working_copy.require_clean(WORKING_COPY), "clean": True}', '{"commit": working_copy.require_clean(WORKING_COPY)[::-1], "clean": True}')], [CHANGED, *KNOWN_NULLS]),
    ("a row of the report is left out", [(HARNESS, '            "by_sector": by_sector,\n', "")], [CHANGED]),
    ("the report does not say which control table", [(HARNESS, "config.controls.sha256 if from_the_table else None}", "None}")], [CHANGED]),
    ("Tier A is judged by Tier B's bars, and the other way round", [(HARNESS, 'held = ic["both_bars"] if tier == "A" else ic["tier_b"]', 'held = ic["both_bars"] if tier == "B" else ic["tier_b"]')], [CHANGED]),
    ("every verdict reads clears both bars", [(HARNESS, '"reads": CLEARS_BOTH if held["clears_both"] else NOT_SHOWN', '"reads": CLEARS_BOTH')], [CHANGED]),
    ("no verdict reads clears both bars", [(HARNESS, '"reads": CLEARS_BOTH if held["clears_both"] else NOT_SHOWN', '"reads": NOT_SHOWN')], [CHANGED]),
    ("the S&P 400's report gives a verdict too", [(HARNESS, 'if report["universe"] != JUDGED_IN_THE_SP500:\n        return None', 'if False:\n        return None')], [CHANGED, KNOWN_NULLS[1]]),
    ("the S&P 500's report gives a clause too", [(HARNESS, 'if report["universe"] == JUDGED_IN_THE_SP500:\n        return None', 'if False:\n        return None')], [CHANGED, KNOWN_NULLS[1]]),
    ("the predicted side is the other side", [(HARNESS, 'bool(mean * entry["predicted_sign"] > 0)', 'bool(mean * entry["predicted_sign"] < 0)')], [CHANGED]),
    ("the clause's 5% answer is turned round", [(HARNESS, 'out["clears_both_at_5_percent"] = ic["both_bars"]["clears_both"]', 'out["clears_both_at_5_percent"] = not ic["both_bars"]["clears_both"]')], [CHANGED]),
    ("the FDR step gets the smaller p", [(HARNESS, '"p": max(students, share)', '"p": min(students, share)')], [CHANGED]),
    ("a harness check is inside the FDR family", [(HARNESS, '"outside_the_family": entry["harness_check"]}', '"outside_the_family": False}')], [CHANGED, KNOWN_NULLS[0]]),
    ("the S&P 400's report gives the FDR step a p", [(HARNESS, 'return {**out, "p": None, "why": "the FDR', 'return {**out, "p": 1.0, "why": "the FDR')], [CHANGED]),
    ("a headline with a t is said to have none", [(HARNESS, '    if ic["t"] is not None:\n        return None\n    at =', "    at =")], [CHANGED]),
    ("a sentence loses its capitals", [(HARNESS, "return text[:1].upper() + text[1:]", "return text.capitalize()")], [CHANGED]),
    ("the 7.25% is printed as another figure", [(HARNESS, "7.25% of sticky noise clears the Student's bar alone at 21 trading days)", "7.5% of sticky noise clears the Student's bar alone at 21 trading days)")], [CHANGED]),
    ("the first table does not say where a longer hold's verdict is", [(HARNESS, 'SP400_VERDICT_BELOW = "a verdict, below"', 'SP400_VERDICT_BELOW = "no verdict"')], [CHANGED]),
    ("the written verdict does not name its level", [(HARNESS, "(Tier {verdict['tier']}, both bars at {level})", "(Tier {verdict['tier']})")], [CHANGED]),
    ("the report's stamp of the engine is empty", [(HARNESS, 'report["run"] = engine_pin.stamp()', 'report["run"] = {}')], [CHANGED, KNOWN_NULLS[2]]),
    ("a stamped report may be recorded as tested", [(HARNESS, 'report["may_be_recorded_as_tested"] = not report["alarm"]["tripped"]', 'report["may_be_recorded_as_tested"] = True')], [CHANGED]),
    ("the price-only figure is not computed", [(HARNESS, "report[\"price_only_headline\"] = _price_only_headline(at_one_step, config)", 'report["price_only_headline"] = {**_price_only_headline(at_one_step, config), "computed": False}')], [*KNOWN_NULLS]),
    ("the factor table is not used", [(HARNESS, "stats.factor_exposure(top_series, factors)", "stats.factor_exposure(top_series, None)")], [*KNOWN_NULLS]),
    # --- what a run leaves behind, and what stops the next
    ("every run is written into WS-06's folder", [(HARNESS, 'return Path("research") / "workstreams" / Path(entry["file"]).stem / "results"', 'return Path("research") / "workstreams" / "ws_06" / "results"')], [CHANGED]),
    ("evaluate writes no report", [(HARNESS, '_save(report, Path(WORKING_COPY) / results_folder(entry), runs["name"])', "pass")], [CHANGED, *KNOWN_NULLS, *NOISE]),
    ("write takes a new feature's report", [(HARNESS, 'if report.get("purpose") == NEW_FEATURE:\n        raise ValueError(f"{WRITTEN', 'if False:\n        raise ValueError(f"{WRITTEN')], [CHANGED]),
    ("a run's record does not count as a run", [(HARNESS, "count = max([count] + [int(hit.group(1)) for hit in records])", "count = max([count])")], [CHANGED]),
    ("a commit taken back is not looked for", [(HARNESS, '"log", "--all", "--reflog", "--format="', '"log", "--all", "--format="')], [CHANGED]),
    ("a run may start from an unclean working copy", [(HARNESS, "working_copy.require_clean(WORKING_COPY)", 'registry._git(Path(WORKING_COPY), "rev-parse", "HEAD")[1].strip()')],
     [CHANGED, *_named("test_a_new_features_run_from_an_unclean_working_copy_is_refused", "test_the_old_loop_evaluate_evaluate_is_refused_at_the_second_index")]),
    ("a stamp does not stop the other index", [(HARNESS, "if stamped and not registry.is_cleared(", "if False and not registry.is_cleared(")], [CHANGED]),
    ("any clearance clears any report", [(HARNESS, "registry.is_cleared(entry_id, other, relative, config.registry_folder)", "registry.clears(entry_id, other, config.registry_folder)")], [CHANGED]),
    ("a stamped report renamed is not looked at", [(HARNESS, 'rf"{re.escape(report_name(entry_id, other))}(?:_run(\\d+))?\\.json"', 'rf"{re.escape(report_name(entry_id, other))}(\\d+)?\\.json"')], [CHANGED]),
    ("a row of the noise is not saved", [(HARNESS, "config.noise_seed, kept, first=", "config.noise_seed, dict(list(kept.items())[1:]), first=")], NOISE),
    ("the noise file's digest is not of its values", [(HARNESS, 'noise_file.digest(saved["t_in_ten_thousandths"])', 'noise_file.digest({})')], NOISE),
    ("a run may start where a noise file is already", [(HARNESS, 'for name in (f"{got[\'name\']}.json", f"{got[\'name\']}.md", noise):', 'for name in (f"{got[\'name\']}.json", f"{got[\'name\']}.md"):')], NOISE),
    # --- refusals: the tests' repository, control table and settings are made another way now
    ("the controls are not held to the table", [(HARNESS, "control_table.require_the_table(config.controls, config.control_result, config.panel.universe, who=name)", "pass")],
     _named("test_a_new_features_run_whose_labs_settings_name_no_control_table_is_refused", "test_the_labs_four_copied_into_a_plain_dict_are_not_the_table_held_to_its_hash",
            "test_the_labs_four_with_one_added_or_one_taken_out_are_refused", "test_controls_read_from_another_table_than_the_one_the_result_names_are_refused",
            "test_controls_of_the_other_index_are_refused", "test_with_no_result_named_the_table_is_held_to_the_labs_own_committed_result")),
    ("the settings are not held to the files", [(HARNESS, "    _refuse_the_settings(name, wrong)\n", "")],
     _named("test_the_labs_own_settings_changed_in_place_before_the_config_is_made_are_refused", "test_a_name_the_door_refused_cannot_be_hidden_from_the_run",
            "test_a_source_that_is_not_the_labs_own_put_where_the_settings_keep_theirs_is_refused")),
    ("settings changed by hand are let through", [(HARNESS, "    _refuse_the_settings(name, _not_the_labs_own(config))", "    pass")],
     _named("test_a_setting_that_is_not_the_labs_own_is_refused_before_anything_is_computed")),
    ("a feature with too few values is run", [(HARNESS, "        _refuse_too_few_values(feature.label.id, table, config)", "        pass")],
     _named("test_a_feature_with_too_few_values_in_every_month_is_refused_and_no_run_is_used")),
    # --- the registry check and the entry a run is made from
    ("a report git does not track is let through", [(REGISTRY, 'if code != 0:\n        return "is not tracked by git"', 'if False:\n        return "is not tracked by git"')], CHECK),
    ("a report with a change not committed is let through",
     [(REGISTRY, ('if code != 0 or shown.strip():\n        return "has a change git has not committed"', 'committed_in = "HEAD" if code == 0 and not shown.strip() else _brought_by_the_merge(relative, root)'),
       ('if False:\n        return "has a change git has not committed"', 'committed_in = "HEAD"'))], CHECK),
    ("a report changed since it was added is let through",
     [(REGISTRY, ("if then_code != 0 or now_code != 0 or then.strip() != now.strip():", "if code != 0 or len(both.split()) != 2 or len(set(both.split())) != 1:"), (OFF, OFF))], CHECK),
    ("the entry's words are not held to the S&P 500 report's verdict", [(REGISTRY, "elif reads not in of_the_sp500:", "elif False:")], CHECK),
    ("the entry's words are not held to the S&P 400 report's clause", [(REGISTRY, "problems += _clause_problems(where, report, said)", "pass")], [CHANGED, *CHECK]),
    ("a stamped report nobody cleared is let through", [(REGISTRY, "    if cleared:\n        return []", "    if True:\n        return []")], CHECK),
    ("an index with no report is let through", [(REGISTRY, "    if not with_the_lead: ", "    if False: ")], CHECK),
    ("a tier, sign or seed changed since the entry was added is let through", [(REGISTRY, "if then.get(field) != entry.get(field) or type(then.get(field)) is not type(entry.get(field)):", OFF)], TAKEN),
    ("a seed another entry holds is let through", [(REGISTRY, "    if elsewhere:\n", "    if False:\n")], TAKEN),
    ("an entry in a file with an uncommitted change is let through", [(REGISTRY, 'if code != 0 or shown.strip():\n        raise NotRegistered(f"{feature_id}: {path.name} has', 'if False:\n        raise NotRegistered(f"{feature_id}: {path.name} has')], TAKEN),
    ("the lead's word is read from a file not committed",
     [(REGISTRY, ('        if held:\n            raise NotRegistered(f"{feature_id}: {path.name} holds',
                  '        if held and not (the_check_asks and _brought_by_the_merge(path.name, path.parent)):\n            raise NotRegistered(f"{feature_id}: {path.name} holds'),
       '        if False:\n            raise NotRegistered(f"{feature_id}: {path.name} holds')], [*CHECK, *TAKEN]),
    ("a member may join the combination later", [(REGISTRY, "for one in listed if one not in first_listed]", "for one in listed if False]")], COMBINED),
    ("a member may leave the combination after a run", [(REGISTRY, 'elif set(map(str, then.get("combines") or [])) != set(listed):', "elif False:")], COMBINED),
    ("a member may leave with no dated line", [(REGISTRY, "for one in first_listed if one not in listed and one not in taken]", "for one in first_listed if False]")], COMBINED),
    # --- WS-06's features, on names kept once they are loaded
    ("the loader hands over closes after the scoring day", [(LOADER, "    closes = upto(pd.concat(parts), as_of)", "    closes = pd.concat(parts)"),
                                                           (LOADER, 'frame = pd.DataFrame({"close": upto(closes, as_of)})', 'frame = pd.DataFrame({"close": closes})'),
                                                           (LOADER, "if len(handed.prices) and max(handed.prices.index) > as_of:", OFF)], TWELVE),
    ("a close a month old is new enough", [("research/lab/features/ws_06/parts.py", "STALE_DAYS = 14 ", "STALE_DAYS = 31 ")], TWELVE),
    ("the same month is read a month late", [("research/lab/features/ws_06/season.py", "parts.month_before(this_month, 11), parts.month_before(this_month, 12)", "parts.month_before(this_month, 10), parts.month_before(this_month, 11)")], TWELVE),
    ("a feature needs one close fewer than its definition", [("research/lab/features/ws_06/boll.py", "if len(window) < DAYS or", "if len(window) < DAYS - 1 or")], TWELVE),
]

ADDED = [
    ("an unfinished merge takes any file the other branch has", [(REGISTRY, "if held == staged == on_disk == 0:", "if held == 0:")], CHECK),
    ("an unfinished merge does not look at the file on disk", [(REGISTRY, "if held == staged == on_disk == 0:", "if held == staged == 0:")], CHECK),
    ("an unfinished merge does not look at what is staged", [(REGISTRY, "if held == staged == on_disk == 0:", "if held == on_disk == 0:")], CHECK),
    ("an unfinished merge is not seen", [(REGISTRY, "path.read_text(encoding=\"utf-8\").split() if code == 0", "[] if code == 0")], [*CHECK, *COMBINED]),
    ("what a merge brings is held to this branch's history", [(REGISTRY, '"--diff-filter=AR", committed_in, "--", relative)', '"--diff-filter=AR", "HEAD", "--", relative)')], CHECK),
    ("a run may read the lead's word in the middle of a merge", [(REGISTRY, "if held and not (the_check_asks and _brought", "if held and not (_brought")], CHECK),
    ("a combination a merge brings is not held to its first commit", [(REGISTRY, "for merged_in in _being_merged_in(folder):", "for merged_in in []:")], COMBINED),
    ("a red team's result files run everything", [(HOOK, "research/(workstreams|reviews)/ws_", "research/(workstreams)/ws_")], [T + "test_lab_hook_set.py"]),
    ("a red team's code runs the short set", [(HOOK, "results/[^/]+\\.(json|md)", "results/[^/]+\\.(json|md|py)")], [T + "test_lab_hook_set.py"]),
    ("a result file changed runs the short set", [(HOOK, '            if letter != "A":\n', "            if False:\n")], [T + "test_lab_hook_set.py"]),
    ("the kept run itself is handed out, and no copy", [(RUNS, "    return copy.deepcopy(kept.report)", "    return kept.report")], [CHANGED]),
    ("the kept run is not counted as one", [(RUNS, "    harness._RUNS.update(kept.counted)\n", "")], [CHANGED]),
    ("a test that changed the lab is given the kept run", [(RUNS, "    assert not replaced, ", "    assert True, ")], [CHANGED]),
    ("a made-up name itself is handed out, and no copy", [(T + "ws_06/made_up.py", "return copy.deepcopy(self._kept[of])", "return self._kept[of]")], [T + "test_kept.py"]),
]


# THE SECOND ROUND, written after the first was read (25 Dec 2026). In the first every changed test failed by some fault, but five of the
# 43 by one alone, "a row of the report is left out", which stops every run and so says little of any one test. Each has a fault of
# its own here, by the same rule, on those five tests.
SAME_KIND = _named("test_a_second_run_in_a_new_process_is_refused_by_the_record_on_disk", "test_a_second_run_of_an_entry_in_one_index_is_refused_in_the_same_process",
                   "test_in_the_sp500_the_verdict_says_the_headline_is_judged_there", "test_the_first_run_of_an_entry_says_so",
                   "test_the_sp400s_headline_table_gives_no_verdict_and_its_json_stays_as_it_is")
SECOND = [
    ("a run's files on disk are not looked at", [(HARNESS, 'on_disk = [path for path in folder.rglob("*.json")] if folder.is_dir() else []', "on_disk = []")], SAME_KIND),
    ("a second run is let through", [(HARNESS, "    if count > len(lines):", "    if False:")], SAME_KIND),
    ("the S&P 500's verdict does not say where it is judged", [(HARNESS, '"section_6_4": ASKED_OF_THE_SP500}', '"section_6_4": ""}')], SAME_KIND),
    ("a first run counts an earlier one", [(HARNESS, '"earlier_reports": count, ', '"earlier_reports": count + 1, ')], SAME_KIND),
    ("the S&P 400's first table says it gives a verdict", [(HARNESS, "In the S&P 400's report this table gives no verdict at", "In the S&P 400's report this table gives a verdict at")], SAME_KIND),
]


def tests_of(text: str) -> dict[str, str]:
    """{a test's name: its text} of a test file, its marks with it."""
    lines = text.splitlines()
    return {node.name: "\n".join(lines[min([node.lineno] + [one.lineno for one in node.decorator_list]) - 1:node.end_lineno])
            for node in ast.parse(text).body if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")}


def changed_tests(before: Path) -> list[str]:
    """The tests of the largest file whose text differs between the two copies, the new ones left out."""
    old, new = (tests_of((top / RUNS).read_text(encoding="utf-8")) for top in (before, REPO))
    return [name for name in old if name in new and old[name] != new[name]]


def _in(form, before: bool) -> str:
    return form if isinstance(form, str) else form[0 if before else 1]


def _run(top: Path, changes: list, tests: list[str], *, before: bool) -> dict:
    """{a test: whether it failed} with the changes planted, in one process, in the working copy at `top`."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        planted, xml = Path(folder) / "fault.json", Path(folder) / "out.xml"
        planted.write_text(json.dumps([[module, _in(old, before), _in(new, before)] for module, old, new in changes]), encoding="utf-8")
        env = {**os.environ, "HOOK_FAULT": str(planted), "PYTHONPATH": str(Path(__file__).resolve().parent), "PYTHONDONTWRITEBYTECODE": "1"}
        done = subprocess.run([sys.executable, "-m", "pytest", *tests, "-q", "--assert=plain", "-p", "hook_fault_plant", "-p", "no:cacheprovider",
                               f"--basetemp={Path(folder) / 'made'}", f"--junitxml={xml}"], cwd=top, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", env=env)
        said = done.stdout + done.stderr
        # A fault that could not be planted, or one that stops a module from loading at all, shows nothing about the tests.
        if done.returncode not in (0, 1) or "HOOK_FAULT:" in said or "during collection" in said:
            raise RuntimeError(f"pytest stopped ({done.returncode}): {said[-1500:]}")
        return {f"{case.get('classname').rsplit('.', 1)[-1]}::{case.get('name')}": any(part.tag in ("failure", "error") for part in case)
                for case in ET.parse(xml).getroot().iter("testcase")}


def _tests(named: list[str], changed: list[str], *, new_too: list[str] = ()) -> list[str]:
    return [one for each in named for one in ([f"{RUNS}::{name}" for name in [*changed, *new_too]] if each == CHANGED else [each])]


def judged(before: dict | None, after: dict) -> dict:
    """One fault by the rule. `before` is None for a fault planted in this copy alone."""
    fails = sorted(test for test, failed in after.items() if failed)
    if before is None:
        return {"passes": bool(fails), "fail_after": fails}
    were = sorted(test for test, failed in before.items() if failed)
    no_longer = [test for test in were if test in after and not after[test]]
    gone = [test for test in before if test not in after]
    return {"passes": bool(were and fails) and not no_longer and not gone, "fail_before": len(were), "fail_after": fails, "no_longer_fail": no_longer,
            "fail_after_alone": [test for test in fails if test in before and not before[test]], "tests_gone": gone}


def main(name: str, earlier: str, round_: str = "first") -> int:
    out, before = OUT / f"hook_faults_{name}.json", Path(earlier).resolve()
    in_both, here_alone = {"first": (FAULTS, ADDED), "second": (SECOND, [])}[round_]
    if out.exists():
        raise results.ResultExistsError(f"{out.name} is already there")
    changed = changed_tests(before)
    new = [test for test in tests_of((REPO / RUNS).read_text(encoding="utf-8")) if test not in tests_of((before / RUNS).read_text(encoding="utf-8"))]
    every = [RUNS, *KNOWN_NULLS, *CHECK, *TAKEN, *COMBINED, *TWELVE, *NOISE]
    with pull.no_network(), ThreadPoolExecutor(AT_ONCE) as pool:
        jobs = {}
        for what, changes, tests in in_both:
            jobs[what] = (pool.submit(_run, before, changes, _tests(tests, changed), before=True), pool.submit(_run, REPO, changes, _tests(tests, changed), before=False))
        for what, changes, tests in here_alone:
            jobs[what] = (None, pool.submit(_run, REPO, changes, _tests(tests, changed, new_too=new), before=False))
        clean = [pool.submit(_run, top, [], [file], before=top is before) for top in (before, REPO)
                 for file in (every if round_ == "first" else SAME_KIND)]
        faults, caught = {}, {"before": set(), "after": set()}
        for what, (was, now) in jobs.items():
            was, now = was.result() if was else None, now.result()
            faults[what] = judged(was, now)
            caught["after"] |= {re.sub(r"\[.*", "", test).split("::")[1] for test, failed in now.items() if failed}
            caught["before"] |= {re.sub(r"\[.*", "", test).split("::")[1] for test, failed in (was or {}).items() if failed}
            print(f"{'passes' if faults[what]['passes'] else 'DOES NOT PASS'}: {what}: {faults[what].get('fail_before', '-')} before, {len(faults[what]['fail_after'])} after", flush=True)
        none = [test for one in clean for test, failed in one.result().items() if failed]
    found = {"what_it_is": __doc__.split("\n\n")[0], "commit": _git("rev-parse", "HEAD"), "not_committed": [line[3:] for line in _git("status", "--porcelain").splitlines()],
             "faults": len(faults), "passes": all(one["passes"] for one in faults.values()) and not none, "fail_with_no_fault_planted": none,
             "changed_tests_of_the_largest_file": len(changed), "changed_and_failed_by_no_fault": {when: [test for test in changed if test not in names] for when, names in caught.items()},
             "each": faults}
    results.write_new(out, found)
    print({key: found[key] for key in ("faults", "passes", "fail_with_no_fault_planted", "changed_tests_of_the_largest_file", "changed_and_failed_by_no_fault")})
    return 0 if found["passes"] else 1


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:4]))
