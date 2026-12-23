"""Which S&P 500 member row do the cuts change in the second measurement and
not in the first, and why? (the owner, 8 Dec 2026: "The one row: explain it before
step 1. List the row in the second run's set that is not in the first, and
say why. If it is Aspen's May 2022 hold, say so. If not, stop and bring it to
me.") Written and committed before it is run.

WHAT IS ASKED. The measurement of what the identity cuts change was made
twice on 7 Dec 2026. Its first result (results/identity_cuts_effect_run1.json,
made at commit e7c048f, ten cuts) says the cuts change 46 rows of Phase 0's
S&P 500 panel, 12 of them a true member's, and 32 of the S&P 400 panel (12).
Its second (results/identity_cuts_effect.json, made at 839c118, with Aspen cut
too) says 47 (13) and 44 (24). Both files hold counts, not rows.

SEEN BEFORE THIS WAS WRITTEN, and said so: Phase 0's S&P 500 panel holds no
row of Aspen (AZPN); its 44 rows are all in the S&P 400 panel, all a true
member's (keys and dates read on 8 Dec; no score, no return). So the
thirteenth S&P 500 member row cannot be Aspen's. Also known: the two runs do
not choose a cut name's bars the same way. The first keeps Phase 0's bars
dated inside the ruling's days. The second keeps Phase 0's bars from the
first day of the segment the lab's loader hands over that day to the key's
last own day, hands none where the lab hands none, and keeps the close as
traded only where the newest bar is kept.

WHAT IS DONE. The measurement's own code, NOT CHANGED, is run twice in this
one script and watched, as the Sirius row check did (sirius_row_check.py):
  FIRST    identity_cuts_effect.py as committed at the commit the first
           result names, read out of git into a temporary file, with
           price_pieces.csv as committed there (the one table of the lab that
           has changed since; Aspen's two rows).
  SECOND   identity_cuts_effect.py and the tables as they stand. The script
           and the two tables must be those of the commit the second result
           names, or this script says so and stops.
Stood in for while each runs, and put back: the writing of a result file
(nothing is written by the measurement here; what it would have written is
kept); the function that makes a baseline table, watched so that the panels
it is given can be compared row by row; and, for FIRST only, where the lab
finds price_pieces.csv. Every figure is the measurement's own.

A ROW "CHANGES" on the saved panel when any of the nine compared values of
"the saved panel with the cuts" is not the saved panel's (the measurement's
own test of "the same"). Its 21-day return "is replaced" when that column
differs.

BOTH MUST HOLD, or it is a STOP and nothing is listed:
  (a) FIRST gives the first result file's tallies of changed rows on the
      saved and on the corrected panel, and its four baseline tables for
      each index.
  (b) SECOND gives the second result file's.

THEN LISTED, for each index: the rows of SECOND that are not rows of FIRST;
the rows of FIRST that are not rows of SECOND; and the rows that change both
ways with a compared value that is not the same in the two runs. For every
such row: whether it is a true member's, the day it is entered, and each
compared value that differs, as saved, as FIRST has it and as SECOND has it.

AND WHY, for every such row, from DAYS AND COUNTS ONLY (no close is
compared): Phase 0's own bars for the name up to the scoring day (how many,
the first, the last); the bars FIRST's choice leaves; the bars SECOND's
choice leaves; and whether the close as traded on the newest bar is handed
over each way. The two choices are written out again here for these rows
only, from the two versions of the measurement; the rows themselves come
from the measurement's own code.

THE ANSWER TO HIS QUESTION. "The row" is every S&P 500 true member's row in
SECOND and not in FIRST. It is "Aspen's May 2022 hold" only if there is
exactly one and it is AZPN scored on 29 April 2022 (entered 2 May 2022).
Anything else: the script says STOP, and the row and its why go to the owner
before the loader's third source is started.

THE LOCK. As the measurement: the S&P 400 panel's month entered on 2 August
2021 is dropped as the file is read; no score for a date before September
2021; no return dated before then is computed or read. No Phase 0 file is
changed. NO CALL: the whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/cuts_one_row.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import identity_cuts_effect as second_code  # noqa: E402  (starts on the scratch database)

import csv  # noqa: E402
import dataclasses  # noqa: E402
import importlib.util  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
from datetime import date  # noqa: E402

from engine import cache  # noqa: E402
from research.lab import engine_pin, loader, paths, prices, pull, results  # noqa: E402
from research.lab0 import guard, past_prices  # noqa: E402

together = second_code.together
first_shared = second_code.first                       # earlier_numbers_baseline_effect: Phase 0's shared pieces
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / "results" / "cuts_one_row.json"
FIRST_RESULT = HERE / "results" / "identity_cuts_effect_run1.json"
SECOND_RESULT = HERE / "results" / "identity_cuts_effect.json"
SCRIPT = "research/workstreams/phase-1/identity_cuts_effect.py"
PIECES = "research/workstreams/phase-1/price_pieces.csv"
RULINGS = "research/workstreams/phase-1/series_rulings.csv"
INDEXES = tuple(second_code.cover.INDEXES)
COMPARED = tuple(first_shared.COMPARED)
RETURN = "fwd_21d_total"
ASPENS_HOLD = ("AZPN", date(2022, 4, 29))


def at(commit: str, path: str) -> bytes:
    """A file as committed at `commit`, from git."""
    return subprocess.run(["git", "show", f"{commit}:{path}"], check=True, capture_output=True, cwd=REPO).stdout


def same_text(one: bytes, other: bytes) -> bool:
    """Two files hold the same lines (a line ending is not a difference)."""
    return one.replace(b"\r\n", b"\n") == other.replace(b"\r\n", b"\n")


def changed_rows(saved, with_the_cuts) -> dict[tuple, dict]:
    """{(name, the day it is scored on): what the row holds with the cuts} for every row whose nine
    compared values are not the saved panel's."""
    out = {}
    for before, after in zip(saved.to_dict("records"), with_the_cuts.to_dict("records")):
        if (before["key"], before["date"]) != (after["key"], after["date"]):
            raise SystemExit("the saved panel and the panel with the cuts are not in the same order")
        columns = [column for column in COMPARED if not together.same(before[column], after[column])]
        if columns:
            out[(after["key"], after["date"])] = {
                "member": bool(after["in_D"]), "entry": after["entry"], "columns": columns,
                "saved": {column: before[column] for column in COMPARED}, "values": {column: after[column] for column in COMPARED},
                "return_replaced": not together.same(before[RETURN], after[RETURN])}
    return out


def watched(module, pieces_path: Path | None) -> tuple[dict, dict, dict]:
    """(what the measurement would have written, {index: rows changed on the saved panel},
    {index: rows changed on the corrected panel}) from one run of `module.main`."""
    frames, kept = [], []
    real_table, real_write, real_files = first_shared.table, results.write_new, prices.default_files

    def watched_table(frame):
        frames.append(frame.copy())
        return real_table(frame)

    first_shared.table = watched_table
    results.write_new = lambda _path, data, **_: kept.append(data)
    if pieces_path is not None:
        prices.default_files = lambda: dataclasses.replace(real_files(), pieces=pieces_path)
    try:
        code = module.main()
    finally:
        first_shared.table, results.write_new, prices.default_files = real_table, real_write, real_files
    # the corrections-together measurement inside it is given two panels an index first; the four an index of the
    # baselines (saved, saved with the cuts, every correction, every correction with the cuts) come last
    wanted = 4 * len(INDEXES)
    if code != 0 or not kept or len(frames) < wanted:
        raise SystemExit(f"the measurement did not finish (exit {code}, {len(frames)} panels seen): nothing is compared")
    last = frames[-wanted:]
    saved = {index: changed_rows(last[4 * n], last[4 * n + 1]) for n, index in enumerate(INDEXES)}
    corrected = {index: changed_rows(last[4 * n + 2], last[4 * n + 3]) for n, index in enumerate(INDEXES)}
    return json.loads(json.dumps(kept[-1], default=str)), saved, corrected


def tally(rows: dict) -> dict:
    return {index: {"rows": len(found), "members_rows": sum(row["member"] for row in found.values())} for index, found in rows.items()}


def as_filed(result: dict) -> dict:
    """The parts of a measurement's result that (a) and (b) hold against its result file."""
    part = result["part_3_the_baselines"]
    return {"saved": part["rows_changed_on_the_saved_panel"], "corrected": part["rows_changed_on_the_corrected_panel"], "tables": part["tables"]}


def ties(result: dict, filed: dict, saved: dict, corrected: dict) -> bool:
    """The run gives the result file's figures, and the rows counted here are the rows it counted."""
    mine, theirs = as_filed(result), as_filed(filed)
    counted = all(tally(saved)[index][part] == mine["saved"][index].get(part, 0)
                  and tally(corrected)[index][part] == mine["corrected"][index].get(part, 0)
                  for index in INDEXES for part in ("rows", "members_rows"))
    return mine == theirs and counted


def phase0_days(key: str, past: dict) -> list[date]:
    """The days of the bars Phase 0 scored the name on. Read from the store or from Phase 0's saved file:
    never through a call that can fetch."""
    if key in past:
        frame = past_prices.cached_bars(key, paths.raw("alpaca", "past_members"), lambda: (_ for _ in ()).throw(
            RuntimeError(f"{key}: bars not on disk")))[0]
        return [second_code.the_day(day) for day in frame.index]
    return [row["date"] for row in cache.get_price_history(key, "alpaca", first_shared.PRICES_FROM, first_shared.PRICES_TO)]


def why(key: str, as_of: date, past: dict, rulings: dict, files: prices.Files) -> dict:
    """What each run's choice of bars leaves for one name on one scoring day. Days and counts only."""
    days = [day for day in phase0_days(key, past) if day <= as_of]

    def said(kept_days: list[date], raw_close_handed: bool) -> dict:
        return {"bars": len(kept_days), "first": kept_days[0].isoformat() if kept_days else None,
                "last": kept_days[-1].isoformat() if kept_days else None, "close_as_traded_handed": raw_close_handed}

    # FIRST (e7c048f, cut_bars_of): Phase 0's bars dated inside the ruling's days; the loader then reads the close as
    # traded on the newest bar left, whatever its day
    cut = second_code.bounds(rulings[key]) if key in rulings else {"not_before": None, "not_after": None}
    one = [day for day in days if second_code.kept(day, cut)]
    # SECOND (839c118, WithTheCuts.name): from the first day of the segment the lab's loader hands over to the key's
    # last own day; none where the lab hands none; the close as traded only where the newest of Phase 0's bars is kept
    lab_days = second_code.handed_days(prices.stretches_for(key, files), as_of)
    own = [day for day, _, _ in prices.own_bars(key, files)]
    if not days:
        two, two_raw = [], False
    elif not lab_days:
        two, two_raw = [], False
    else:
        keep = [lab_days[0] <= day <= own[-1] for day in days]
        two = [day for day, kept_ in zip(days, keep) if kept_]
        two_raw = True if all(keep) else bool(two) and keep[-1]
    return {"phase_0s_bars_up_to_the_day": said(days, bool(days)), "the_ruling": {k: (v.isoformat() if v else None) for k, v in cut.items()},
            "first_run_leaves": said(one, bool(one)), "second_run_leaves": said(two, two_raw),
            "the_labs_segment_that_day": {"bars": len(lab_days), "first": lab_days[0].isoformat() if lab_days else None,
                                          "last": lab_days[-1].isoformat() if lab_days else None},
            "the_keys_last_own_day": own[-1].isoformat() if own else None}


def main() -> int:
    first_file = json.loads(FIRST_RESULT.read_text(encoding="utf-8"))
    second_file = json.loads(SECOND_RESULT.read_text(encoding="utf-8"))
    first_commit, second_commit = first_file["run"]["repo_commit"], second_file["run"]["repo_commit"]
    for path in (SCRIPT, PIECES, RULINGS):
        if not same_text((REPO / path).read_bytes(), at(second_commit, path)):
            print(f"STOP: {path} as it stands is not the file of {second_commit[:7]}, which the second result names.")
            return 2
    if not same_text(at(first_commit, RULINGS), at(second_commit, RULINGS)):
        print("STOP: series_rulings.csv differs between the two commits; this script stands in for price_pieces.csv only.")
        return 2

    with tempfile.TemporaryDirectory() as folder:
        code_path, pieces_path = Path(folder) / "identity_cuts_effect_first.py", Path(folder) / "price_pieces_first.csv"
        code_path.write_bytes(at(first_commit, SCRIPT))
        pieces_path.write_bytes(at(first_commit, PIECES))
        spec = importlib.util.spec_from_file_location("identity_cuts_effect_first", code_path)
        first_code = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(first_code)
        print(f"FIRST: the measurement of {first_commit[:7]}, price_pieces.csv as committed there", flush=True)
        first_result, first_saved, first_corrected = watched(first_code, pieces_path)
    print(f"\nSECOND: the measurement as it stands ({second_commit[:7]})", flush=True)
    second_result, second_saved, second_corrected = watched(second_code, None)

    a = ties(first_result, first_file, first_saved, first_corrected)
    b = ties(second_result, second_file, second_saved, second_corrected)
    result = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
              "the_first_result": {"file": FIRST_RESULT.name, "commit": first_commit},
              "the_second_result": {"file": SECOND_RESULT.name, "commit": second_commit},
              "rows_changed_on_the_saved_panel": {"first": tally(first_saved), "second": tally(second_saved)},
              "rows_changed_on_the_corrected_panel": {"first": tally(first_corrected), "second": tally(second_corrected)},
              "a_the_first_run_gives_the_first_results_figures": a, "b_the_second_run_gives_the_second_results_figures": b,
              "values_compared_a_row": list(COMPARED)}
    if not (a and b):
        result["listed"] = "nothing: (a) and (b) did not both hold"
        results.write_new(OUT, result, default=str)
        guard.assert_scratch(paths.scratch_db())
        print(f"(a) {a} | (b) {b}\nSTOP: a run made again does not give its own result file's figures. Nothing is listed.")
        return 2

    files = prices.default_files()
    with open(files.rulings, encoding="utf-8", newline="") as handle:
        rulings = {row["key"]: row for row in csv.DictReader(handle)}
    past = {row["key"]: row for row in second_code.cover.rows_of(HERE.parent / "ws-00" / "past_members.csv") if row["status"] == "ok"}

    def listed(panel: str, one: dict, two: dict) -> dict:
        out = {}
        for index in INDEXES:
            only_second = sorted(set(two[index]) - set(one[index]))
            only_first = sorted(set(one[index]) - set(two[index]))
            both_differ = sorted(pair for pair in set(one[index]) & set(two[index])
                                 if any(not together.same(one[index][pair]["values"][c], two[index][pair]["values"][c]) for c in COMPARED)
                                 or one[index][pair]["return_replaced"] != two[index][pair]["return_replaced"])

            def row(pair, where: str) -> dict:
                key, day = pair
                got = (two if where != "first" else one)[index][pair]
                other = (one if where != "first" else two)[index].get(pair)
                first_values = (one[index][pair]["values"] if pair in one[index] else got["saved"])
                second_values = (two[index][pair]["values"] if pair in two[index] else got["saved"])
                differing = [c for c in COMPARED if not together.same(first_values[c], second_values[c])]
                return {"key": key, "scored_on": day.isoformat(), "entry": second_code.the_day(got["entry"]).isoformat(), "member": got["member"],
                        "values_that_differ_between_the_runs": {c: {"saved": got["saved"][c], "first": first_values[c], "second": second_values[c]}
                                                                for c in differing},
                        "return_replaced": {"first": bool(one[index][pair]["return_replaced"]) if pair in one[index] else False,
                                            "second": bool(two[index][pair]["return_replaced"]) if pair in two[index] else False},
                        "in_the_other_run": other is not None, "why": why(key, day, past, rulings, files)}

            out[index] = {"only_in_the_second": [row(pair, "second") for pair in only_second],
                          "only_in_the_first": [row(pair, "first") for pair in only_first],
                          "in_both_with_a_value_that_differs": [row(pair, "both") for pair in both_differ],
                          "by_name_only_in_the_second": sorted({pair[0] for pair in only_second}),
                          "by_name_only_in_the_first": sorted({pair[0] for pair in only_first})}
        return out

    result["on_the_saved_panel"] = listed("saved", first_saved, second_saved)
    result["on_the_corrected_panel"] = listed("corrected", first_corrected, second_corrected)
    the_rows = [row for row in result["on_the_saved_panel"]["sp500"]["only_in_the_second"] if row["member"]]
    aspens = len(the_rows) == 1 and (the_rows[0]["key"], the_rows[0]["scored_on"]) == (ASPENS_HOLD[0], ASPENS_HOLD[1].isoformat())
    result["the_row"] = the_rows
    result["it_is_aspens_may_2022_hold"] = aspens
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())

    print(f"\n(a) the first run gives the first result's figures: {a} | (b) the second run gives the second result's: {b}")
    for panel in ("on_the_saved_panel", "on_the_corrected_panel"):
        for index in INDEXES:
            got = result[panel][index]
            print(f"{panel} {index}: only in the second {len(got['only_in_the_second'])} {got['by_name_only_in_the_second']} | "
                  f"only in the first {len(got['only_in_the_first'])} {got['by_name_only_in_the_first']} | "
                  f"in both with a value that differs {len(got['in_both_with_a_value_that_differs'])}")
            for part in ("only_in_the_second", "only_in_the_first", "in_both_with_a_value_that_differs"):
                for row in got[part]:
                    if row["key"] == ASPENS_HOLD[0] and part == "only_in_the_second":
                        continue                        # Aspen's rows are in the result file; one line an index is printed below
                    print(f"   {part}: {row['key']} scored {row['scored_on']} entered {row['entry']} member {row['member']} | "
                          f"{row['values_that_differ_between_the_runs']} | return replaced {row['return_replaced']}")
                    print(f"      why: {row['why']}")
            aspen = [row["scored_on"] for row in got["only_in_the_second"] if row["key"] == ASPENS_HOLD[0]]
            if aspen:
                print(f"   AZPN only in the second: {len(aspen)} rows, scored {aspen[0]} to {aspen[-1]}")
    print(f"\nTHE ROW (S&P 500, a true member's, in the second and not the first): "
          f"{[(row['key'], row['scored_on']) for row in the_rows]}")
    print(f"IT IS ASPEN'S MAY 2022 HOLD: {aspens}" + ("" if aspens else "  -> STOP: bring the row and its why to the owner before the loader's third source."))
    print(f"wrote {OUT.name}")
    return 0 if aspens else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
