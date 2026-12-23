"""A second known-null feature through the harness, ONCE, on both indexes,
with all ten metrics of PROGRAM.md Section 6.2 filled (registry
phase-1.yaml, harness_checks_added_12_dec_2026_session_3, P1-KNOWN-NULL-2;
research/CHANGELOG.md, 12 Dec 2026, session 3). Written and committed before
it is run. The owner, 12 Dec 2026: "One new registered harness check,
P1-KNOWN-NULL-2: sticky noise, tier A, sign +1, its own id and seeds,
outside the FDR family. Run once on both indexes from a fresh worktree.
Bring me its two reports with all ten metrics filled, and the time. If one
evaluation on both indexes takes over 15 minutes, say where the time goes."

A CHECK OF THE HARNESS, not a test of a signal. It is registered as a harness
check: outside the FDR family and the count of tests.

WHY A SECOND ONE. The first known-null run (P1-KNOWN-NULL, the same day) left
three of the ten metrics empty: the skill's call handed the harness no SPY
closes, no controls and no factor table. Since session 3
research.lab.run_settings hands all three with nothing asked: the four
controls from the lab's control table, SPY's total-return closes, and the
Kenneth French factors with their download date. This run is the first
report made with them, and the first with the S&P 400's clause.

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
B's bar. The months are discovery and validation, January 2016 to May 2024.
The holds are the lab's four.

Each report is saved with harness.write (the skill's step 7) as
results/known_null_2_<index>.json and .md, and a summary of both as
results/known_null_2_run.json. Nothing is written over: a second run stops
at the first file that is already there.

THE SUMMARY SAYS, METRIC BY METRIC, WHETHER EACH OF THE TEN IS FILLED
(`ten_metrics`), and WHERE THE TIME WENT (`Stopwatch`): the seconds inside
the harness's larger steps (the returns through the door; the noise of the
rows at 21 trading days, and inside it the noise scored beyond the controls;
the noise at 63 and 126 trading days; Tier B's 20,000 noise features; the
feature's own incremental IC; the rest). The stopwatch wraps those functions
for the length of one evaluation and puts them back; it passes every
argument and answer through untouched.

IT REFUSES an unclean working copy and writes the commit it ran from into its
summary. It is run from a fresh git worktree. No call of any kind: the whole
run is inside research.lab.pull.no_network().

WHATEVER IT READS, the two reports are brought to the owner as they are and the
script is not run again.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/known_null_2_run.py
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, ".")

import yaml  # noqa: E402

from research.lab import calibration, harness, paths, placebo, pull, registry, results, returns, run_settings, stats, working_copy  # noqa: E402
from research.lab.features.interface import Feature, Label  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RESULTS = HERE / "results"
OUT = RESULTS / "known_null_2_run.json"
ENTRY_ID = "P1-KNOWN-NULL-2"
ENTRYS_FILE = "phase-1.yaml"
STEP = 21
METRICS = ("1. mean rank IC, its t, its dates and both bars", "2. IC information ratio", "3. quintile excess returns",
           "4. long-only top quintile, over the universe and over SPY", "5. IC decay across holds", "6. turnover and cost drag",
           "7. incremental value", "8. stability", "9. coverage", "10. exposure to the known factors")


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


def ten_metrics(report: dict) -> dict:
    """{metric of PROGRAM.md Section 6.2: {"filled": whether the report has it, and what was looked at}}, in the
    section's order. A metric is filled when its figure is there at every hold it is given for; nothing here judges a
    figure."""
    holds = report["by_horizon"]
    first = holds[STEP]
    ic = first["ic"]
    top = {hold: part["top_quintile"] for hold, part in holds.items()}
    inc = {hold: part["incremental"] for hold, part in holds.items()}
    exposure = report["factor_exposure"]
    turn, cover = report["turnover"], report["coverage"]
    found = [
        {"filled": ic["mean"] is not None and ic["t"] is not None and bool(ic.get("both_bars")), "dates": ic["n_dates"],
         "independent_dates": ic["n_dates_eff"], "share_positive": ic["share_positive"]},
        {"filled": ic["ic_ir_annual"] is not None},
        {"filled": all(part["quintiles"]["top_minus_bottom"] is not None for part in holds.values())},
        {"filled": all(one["over_universe"] is not None and one["over_spy"] is not None and one["dates_with_spy"] == one["n_dates"]
                       for one in top.values()),
         "dates": {hold: one["n_dates"] for hold, one in top.items()}, "dates_with_spy": {hold: one["dates_with_spy"] for hold, one in top.items()}},
        {"filled": all(mean is not None for mean in report["ic_decay"].values()), "holds": list(report["ic_decay"])},
        {"filled": turn["mean"] is not None and turn["cost_drag_pct_a_year"] is not None},
        {"filled": all(one["ic"] is not None and one["ic"]["mean"] is not None for one in inc.values()), "controls": first["incremental"]["controls"],
         "dates": {hold: (one["ic"]["n_dates"] if one["ic"] else 0) for hold, one in inc.items()}},
        {"filled": all(bool(first[part]) for part in ("by_split", "by_three_year_block", "by_market_direction", "by_sector"))
                   and first["sector_neutral"]["ic"]["mean"] is not None and first["size_neutral"]["ic"]["mean"] is not None,
         "rows": {part: len(first[part]) for part in ("by_split", "by_three_year_block", "by_market_direction", "by_sector")}},
        {"filled": cover["all"]["pct"] is not None, "with_a_value": cover["all"]["with_a_value"], "names": cover["all"]["names"]},
        {"filled": bool(exposure.get("computed")) and bool((exposure.get("source") or {}).get("downloaded_utc")),
         "factors": list(exposure.get("betas") or {}), "dates": exposure.get("n_dates"),
         "downloaded_utc": (exposure.get("source") or {}).get("downloaded_utc"), "why_not": exposure.get("why")},
    ]
    return dict(zip(METRICS, found))


class Stopwatch:
    """WHERE THE TIME GOES in one evaluation. For as long as it is open, the harness's larger steps are wrapped so that
    the seconds each takes are added up; on the way out every one is put back, whatever happened. A wrapper passes its
    arguments and its answer through untouched.

    by_step         seconds of a step the harness calls itself (they do not overlap)
    inside_a_step   seconds of a wrapped function called from inside one of those, named with the step it was in"""
    WRAPPED = ((returns, "for_members"), (placebo, "sticky_row_ts"), (placebo, "sticky_ts"), (placebo, "ics_of"), (stats, "residual"))

    def __init__(self):
        self.by_step: dict[str, float] = {}
        self.inside_a_step: dict[str, float] = {}
        self._stack: list[str] = []
        self._undo: list[tuple] = []

    @staticmethod
    def _name(function: str, kwargs: dict) -> str:
        features = (kwargs.get("blocks") or 0) * (kwargs.get("block") or 0)
        hold = kwargs.get("horizon")
        if function == "for_members":
            return "returns through the door (returns.for_members)"
        if function == "sticky_row_ts":
            return (f"the noise of the rows at {hold} trading days: the headline's, the splits' and the incremental row's "
                    f"({features} features; placebo.sticky_row_ts)")
        if function == "sticky_ts":
            if hold is not None and hold > kwargs.get("step", STEP):
                return f"the noise at a long hold, fixed offset, {hold} trading days ({features} features; placebo.sticky_ts)"
            return f"Tier B's noise at {hold} trading days ({features} features; placebo.sticky_ts)"
        if function == "ics_of":
            return f"scoring the noise {'beyond the controls' if kwargs.get('controls') else 'plain'} (placebo.ics_of)"
        return "the feature's own incremental IC (stats.residual)"

    def _wrap(self, module, function: str) -> None:
        real = getattr(module, function)

        def timed(*args, **kwargs):
            name = self._name(function, kwargs)
            outer = self._stack[-1] if self._stack else None
            self._stack.append(name)
            began = time.perf_counter()
            try:
                return real(*args, **kwargs)
            finally:
                took = time.perf_counter() - began
                self._stack.pop()
                if outer is None:
                    self.by_step[name] = self.by_step.get(name, 0.0) + took
                elif len(self._stack) == 1:               # one level down: named with the step it was in
                    inner = f"{outer} | {name}"
                    self.inside_a_step[inner] = self.inside_a_step.get(inner, 0.0) + took

        setattr(module, function, timed)
        self._undo.append((module, function, real))

    def __enter__(self):
        for module, function in self.WRAPPED:
            self._wrap(module, function)
        return self

    def __exit__(self, *exc):
        for module, function, real in reversed(self._undo):
            setattr(module, function, real)
        self._undo.clear()
        return False

    def read(self, *, total: float) -> dict:
        """What the summary holds: the seconds in the evaluation, by step, inside a step, and the rest of the harness."""
        return {"seconds_in_evaluate": round(total, 1), "by_step": {name: round(took, 1) for name, took in self.by_step.items()},
                "inside_a_step": {name: round(took, 1) for name, took in self.inside_a_step.items()},
                "the_rest_of_the_harness": round(total - sum(self.by_step.values()), 1)}


def summary(report: dict, settings, seconds: float, files: tuple, where: dict) -> dict:
    """What the screen and the summary file get of one index's report. Every figure is the report's own."""
    part = report["by_horizon"][STEP]
    ic, inc = part["ic"], part["incremental"]
    metrics = ten_metrics(report)
    return {
        "report": [path.name for path in files],
        "registered": report["registered"],
        "verdict_at_the_registered_tier": report["verdict_at_the_registered_tier"],
        "the_sp400s_clause": report["the_sp400s_clause"],
        "fdr_input": report["fdr_input"],
        "all_ten_metrics_filled": all(one["filled"] for one in metrics.values()),
        "ten_metrics": metrics,
        "headline_at_21_trading_days": {"mean_ic": ic["mean"], "t": ic["t"], "dates": ic["n_dates"], "independent_dates": ic["n_dates_eff"],
                                         "students_bar": ic["t_bar"], "both_bars_at_5_percent": ic["both_bars"], "tier_b": ic["tier_b"]},
        "sign_rows": {name: {"mean_ic": row["mean"], "dates": row["n_dates"], "holds": row["sign"]["holds"]}
                      for name, row in part["by_split"].items() if "sign" in row},
        "incremental_at_21": None if inc["ic"] is None else {
            "controls": inc["controls"], "mean_ic": inc["ic"]["mean"], "t": inc["ic"]["t"], "dates": inc["ic"]["n_dates"],
            "in_the_predicted_direction": (inc["ic"].get("sign") or {}).get("holds"), "bars_beside": inc["ic"].get("bars_beside")},
        "incremental_dates_by_hold": {hold: (one["incremental"]["ic"]["n_dates"] if one["incremental"]["ic"] else 0)
                                      for hold, one in report["by_horizon"].items()},
        "over_universe_by_hold": {hold: one["top_quintile"]["over_universe"] for hold, one in report["by_horizon"].items()},
        "over_spy_by_hold": {hold: one["top_quintile"]["over_spy"] for hold, one in report["by_horizon"].items()},
        "dates_with_spy_by_hold": {hold: one["top_quintile"]["dates_with_spy"] for hold, one in report["by_horizon"].items()},
        "factor_exposure": report["factor_exposure"],
        "fixed_offset_verdicts": {hold: {"t": one["ic"]["non_overlapping"]["by_offset"][one["ic"]["non_overlapping"]["fixed_offset"]]["t"],
                                         "clears_both": one["ic"]["non_overlapping"]["by_offset"][one["ic"]["non_overlapping"]["fixed_offset"]]["significant"]}
                                  for hold, one in report["by_horizon"].items()
                                  if (one["ic"].get("non_overlapping") or {}).get("both_bars")},
        "mean_ic_by_hold": report["ic_decay"],
        "months": {hold: one["months"] for hold, one in report["by_horizon"].items()},
        "coverage": report["coverage"]["all"],
        "stamp": report["stamp"], "may_be_recorded_as_tested": report["may_be_recorded_as_tested"],
        "names_the_door_refused": dict(settings.not_loaded),
        "seconds": round(seconds, 1), "where_the_time_went": where}


def headline(index: str, found: dict) -> str:
    """One line for the screen: the S&P 500's verdict, or the S&P 400's clause; whether all ten metrics are filled."""
    verdict, clause = found["verdict_at_the_registered_tier"], found["the_sp400s_clause"]
    if verdict:
        reads = (f"{verdict['reads'].upper()} (Tier {verdict['tier']}, both bars at {100 * verdict['level']:g}%): t {verdict['t']:.2f}, "
                 f"Student's bar {verdict['students_bar']:.2f}, noise bar {verdict['noise_bar']:.2f}")
    else:
        side = clause["on_the_predicted_side"]
        reads = f"the S&P 400's clause: on the predicted side: {'-' if side is None else 'yes' if side else 'no'}"
    empty = [name for name, one in found["ten_metrics"].items() if not one["filled"]]
    return (f"   {index}: {reads}; mean IC {found['headline_at_21_trading_days']['mean_ic']:+.4f} on "
            f"{found['headline_at_21_trading_days']['dates']} months; all ten metrics filled: "
            f"{'yes' if not empty else 'NO, empty: ' + '; '.join(empty)}; stamp {found['stamp']}; {found['seconds']} s; wrote "
            f"{', '.join(found['report'])}")


def main() -> int:
    from research.lab import engine_pin
    from research.lab0 import guard

    commit = working_copy.require_clean(REPO)
    guard.use_scratch(paths.scratch_db())
    started = time.time()
    out = {"run": engine_pin.stamp(), "commit": commit, "entry": ENTRY_ID, "rule": "the registry entry and this script's docstring, both committed before the run",
           "what_this_is": "a check of the harness on one known-null feature, with all ten metrics of Section 6.2; a harness check, outside "
                           "the FDR family; run once",
           "indexes": {}}
    for index in run_settings.INDEXES:
        began = time.time()
        settings = run_settings.for_index(index)
        months = settings.months_in()
        feature = known_null([month.label for month in months], {month.label: settings.members[month.label] for month in months})
        config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source())
        ready = time.time() - began
        with Stopwatch() as watch:
            evaluating = time.perf_counter()
            report = harness.evaluate(feature, config)
            in_evaluate = time.perf_counter() - evaluating
        writing = time.time()
        files = harness.write(report, RESULTS, f"known_null_2_{index}")
        where = {"making the settings and the config (the tables, the control table, SPY's closes, the factor files)": round(ready, 1),
                 **watch.read(total=in_evaluate), "writing the report": round(time.time() - writing, 1)}
        found = out["indexes"][index] = summary(report, settings, time.time() - began, files, where)
        print(headline(index, found), flush=True)
    out["seconds_for_both_indexes"] = round(time.time() - started, 1)
    out["all_ten_metrics_filled_in_both"] = all(one["all_ten_metrics_filled"] for one in out["indexes"].values())
    results.write_new(OUT, harness._plain(out), default=str)             # every key and date as text, as harness.write writes a report
    guard.assert_scratch(paths.scratch_db())
    print(f"   both indexes: {out['seconds_for_both_indexes']} s | all ten metrics filled in both: {out['all_ten_metrics_filled_in_both']} | "
          f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
