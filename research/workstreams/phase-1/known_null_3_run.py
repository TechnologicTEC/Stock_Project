"""A third known-null feature through the FINISHED harness, ONCE, on both
indexes, to see the finished report (registry phase-1.yaml,
harness_checks_added_14_dec_2026_session_c2, P1-KNOWN-NULL-3;
research/CHANGELOG.md, 14 Dec 2026, session C2). Written and committed before
it is run. The owner, 14 Dec 2026, for session C2: "the new harness check,
registered, then run once from a fresh worktree on the finished code".

A CHECK OF THE HARNESS, not a test of a signal. It is registered as a harness
check: outside the FDR family and the count of tests.

WHY A THIRD ONE. P1-KNOWN-NULL-2 ran on 12 Dec 2026, before the audit's fixes
of 14 Dec (sessions B1, B2 and C1: the commit of a clean working copy in the
report, one report per entry named by the harness, the price-only figure, the
names the price door refused, the Config exactly what run_settings makes).
This is the first report made by the harness as those fixes left it.

THE FEATURE (the skill's step 3): sticky noise, one number a name, held for
the whole period. For each index, research.lab.calibration.draw from the
entry's own feature seed, its sticky part, feature 0, for the run's months
and that index's members of them. The seed is READ FROM THE ENTRY: it is not
written here. The Label's id and sign are the entry's. The feature reads no
price, no filing and no return.

THE RUN (the skill's steps 6 and 7, as written there), for the S&P 500 and
then the S&P 400:
    settings = run_settings.for_index(index)
    config = settings.config(settings.months_in(), purpose="new_feature",
                             source=settings.source())
    report = harness.evaluate(feature, config)
    harness.write(report, folder)
Nothing else is passed, and no name is given: the harness names each report
P1-KNOWN-NULL-3_<index>. A summary of both goes to
results/known_null_3_run.json. Nothing is written over.

THE SUMMARY SAYS, PART BY PART, WHETHER EACH REPORT HOLDS WHAT THE FIXES OF
14 DEC BUILT (`finished_parts`, the list the entry wrote before the run), and,
metric by metric, whether the ten metrics of Section 6.2 are filled (the
summary of P1-KNOWN-NULL-2's script, `known_null_2_run.summary`, unchanged).
It judges no figure.

IT REFUSES an unclean working copy (and so does the harness, which writes the
commit into each report). It is run from a fresh git worktree, on the scratch
database. No call of any kind: the whole run is inside
research.lab.pull.no_network().

WHATEVER IT READS, the two reports are brought to the owner as they are and the
script is not run again.

CHANGED 14 DEC 2026, SESSION C3, ON THE OWNER'S WORD: "Each index is a run of its
own. The run script takes the index; the session runs it for the S&P 500,
commits that report (the hook is the check), then runs it for the S&P 400
and commits that." The script as it ran on 14 Dec at 3:30pm, both indexes in
one run, is at commit ef33841: it wrote the S&P 500's report (282a0c1) and
was refused at the S&P 400 (an unclean working copy). It now takes one index
and writes that index's summary, results/known_null_3_run_<index>.json. On
his word the S&P 400 runs once by these steps; the S&P 500 has its report
and is not run again (the harness refuses it: one report per entry and
index).

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/known_null_3_run.py sp400
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for _where in (str(REPO), str(HERE)):
    if _where not in sys.path:
        sys.path.insert(0, _where)

import yaml  # noqa: E402

import known_null_2_run as earlier  # noqa: E402  (its summary, ten_metrics and headline, as they ran on 12 Dec)
from research.lab import calibration, harness, paths, pull, registry, results, run_settings, working_copy  # noqa: E402
from research.lab.features.interface import Feature, Label  # noqa: E402

RESULTS = HERE / "results"
ENTRY_ID = "P1-KNOWN-NULL-3"
ENTRYS_FILE = "phase-1.yaml"
STEP = 21
PARTS = ("4.4 the commit of a clean working copy", "4.5 its own name, run 1", "1.2 the price-only figure beside the headline",
         "4.6 the names the price door refused", "6.4 the incremental row's coverage beside the headline's",
         "6.2 the four controls from the lab's control table", "6.2 the months with too few names", "Tier B's bar, made in the run",
         "the verdict at the registered tier, or the S&P 400's clause", "the engine's stamp")


def index_from(argv: list) -> str:
    """The one index this run is for, from the command line (the owner, 14 Dec 2026: "The run script takes the index").
    Anything but one known index stops the run before anything is read."""
    if len(argv) != 1 or argv[0] not in run_settings.INDEXES:
        raise SystemExit(f"give one index, one of {', '.join(run_settings.INDEXES)}: each index is a run of its own "
                         f"(the owner, 14 Dec 2026); given {argv!r}")
    return argv[0]


def out_for(index: str) -> Path:
    """The summary file of one index's run."""
    return RESULTS / f"known_null_3_run_{index}.json"


def the_entry() -> dict:
    """The feature's registry entry, read from the working copy's own registry file."""
    data = yaml.safe_load((registry.FOLDER / ENTRYS_FILE).read_text(encoding="utf-8"))
    found = [entry for block in data.values() if isinstance(block, list) for entry in block
             if isinstance(entry, dict) and entry.get("id") == ENTRY_ID]
    if len(found) != 1:
        raise ValueError(f"{ENTRYS_FILE} holds {len(found)} entries with the id {ENTRY_ID}")
    return found[0]


def known_null(labels: list, members: dict) -> Feature:
    """THE KNOWN-NULL FEATURE for one index: one number a name, held in every month (the calibration's sticky draw
    from the entry's feature seed, feature 0), under the entry's own Label.

    labels    the run's months, in calendar order
    members   {month label: the index's members that month}"""
    entry = the_entry()
    drawn = calibration.draw(entry["feature_seed"], 1, labels, members)
    label = Label(id=ENTRY_ID, workstream="phase-1", inputs=("random numbers",),
                  lag_rule="none: pure noise, one number a name, drawn before any return is read",
                  expected_sign=entry["predicted_sign"], literature_ref=f"none: a check of the harness (registry {ENTRYS_FILE}, {ENTRY_ID})")
    return Feature(label, calibration.feature(drawn, "sticky", 0).compute)


def finished_parts(report: dict, text: str, commit: str, files: tuple) -> dict:
    """{part: {"holds": whether the report holds it, and what was looked at}}, in the order the entry wrote them
    before the run: what the fixes of 14 Dec 2026 built into a new feature's report, read in its JSON and, where the
    Markdown is meant to say it, in its Markdown (`text`). It judges no figure.

    commit   the commit the run was made from (this script's own clean working copy)
    files    (the JSON, the Markdown) harness.write saved"""
    feature_id, universe = report["feature"]["id"], report["universe"]
    name = f"{feature_id}_{universe}"
    at_one_step = report["by_horizon"][STEP]
    copy = report.get("working_copy") or {}
    runs = report.get("one_report_per_entry") or {}
    price_only = report.get("price_only_headline") or {}
    refused = report.get("names_the_door_refused") or {}
    incremental = at_one_step["incremental"]
    controls = report.get("controls") or {}
    few = report["coverage"].get("too_few_names")
    tier_b = (report.get("calibration") or {}).get("tier_b") or {}
    verdict, clause, fdr = report.get("verdict_at_the_registered_tier"), report.get("the_sp400s_clause"), report.get("fdr_input")
    stamp = report.get("run") if isinstance(report.get("run"), dict) else {}
    found = [
        {"holds": copy == {"commit": commit, "clean": True} and f"Run from commit {commit}" in text, "working_copy": copy or None},
        {"holds": runs.get("name") == name and runs.get("this_run") == 1 and [path.name for path in files] == [f"{name}.json", f"{name}.md"]
                  and f"Run 1 of {feature_id} in the {universe}" in text,
         "name": runs.get("name"), "this_run": runs.get("this_run"), "files": [path.name for path in files]},
        {"holds": price_only.get("computed") is True and price_only.get("mean") is not None and price_only.get("t") is not None
                  and price_only.get("verdict") == harness.NO_VERDICT and "Price-only, beside the total-return headline" in text,
         "mean": price_only.get("mean"), "t": price_only.get("t"), "dates": price_only.get("n_dates"),
         "names_the_price_only_door_refused": len(price_only.get("names_the_door_refused") or {})},
        {"holds": isinstance(refused.get("names"), dict) and refused.get("other_reasons") == 0,
         "names": None if refused.get("names") is None else len(refused["names"]), "no_price_file": refused.get("no_price_file"),
         "other_reasons": refused.get("other_reasons")},
        {"holds": isinstance(incremental.get("measured_on"), dict) and isinstance(incremental.get("the_headline_is_measured_on"), dict)
                  and "; the headline on " in text,
         "incremental": incremental.get("measured_on"), "headline": incremental.get("the_headline_is_measured_on")},
        {"holds": controls.get("from_the_labs_control_table") is True and bool(controls.get("table_sha256")) and len(controls.get("names") or []) == 4,
         "names": controls.get("names"), "table_sha256": controls.get("table_sha256")},
        {"holds": isinstance(few, dict) and isinstance(few.get("months"), list), "too_few_names": few},
        {"holds": tier_b.get("asked") is True and at_one_step["ic"].get("tier_b") is not None, "noise_features": tier_b.get("noise_features")},
        {"holds": (verdict is not None and clause is None and fdr is not None) if universe == "sp500" else (clause is not None and verdict is None),
         "verdict": verdict, "clause": clause},
        {"holds": bool(stamp.get("engine_tree")), "engine_tree": stamp.get("engine_tree")},
    ]
    return dict(zip(PARTS, found))


def main(index: str) -> int:
    from research.lab import engine_pin
    from research.lab0 import guard

    commit = working_copy.require_clean(REPO)
    guard.use_scratch(paths.scratch_db())
    out_path = out_for(index)
    out = {"run": engine_pin.stamp(), "commit": commit, "entry": ENTRY_ID, "index": index,
           "rule": "the registry entry and this script's docstring, both committed before the run",
           "what_this_is": "a check of the harness on one known-null feature: the finished report, part by part, and the ten metrics of Section "
                           "6.2; a harness check, outside the FDR family; one index a run (the owner, 14 Dec 2026)",
           "indexes": {}}
    began = time.time()
    settings = run_settings.for_index(index)
    months = settings.months_in()
    feature = known_null([month.label for month in months], {month.label: settings.members[month.label] for month in months})
    config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source())
    ready = time.time() - began
    evaluating = time.time()
    report = harness.evaluate(feature, config)
    in_evaluate = time.time() - evaluating
    writing = time.time()
    files = harness.write(report, RESULTS)
    where = {"making the settings and the config": round(ready, 1), "seconds_in_evaluate": round(in_evaluate, 1),
             "writing the report": round(time.time() - writing, 1)}
    found = out["indexes"][index] = earlier.summary(report, settings, time.time() - began, files, where)
    parts = found["the_finished_report"] = finished_parts(report, files[1].read_text(encoding="utf-8"), commit, files)
    found["price_only_headline"] = report["price_only_headline"]
    found["every_part_held"] = all(one["holds"] for one in parts.values())
    missing = [name for name, one in parts.items() if not one["holds"]]
    print(earlier.headline(index, found) + f"; every part held: {'yes' if not missing else 'NO, missing: ' + '; '.join(missing)}", flush=True)
    out = {**out, "seconds": round(time.time() - began, 1)}
    results.write_new(out_path, harness._plain(out), default=str)       # every key and date as text, as harness.write writes a report
    guard.assert_scratch(paths.scratch_db())
    print(f"   {index}: {out['seconds']} s | wrote {out_path.name}")
    return 0


if __name__ == "__main__":
    chosen = index_from(sys.argv[1:])
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main(chosen))
