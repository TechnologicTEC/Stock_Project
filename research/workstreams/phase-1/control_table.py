"""The control table, made ONCE (the owner, 12 Dec 2026, session 3: "the four
existing factors, scored by the engine's own code (features/existing), for
every month months_in() gives in both indexes, written once through the
results door as a control table, with the commit it was made from inside it.
run_settings hands it to every run. The incremental row regresses out those
four."). Written and committed before it is run.

SCORES ONLY. No return is read and no IC is computed, of the existing score
or of anything. No call: the whole run is inside
research.lab.pull.no_network().

WHAT IS DONE, for the S&P 500 and then the S&P 400:
    settings = run_settings.for_index(index)
    months   = settings.months_in()              discovery and validation
    source   = settings.scoring_source()         the lab's source, with the
                                                 sector profile rule
    rows     = controls.score(settings.panel(months, source=source), ...)
Every member of every month gets one row (research.lab.controls). The table
is written through the results door to panels/phase1/control_table.parquet
in the data folder, and this script's result, with the table's hash, to
results/control_table.json. Neither is written over: a second run stops
before it scores anything.

IT REFUSES an unclean working copy and writes the commit it ran from into
every row of the table and into its result.

WHAT MUST HOLD, written before the run. If either fails, the table is NOT
written, the result says what failed, and it is brought to the owner.
  a. EVERY MEMBER MONTH HAS ONE ROW: for each index, the table's rows are
     exactly the (month, key) pairs of settings.members for those months.
  b. THE SECTOR PROFILE RULE IS THE ONE WS00-H2016 WAS SCORED WITH. The rule
     was moved into the lab today (research.lab.profiles). For every key
     that is scored here and is scored in the scores file stage 1 of
     WS00-H2016 wrote for that index (panels/phase1/
     ws00_h2016_scores_<index>.parquet; scores, no return), the sector
     bucket the engine scored it on is the same. A profile has no date, so
     a key has one bucket in every month.

SHOWN BESIDE, NO PASS MARK:
  - how many member months have each factor and all four, by index and by
    year, and the months in which no name has all four (a name that lacks
    any of the four is left out of a report's incremental row);
  - on the member months that are in stage 1's scores file too (January 2016
    to August 2021 at most): how many of the four scores differ from stage
    1's. The lab's tables were fixed after stage 1 ran (the fixes of 10, 11
    and 12 Dec), so some should. Nothing is looked into here, and nothing of
    WS00-H2016 is run, read as a result, or varied: its scores file is read
    for the bucket and the four scores only.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/control_table.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

import pandas as pd  # noqa: E402

from research.lab import controls, paths, pull, results, run_settings, working_copy  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RESULTS = HERE / "results"
OUT = RESULTS / "control_table.json"
STAGE_1 = {"valuation": "f_valuation_corrected", "growth": "f_growth", "profitability": "f_profitability", "momentum": "f_momentum"}
SAME = 1e-9                                      # two scores closer than this are the same score


def stage_1_scores(index: str) -> Path:
    return paths.panels("phase1", f"ws00_h2016_scores_{index}.parquet")


def against_stage_1(table: pd.DataFrame, stage_1: pd.DataFrame) -> dict:
    """One index's rows against the scores file stage 1 of WS00-H2016 wrote for it.

    PASSES when every key scored in both was scored on the same sector bucket. Beside it, with no pass mark: on the
    member months in both, how many of each factor's scores differ (a blank in both is the same)."""
    here = table[table["status"] == "scored"].groupby("key")["sector_bucket"].agg(lambda found: sorted(set(found)))
    there = stage_1[stage_1["status"] == "scored"].groupby("key")["sector_bucket"].agg(lambda found: sorted(set(found)))
    both = sorted(set(here.index) & set(there.index))
    other = [{"key": key, "here": here[key], "stage_1": there[key]} for key in both if here[key] != there[key]]

    members = stage_1[stage_1["member"]][["month", "key", *STAGE_1.values()]]
    joined = table[["month", "key", *STAGE_1]].merge(members, on=["month", "key"], how="inner")
    differing, any_difference = {}, pd.Series(False, index=joined.index)
    for name, column in STAGE_1.items():
        ours, theirs = pd.to_numeric(joined[name], errors="coerce"), pd.to_numeric(joined[column], errors="coerce")
        differs = ~((ours.isna() & theirs.isna()) | ((ours - theirs).abs() < SAME))
        differing[name] = int(differs.sum())
        any_difference |= differs
    return {"passes": not other, "keys_scored_in_both": len(both), "keys_with_another_sector_bucket": other,
            "member_months_in_both_no_pass_mark": {
                "member_months": int(len(joined)), "first_month": str(joined["month"].min()) if len(joined) else None,
                "last_month": str(joined["month"].max()) if len(joined) else None, "differing": differing,
                "member_months_with_any_difference": int(any_difference.sum()),
                "keys_with_any_difference": sorted(set(joined[any_difference]["key"]))}}


def by_year(table: pd.DataFrame) -> dict:
    """{year: the member months, how many have all four factors, the share, and the months in which no name has all
    four}, for one index's rows."""
    every = table[list(controls.FACTORS)].notna().all(axis=1)
    out = {}
    for year, rows in table.assign(every=every).groupby(table["month"].str[:4], sort=True):
        by_month = rows.groupby("month")["every"].sum()
        out[str(year)] = {"member_months": int(len(rows)), "with_all_four": int(rows["every"].sum()), "share": float(rows["every"].mean()),
                          "months_with_no_name": int((by_month == 0).sum())}
    return out


def every_twelfth(say):
    """A `said` for controls.score that passes on one month's line in twelve: the screen gets counts, not a table."""
    seen = []

    def said(text: str) -> None:
        seen.append(text)
        if len(seen) % 12 == 0:
            say(text)
    return said


def main() -> int:
    import json
    import time

    from research.lab import engine_pin
    from research.lab0 import guard

    commit = working_copy.require_clean(REPO)
    guard.use_scratch(paths.scratch_db())
    if OUT.exists() or controls.table_path().exists():
        print(f"STOP: the control table has been made: {OUT.name} or {controls.table_path().name} is already there. Nothing is scored again.")
        return 1
    started = time.time()
    out = {"run": engine_pin.stamp(), "commit": commit, "rule": "this script's docstring, committed before the run",
           "what_this_is": "the four existing factors' scores for every member month of discovery and validation, both indexes; "
                           "no return is read and no IC is computed",
           "market_cap": controls.MARKET_CAP, "indexes": {}, "table": None}
    frames = []
    for index in run_settings.INDEXES:
        began = time.time()
        settings = run_settings.for_index(index)
        months = settings.months_in()
        source = settings.scoring_source()
        rows = controls.score(settings.panel(months, source=source), profile_source=settings.profile_rule.source,
                              said=every_twelfth(lambda text: print(f"   {text} | {round((time.time() - started) / 60, 1)} min", flush=True)))
        wanted = {(month.label, key) for month in months for key in settings.members[month.label]}
        found = list(zip(rows["month"], rows["key"]))
        every_member_month = len(found) == len(set(found)) and set(found) == wanted
        compared = against_stage_1(rows, pd.read_parquet(paths.must_exist(stage_1_scores(index))))
        scored = rows[rows["status"] == "scored"]
        out["indexes"][index] = {
            "months": {"n": len(months), "first": months[0].label, "last": months[-1].label},
            "a_every_member_month_has_one_row": {"passes": every_member_month, "member_months": len(wanted), "rows": len(found)},
            "b_the_profile_rule_is_stage_1s": compared,
            "by_year": by_year(rows),
            "profile_source_of_the_scored_rows": {str(name): int(count) for name, count in scored["profile_source"].value_counts().items()},
            "seconds": round(time.time() - began, 1)}
        frames.append(rows)
        print(f"   {index}: {len(rows)} rows, {len(scored)} scored | every member month has one row: {every_member_month} | the profile "
              f"rule is stage 1's: {compared['passes']} ({compared['keys_scored_in_both']} keys in both) | {out['indexes'][index]['seconds']} s",
              flush=True)
    table = controls.with_commit(frames, commit)
    out["summary"] = controls.summary(table)
    out["passes"] = all(one["a_every_member_month_has_one_row"]["passes"] and one["b_the_profile_rule_is_stage_1s"]["passes"]
                        for one in out["indexes"].values())
    json.dumps(out, default=str)                 # the result must be writable before the table is
    if out["passes"]:
        out["table"] = controls.write(table, controls.table_path())
    else:
        out["table_not_written"] = "a check that must hold did not: the table is not written, and no run is handed controls"
    out["seconds"] = round(time.time() - started, 1)
    results.write_new(OUT, out, default=str)     # the result is written BEFORE a line of it is printed
    guard.assert_scratch(paths.scratch_db())
    for index, counts in out["summary"].items():
        print(f"   {index}: {counts['member_months']} member months; with all four {counts['with_all_four']} "
              f"({100 * counts['share_with_all_four']:.1f}%); months where no name has all four: {len(counts['months_where_no_name_has_all_four'])}")
    print(f"   PASSES: {out['passes']} | table: {out['table']} | {out['seconds']} s | wrote {OUT.name}")
    return 0 if out["passes"] else 1


if __name__ == "__main__":
    with pull.no_network():                      # this script makes no call
        raise SystemExit(main())
