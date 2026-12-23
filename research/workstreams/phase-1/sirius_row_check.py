"""Are the 232 rows exactly the earlier 233 less Sirius's row? (the owner, 7 Dec
2026, on the failed run 2 of P1-C3: "yes, 318 and 232 stand. The 233 was
stale; it was mine. First confirm the 232 rows are exactly the earlier 233
less Sirius's row of 30 September 2024, and nothing else differs.") Written
and committed before it is run.

SAID BEFOREHAND. The first measurement of every correction together
(results/corrections_together_effect_run1.json) saved a tally by name and not
its rows, so "the earlier 233" cannot be read from a file. They are made
again here.

WHAT IS DONE. The measurement's own code (corrections_together_effect.main,
imported, NOT CHANGED) is run twice in this one script:
  EARLIER   with the table of fixes as it stood at the commit the first
            result names (its "run.repo_commit"), read out of git into a
            temporary file;
  NOW       with the table as it stands (it must be the table of the commit
            the second result names, or the script says so and stops).
Three things of that module are stood in for while it runs, and put back:
where it finds the table of fixes; its writing of a result file (nothing is
written by it here; what it would have written is kept); and the function
that makes the baseline table, which is watched so that the panels it is
given (the saved one, then the one with the rows replaced) can be compared
row by row. Nothing else is touched, and every figure is the module's own.

A ROW "CHANGES" when any of the nine compared values of the panel with the
rows replaced is not the saved panel's (the module's own test of "the same":
both blank, the same text, or within 1e-9).

ALL OF THESE MUST HOLD:
  (a) EARLIER: 318 rows of the S&P 500 panel and 233 of the S&P 400 panel
      change; the tally of changed (name, month) pairs by name, and the
      baseline with the rows replaced, are the first result file's. That ties
      the rows made again to the measurement of 5:51pm.
  (b) NOW: 318 and 232; the tally and the baseline are the second result
      file's (results/corrections_together_effect.json).
  (c) The rows of EARLIER that are not rows of NOW are exactly one: SIRI in
      the S&P 400 panel, scored on 30 September 2024. No row of NOW is
      missing from EARLIER.
  (d) On every row that changes both ways, all nine values are the same
      EARLIER and NOW.
PASS: all four. ANYTHING ELSE: STOP, and bring the owner what differs.

Also written to the result, because a later check may need the rows and not
only their count: every changed row (index, name, the day it is scored on),
both ways, and which rows of the table of fixes differ between the two
commits.

THE LOCK. As the measurement: the S&P 400 panel's month entered on 2 August
2021 is dropped as the file is read; no score for a date before September
2021; the returns are the saved ones. No Phase 0 file is changed.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/sirius_row_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import corrections_together_effect as together  # noqa: E402  (starts on the scratch database)

import csv  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
from datetime import date  # noqa: E402

from research.lab import engine_pin, paths, prices, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "sirius_row_check.json"
FIRST_RESULT = HERE / "results" / "corrections_together_effect_run1.json"
SECOND_RESULT = HERE / "results" / "corrections_together_effect.json"
TABLE = "research/workstreams/phase-1/split_list_fixes.csv"
EXPECTED = {"earlier": {"sp500": 318, "sp400": 233}, "now": {"sp500": 318, "sp400": 232}}
THE_ONE_ROW = ("sp400", "SIRI", date(2024, 9, 30))
INDEXES = tuple(together.cover.INDEXES)
COMPARED = tuple(together.COMPARED)


def table_at(commit: str) -> bytes:
    """The table of fixes as committed at `commit`, from git."""
    return subprocess.run(["git", "show", f"{commit}:{TABLE}"], check=True, capture_output=True, cwd=HERE.parents[2]).stdout


def table_rows(content: bytes) -> dict[tuple, dict]:
    return {(row["key"], row["day"]): row for row in csv.DictReader(io.StringIO(content.decode("utf-8")))}


def changed_rows(saved, replaced) -> dict[tuple, tuple]:
    """{(name, the day it is scored on): the nine values of the replaced panel} for every row that changes."""
    out = {}
    for before, after in zip(saved.to_dict("records"), replaced.to_dict("records")):
        if (before["key"], before["date"]) != (after["key"], after["date"]):
            raise SystemExit("the saved panel and the panel with the rows replaced are not in the same order")
        if any(not together.same(before[column], after[column]) for column in COMPARED):
            out[(after["key"], after["date"])] = tuple(after[column] for column in COMPARED)
    return out


def measured(fixes_path: Path) -> tuple[dict, dict]:
    """(what the measurement would have written, {index: its changed rows}) with the table at `fixes_path`."""
    frames, kept = [], {}
    real_table, real_fixes, real_write = together.first.table, together.prices.default_fixes, together.results.write_new

    def watched_table(frame):
        frames.append(frame.copy())
        return real_table(frame)

    together.first.table = watched_table
    together.prices.default_fixes = lambda: fixes_path
    together.results.write_new = lambda _path, data, **_: kept.update(result=data)
    try:
        code = together.main()
    finally:
        together.first.table, together.prices.default_fixes, together.results.write_new = real_table, real_fixes, real_write
    if code != 0 or "result" not in kept or len(frames) != 2 * len(INDEXES):
        raise SystemExit(f"the measurement did not finish (exit {code}, {len(frames)} panels seen): nothing is compared")
    rows = {index: changed_rows(frames[2 * n], frames[2 * n + 1]) for n, index in enumerate(INDEXES)}
    return json.loads(json.dumps(kept["result"], default=str)), rows


def as_filed(result: dict) -> dict:
    """The parts of a measurement's result that (a) and (b) compare with a result file."""
    return {"tally": {key: n for key, n in result["rows_that_change_by_name"]},
            "baseline": {index: result["indexes"][index]["with_every_correction"] for index in INDEXES}}


def main() -> int:
    first_file = json.loads(FIRST_RESULT.read_text(encoding="utf-8"))
    second_file = json.loads(SECOND_RESULT.read_text(encoding="utf-8"))
    earlier_commit, second_commit = first_file["run"]["repo_commit"], second_file["run"]["repo_commit"]
    earlier_table, now_table = table_at(earlier_commit), prices.default_fixes().read_bytes()
    if table_rows(now_table) != table_rows(table_at(second_commit)):
        print(f"STOP: the table of fixes as it stands is not the table of {second_commit[:7]}, which the second result names.")
        return 2
    one, other = table_rows(earlier_table), table_rows(now_table)
    table_differs = sorted(f"{key} {day}" for key, day in set(one) | set(other) if one.get((key, day)) != other.get((key, day)))

    with tempfile.TemporaryDirectory() as folder:
        earlier_path = Path(folder) / "split_list_fixes_earlier.csv"
        earlier_path.write_bytes(earlier_table)
        print(f"EARLIER: the table of fixes of {earlier_commit[:7]}", flush=True)
        earlier_result, earlier_rows = measured(earlier_path)
    print(f"\nNOW: the table of fixes as it stands ({second_commit[:7]})", flush=True)
    now_result, now_rows = measured(prices.default_fixes())

    counts = {"earlier": {index: len(earlier_rows[index]) for index in INDEXES}, "now": {index: len(now_rows[index]) for index in INDEXES}}
    a = counts["earlier"] == EXPECTED["earlier"] and as_filed(earlier_result) == as_filed(first_file)
    b = counts["now"] == EXPECTED["now"] and as_filed(now_result) == as_filed(second_file)
    only_earlier = sorted((index, key, day) for index in INDEXES for key, day in set(earlier_rows[index]) - set(now_rows[index]))
    only_now = sorted((index, key, day) for index in INDEXES for key, day in set(now_rows[index]) - set(earlier_rows[index]))
    c = only_earlier == [THE_ONE_ROW] and not only_now
    values_differ = sorted((index, key, day) for index in INDEXES for (key, day), values in now_rows[index].items()
                           if (key, day) in earlier_rows[index]
                           and any(not together.same(x, y) for x, y in zip(earlier_rows[index][(key, day)], values)))
    d = not values_differ
    passes = a and b and c and d

    def listed(rows: dict) -> dict:
        return {index: sorted([key, day.isoformat()] for key, day in rows[index]) for index in INDEXES}

    result = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
              "the_first_result": {"file": FIRST_RESULT.name, "commit": earlier_commit},
              "the_second_result": {"file": SECOND_RESULT.name, "commit": second_commit},
              "rows_of_the_table_of_fixes_that_differ_between_the_two_commits": table_differs,
              "rows_that_change": counts, "expected": EXPECTED,
              "a_the_earlier_table_gives_the_first_results_figures": a,
              "b_the_table_as_it_stands_gives_the_second_results_figures": b,
              "rows_only_with_the_earlier_table": [[index, key, day.isoformat()] for index, key, day in only_earlier],
              "rows_only_with_the_table_as_it_stands": [[index, key, day.isoformat()] for index, key, day in only_now],
              "c_the_only_row_that_differs_is_sirius_scored_on_30_september_2024": c,
              "rows_that_change_both_ways": {index: len(set(earlier_rows[index]) & set(now_rows[index])) for index in INDEXES},
              "rows_that_change_both_ways_with_a_value_that_differs": [[index, key, day.isoformat()] for index, key, day in values_differ],
              "d_every_other_changed_row_has_the_same_nine_values": d,
              "values_compared_a_row": list(COMPARED),
              "the_rows_with_the_earlier_table": listed(earlier_rows), "the_rows_with_the_table_as_it_stands": listed(now_rows),
              "passes": passes}
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"\nrows that change: {counts} (expected {EXPECTED})")
    print(f"(a) the earlier table gives the first result's tally and baseline: {a}")
    print(f"(b) the table as it stands gives the second result's tally and baseline: {b}")
    print(f"(c) rows only with the earlier table: {only_earlier} | only with the table as it stands: {only_now} -> {c}")
    print(f"(d) rows that change both ways with a value that differs: {len(values_differ)} -> {d}")
    print(f"table rows that differ between the commits: {table_differs}")
    print(f"{'PASSES' if passes else 'DOES NOT PASS: STOP'} | wrote {OUT.name}")
    return 0 if passes else 2


if __name__ == "__main__":
    raise SystemExit(main())
