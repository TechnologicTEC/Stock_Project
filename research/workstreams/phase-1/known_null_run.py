"""The known-null feature through the harness, ONCE, on both indexes: the
first run through the evaluate-factor skill (registry phase-1.yaml,
harness_checks_added_12_dec_2026, P1-KNOWN-NULL; research/CHANGELOG.md, 12
Dec 2026, session 2). Written and committed before it is run. The owner, 12 Dec
2026: "The first run through the skill, from a fresh worktree: one registered
known-null feature (pure noise, registered as a harness check, outside the
FDR family), on both indexes. It should read "not shown"; by chance it won't
1 time in 20. Either way, bring me the report and do not run it again."

A CHECK OF THE HARNESS, not a test of a signal. It is registered as a harness
check: outside the FDR family and the count of tests.

THE FEATURE (the skill's step 3): sticky noise, one number a name, held for
the whole period. For each index, research.lab.calibration.draw from the
entry's own feature seed, its sticky part, feature 0, for the run's months
and that index's members of them. The seed is READ FROM THE ENTRY: it is not
written here. The Label's id and sign are the entry's. The feature reads no
price, no filing and no return.

THE RUN (the skill's step 6, as written there), for the S&P 500 and then the
S&P 400:
    settings = run_settings.for_index(index)
    config = settings.config(settings.months_in(), purpose="new_feature",
                             source=settings.source())
    report = harness.evaluate(feature, config)
Nothing else is passed. The harness reads the entry by the Label's id and
takes the tier, the predicted sign and the noise seed from it; it makes Tier
B's bar; the report gives the verdict at the registered tier. The months are
discovery and validation, January 2016 to May 2024. The holds are the lab's
four. There are no controls, because the skill's call gives none.

Each report is saved with harness.write (the skill's step 7) as
results/known_null_<index>.json and .md, and a summary of both, with the
seconds each index took, as results/known_null_run.json. Nothing is written
over: a second run stops at the first file that is already there.

IT REFUSES an unclean working copy and writes the commit it ran from into its
summary. It is run from a fresh git worktree. No call of any kind: the whole
run is inside research.lab.pull.no_network().

WHATEVER IT READS, the report is brought to the owner as it is and the script is
not run again.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/known_null_run.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

import yaml  # noqa: E402

from research.lab import calibration, harness, paths, pull, registry, results, run_settings, working_copy  # noqa: E402
from research.lab.features.interface import Feature, Label  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RESULTS = HERE / "results"
OUT = RESULTS / "known_null_run.json"
ENTRY_ID = "P1-KNOWN-NULL"
ENTRYS_FILE = "phase-1.yaml"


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


def summary(report: dict, settings, seconds: float, files: tuple) -> dict:
    """What the screen and the summary file get of one index's report: its verdict, the rows the tiers read by their
    sign, the FDR step's input, and what the run took. Every figure is the report's own."""
    step = 21
    part = report["by_horizon"][step]
    ic = part["ic"]
    return {
        "report": [path.name for path in files],
        "registered": report["registered"],
        "verdict_at_the_registered_tier": report["verdict_at_the_registered_tier"],
        "fdr_input": report["fdr_input"],
        "headline_at_21_trading_days": {"mean_ic": ic["mean"], "t": ic["t"], "dates": ic["n_dates"], "independent_dates": ic["n_dates_eff"],
                                         "students_bar": ic["t_bar"], "both_bars_at_5_percent": ic["both_bars"], "tier_b": ic["tier_b"]},
        "sign_rows": {name: {"mean_ic": row["mean"], "dates": row["n_dates"], "holds": row["sign"]["holds"]}
                      for name, row in part["by_split"].items() if "sign" in row},
        "incremental": part["incremental"],
        "fixed_offset_verdicts": {hold: {"t": one["ic"]["non_overlapping"]["by_offset"][one["ic"]["non_overlapping"]["fixed_offset"]]["t"],
                                         "clears_both": one["ic"]["non_overlapping"]["by_offset"][one["ic"]["non_overlapping"]["fixed_offset"]]["significant"]}
                                  for hold, one in report["by_horizon"].items()
                                  if (one["ic"].get("non_overlapping") or {}).get("both_bars")},
        "mean_ic_by_hold": report["ic_decay"],
        "months": {hold: one["months"] for hold, one in report["by_horizon"].items()},
        "coverage": report["coverage"]["all"],
        "stamp": report["stamp"], "may_be_recorded_as_tested": report["may_be_recorded_as_tested"],
        "over_spy_at_21": part["top_quintile"]["over_spy"], "factor_exposure_computed": bool(report["factor_exposure"].get("computed")),
        "names_the_door_refused": dict(settings.not_loaded),
        "seconds": round(seconds, 1)}


def main() -> int:
    import time

    from research.lab import engine_pin
    from research.lab0 import guard

    commit = working_copy.require_clean(REPO)
    guard.use_scratch(paths.scratch_db())
    started = time.time()
    out = {"run": engine_pin.stamp(), "commit": commit, "entry": ENTRY_ID, "rule": "the registry entry and this script's docstring, both committed before the run",
           "what_this_is": "a check of the harness on one known-null feature; a harness check, outside the FDR family; run once",
           "indexes": {}}
    for index in run_settings.INDEXES:
        began = time.time()
        settings = run_settings.for_index(index)
        months = settings.months_in()
        feature = known_null([month.label for month in months], {month.label: settings.members[month.label] for month in months})
        config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source())
        report = harness.evaluate(feature, config)
        files = harness.write(report, RESULTS, f"known_null_{index}")
        found = out["indexes"][index] = summary(report, settings, time.time() - began, files)
        verdict = found["verdict_at_the_registered_tier"]
        print(f"   {index}: {verdict['reads'].upper()} (Tier {verdict['tier']}, both bars at {100 * verdict['level']:g}%): t {verdict['t']:.2f}, "
              f"Student's bar {verdict['students_bar']:.2f}, noise bar {verdict['noise_bar']:.2f}; mean IC "
              f"{found['headline_at_21_trading_days']['mean_ic']:+.4f} on {found['headline_at_21_trading_days']['dates']} months; "
              f"stamp {found['stamp']}; {found['seconds']} s; wrote {', '.join(found['report'])}")
    out["seconds_for_both_indexes"] = round(time.time() - started, 1)
    results.write_new(OUT, harness._plain(out), default=str)             # every key and date as text, as harness.write writes a report
    guard.assert_scratch(paths.scratch_db())
    print(f"   both indexes: {out['seconds_for_both_indexes']} s | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
