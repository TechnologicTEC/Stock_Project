"""Can a fresh git worktree run the harness on the real tables? (the owner, 12 Dec
2026, his point 3b: "Check that a fresh git worktree can run the harness on
the real tables: every data path resolves.") Written and committed before it
is run. A check of the tool: NO RETURN and no score is read or computed. No
call: the whole run is inside research.lab.pull.no_network().

WHY. A workstream session works in a git worktree of its own. A fresh
worktree holds the repository's files (the code, the registry, the tables of
rulings) and none of the research data (the raw downloads, the panels, the
scratch database), which is in one folder on one PC and is found through
RESEARCH_DATA_ROOT. This asks everything a harness run reads, short of a
return, to be found from such a worktree.

WHAT IS DONE, for the S&P 500 and then the S&P 400, as the evaluate-factor
skill's step 6 does it:
  1. settings = research.lab.run_settings.for_index(index): the membership
     table, the universe table, the market's trading days, the last day the
     price files cover, the months ruled to have no return.
  2. months = settings.months_in(): discovery and validation.
  3. config = settings.config(months, purpose="new_feature",
     source=settings.source()): the lab's own source is made (SEC's saved
     ticker list and the lab's tables of company numbers).
  4. EVERY member of those months is asked of the price door
     (settings.load_name), which is what a run does before any return. This
     reads closes. It computes no return.
  5. The first five members of the first and of the last of those months are
     handed over by the source (config.panel.at(as_of).name(key)): prices and
     filings as a feature would read them.
And once: the registry folder the harness reads is this working copy's own,
and git answers for it.

WITH A DATA FOLDER SET, IT PASSES when all of these hold:
  a. the working copy is clean, and its own research/data holds no panels/
     folder (so the data did not come from inside it);
  b. for each index, what the settings hold is, count for count, what
     results/run_settings_check.json holds (made in the Phase 1 working copy
     on 12 Dec 2026: days, months, months by split, member months, sectors,
     market caps, months ruled to have no return);
  c. every file and folder the settings were made from exists (each is
     listed with where it is: in the repository, or in the data folder);
  d. the price door refuses NO member name (in every earlier run of the lab
     the count of names it could not load is 0: the five results of P1-G7
     and P1-G8 and both of WS00-H2016's);
  e. the source hands over each of the names asked of it.
Shown beside, no pass mark: the names with no price file (the door gives no
stretch; a run counts their return as missing), and how long it took.

WITH NO DATA FOLDER SET (RESEARCH_DATA_ROOT empty), it must be REFUSED
LOUDLY: the settings must stop with an error that names what is missing, for
both indexes. An empty answer would look like "no data". That run writes its
own result file and passes when both indexes are refused so.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/fresh_worktree_check.py
    python research/workstreams/phase-1/fresh_worktree_check.py        (the second run: nothing set)
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull, results  # noqa: E402  (importing the lab puts the price-source guard in place)

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
DATA_SET = bool(os.environ.get(paths.ENV, "").strip())
OUT = HERE / "results" / ("fresh_worktree_check.json" if DATA_SET else "fresh_worktree_check_no_data_root.json")
EARLIER = HERE / "results" / "run_settings_check.json"


def shape(settings) -> dict:
    """What run_settings_check.json recorded for an index, made the same way (run_settings_check.shape)."""
    from research.lab import run_settings

    by_split = {name: len(settings.months_in(name)) for name in run_settings.SPLITS}
    return {"trading_days": len(settings.days), "first_day": settings.days[0].isoformat(), "last_day": settings.days[-1].isoformat(),
            "months": len(settings.months), "first_month": settings.months[0].label, "last_month": settings.months[-1].label,
            "months_by_split": by_split, "months_with_no_split": len(settings.months) - sum(by_split.values()),
            "member_months": sum(len(keys) for keys in settings.members.values()),
            "member_months_with_a_sector": len(settings.sectors), "member_months_with_a_market_cap": len(settings.market_caps),
            "months_ruled_to_have_no_return": len(settings.no_return)}


def where(path) -> dict:
    """One path the settings were made from: whether it is there, and whether it is a file of the repository or of
    the data folder. The path itself is not written down: only its place under one of the two."""
    path = Path(path).resolve()
    for name, root in (("the repository", REPO.resolve()), ("the data folder", paths.data_root().resolve())):
        if path.is_relative_to(root):
            return {"in": name, "path": path.relative_to(root).as_posix(), "exists": path.exists()}
    return {"in": "NEITHER", "path": path.name, "exists": path.exists()}


def paths_of(index: str, settings) -> list[dict]:
    from research.lab import prices, run_settings

    tables = run_settings.default_tables(index)
    files = settings.files
    found = [tables["membership"], tables["universe"], tables["market_days"], files.first, files.earlier, files.rulings, files.pieces,
             files.fixes, files.dividends_twice, files.no_list, files.dividends_of_others, files.dividends_filed,
             prices._LISTS / "no_return_months.csv", paths.raw("edgar", "company_tickers.json"),
             run_settings._TABLES.parent / "ws-00" / "past_members.csv", run_settings._TABLES / "new_members.csv",
             run_settings._TABLES / "predecessors.csv", run_settings._TABLES / "earlier_numbers.csv", run_settings._TABLES / "carried_on.csv",
             paths.raw("edgar", "companyfacts"), paths.raw("edgar_phase1", "companyfacts")]
    factors = files.spin_off_factors
    found += list(factors) if isinstance(factors, (list, tuple)) else [factors]
    return [where(path) for path in found if path is not None]


def one_index(index: str) -> dict:
    import time

    from research.lab import run_settings

    started = time.time()
    settings = run_settings.for_index(index)
    months = settings.months_in()
    source = settings.source()
    config = settings.config(months, purpose="new_feature", source=source)
    keys = sorted({key for month in months for key in settings.members[month.label]})
    no_price_file = [key for key in keys if not settings.load_name(key)]
    refused = dict(settings.not_loaded)
    handed, not_handed = 0, {}
    for month in (months[0], months[-1]):
        view = config.panel.at(month.as_of)
        for key in view.keys()[:5]:
            try:
                got = view.name(key)
                handed += 1 if got is not None else 0
                if got is None:
                    not_handed[f"{month.label} {key}"] = "the source gave nothing"
            except Exception as exc:  # noqa: BLE001  (named in the result; the check then does not pass)
                not_handed[f"{month.label} {key}"] = f"{type(exc).__name__}: {str(exc)[:140]}"
    return {"shape": shape(settings), "months_searched": len(months), "first": months[0].label, "last": months[-1].label,
            "config": {"purpose": config.purpose, "universe": config.panel.universe, "holds": list(config.horizons),
                       "registry_folder": "the working copy's own" if config.registry_folder is None else "given"},
            "paths": paths_of(index, settings), "member_names_asked_of_the_price_door": len(keys),
            "names_the_door_refused": refused, "names_with_no_price_file": len(no_price_file) - len(refused),
            "names_handed_over_by_the_source": handed, "names_the_source_did_not_hand_over": not_handed,
            "seconds": round(time.time() - started, 1)}


def main() -> int:
    import json

    from research.lab import engine_pin, registry, run_settings, working_copy
    from research.lab0 import guard

    commit = working_copy.require_clean(REPO)
    out = {"run": engine_pin.stamp(), "commit": commit, "rule": "this script's docstring, committed before the run",
           "what_this_is": "a check of the tool from a fresh git worktree; no return, no score, no call",
           "a_data_folder_is_set": DATA_SET, "this_working_copy_holds_panels_of_its_own": (REPO / "research" / "data" / "panels").exists()}

    if not DATA_SET:
        refused = {}
        for index in run_settings.INDEXES:
            try:
                run_settings.for_index(index)
                refused[index] = {"refused": False, "said": "the settings were made: NOT refused"}
            except Exception as exc:  # noqa: BLE001  (the error is the finding)
                refused[index] = {"refused": True, "error": type(exc).__name__, "names_what_is_missing": "not there" in str(exc),
                                  "said": str(exc).replace(str(REPO), "<the working copy>")[:300]}
        passes = all(one["refused"] and one["names_what_is_missing"] for one in refused.values())
        out.update({"with_no_data_folder_set": refused, "passes": passes})
        results.write_new(OUT, out, default=str)
        for index, one in refused.items():
            print(f"   {index}: refused {one['refused']} | {one.get('error')} | {one['said'][:150]}")
        print(f"PASSES (refused loudly, for both): {passes} | wrote {OUT.name}")
        return 0 if passes else 2

    guard.use_scratch(paths.scratch_db())
    earlier = json.loads(EARLIER.read_text(encoding="utf-8"))["what_the_settings_hold"]
    found = {index: one_index(index) for index in run_settings.INDEXES}
    code, _ = registry._git(registry.FOLDER, "rev-parse", "--show-toplevel")
    the_registry = {"folder_is_this_working_copys_own": registry.FOLDER.resolve().is_relative_to(REPO.resolve()),
                    "files": len(list(registry.FOLDER.glob("*.yaml"))), "git_answers_for_it": code == 0}
    holds = {
        "a_clean_and_no_panels_of_its_own": not out["this_working_copy_holds_panels_of_its_own"],
        "b_the_counts_are_run_settings_checks": {index: found[index]["shape"] == earlier[index] for index in found},
        "c_every_path_exists": {index: all(one["exists"] and one["in"] != "NEITHER" for one in found[index]["paths"]) for index in found},
        "d_the_price_door_refuses_no_name": {index: not found[index]["names_the_door_refused"] for index in found},
        "e_the_source_hands_over_every_name_asked": {index: not found[index]["names_the_source_did_not_hand_over"]
                                                    and found[index]["names_handed_over_by_the_source"] == 10 for index in found},
        "the_registry": all(the_registry.values()) and the_registry["files"] > 0}
    passes = all(all(one.values()) if isinstance(one, dict) else bool(one) for one in holds.values())
    out.update({"indexes": found, "the_registry": the_registry, "what_holds": holds, "passes": passes})
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for index, one in found.items():
        in_data = sum(path["in"] == "the data folder" for path in one["paths"])
        print(f"   {index}: {one['months_searched']} months, {one['first']} to {one['last']}; paths {len(one['paths'])} "
              f"({in_data} in the data folder), all there: {holds['c_every_path_exists'][index]}; the counts are run_settings_check's: "
              f"{holds['b_the_counts_are_run_settings_checks'][index]}; names asked of the door {one['member_names_asked_of_the_price_door']}, "
              f"refused {len(one['names_the_door_refused'])}, with no price file {one['names_with_no_price_file']}; handed over by the source "
              f"{one['names_handed_over_by_the_source']} of 10; {one['seconds']} s")
    print(f"   the registry: {the_registry}")
    print(f"PASSES: {passes} | wrote {OUT.name}")
    return 0 if passes else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
