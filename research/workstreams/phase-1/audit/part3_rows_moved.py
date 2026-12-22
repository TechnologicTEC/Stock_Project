"""Phase 1 audit, part 3: what moved the re-run gates' returns. Written before
it is run, after the re-run of gate_checks.py at 00f73d9 gave P1-G7 counts
one or two away from the saved ones (18, 23, 9, 40 saved; 17, 22, 8, 38
re-run) and the P1-G3 ICs in the fourth decimal.

THE QUESTION. The saved gates ran on the lab's price tables as they stood
at their own commits; the re-run ran on the tables of 00f73d9. How many
member returns differ between the two, under which keys, and which tables
of the price door name those keys? And, for P1-G7: do the tables of its own
commit give back its saved six counts?

HOW. Run with the worktree at 00f73d9 as the current folder (every import
from it). The S&P 500 as gate_checks.World has it. "Now" is
prices.default_files(). "As at <commit>" is the same Files with each of the
door's tables read from that commit (git show; a table the commit does not
have is None) and the first N of today's spin-off factor files, N being the
number that commit's default_spin_off_factors named (1 at 9a46033 and
d6117ae, where it was one file; 6 at 7eed241, 405353c and 522426b). THE
DOOR'S CODE IS 00f73d9's in both: this is an approximation of the old
state, and the six counts below test it.

  SETTING G7/G8: the validation months, holds 21, 63 and 126 (126 for G8
  only), now against as at 9a46033 (P1-G7) and d6117ae (P1-G8).
  SETTING C4/G9/G10: the discovery and validation months, holds 21, 63 and
  126, now against as at 7eed241 (P1-C4; P1-G9 at 405353c has the same
  tables) and, at 21, as at 522426b (P1-G10).

A ROW DIFFERS when one side has a return and the other none, or the two are
more than 1e-9 apart. For each comparison: the rows that differ, by key, the
largest gap, and for each key the door's tables whose rows for it are not
the same at the two commits.

P1-G7's SIX COUNTS are made again on the tables as at 9a46033 from the
registered seed 20261204 (the same one draw the gate made; a reproduction,
no new number of any test), with calibration.summaries and counts, and set
beside the saved counts and the re-run's.

No call: the run is inside research.lab.pull.no_network(). Temporary copies
of old tables go to a temporary folder that is removed. The result goes to
the audit's results folder through research.lab.results.write_new.

    (in the worktree at 00f73d9) RESEARCH_DATA_ROOT=<the data folder>
        python <this working copy>/research/workstreams/phase-1/audit/part3_rows_moved.py
"""
from __future__ import annotations

import sys
from pathlib import Path

AUDIT = Path(__file__).resolve().parent
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != AUDIT]
sys.path.insert(0, str(Path.cwd() / "research" / "workstreams" / "phase-1"))
sys.path.insert(0, ".")

from research.lab import paths, pull, results  # noqa: E402  (importing the lab puts the price-source guard in place)
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import dataclasses  # noqa: E402
import io  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402

import gate_checks as gates  # noqa: E402  (the worktree's; its World is the gates')

from research.lab import calendar, calibration, prices  # noqa: E402

OUT = AUDIT / "results" / "part3_rows_moved.json"
LISTS = "research/workstreams/phase-1/"
TABLES = {"rulings": "series_rulings.csv", "pieces": "price_pieces.csv", "fixes": "split_list_fixes.csv",
          "dividends_twice": "dividends_listed_twice.csv", "no_list": "spin_offs_in_no_list.csv",
          "dividends_of_others": "dividends_of_another_company.csv", "dividends_filed": "dividends_at_the_filed_amount.csv"}
FACTOR_FILES = {"9a46033": 1, "d6117ae": 1, "7eed241": 6, "522426b": 6}
SAVED_G7 = {"plain, 21 trading days, the platform's t": 18, "sticky, 21 trading days, the platform's t": 23,
            "plain, 63 trading days, the platform's t": 0, "plain, 63 trading days, the Newey-West t": 20,
            "sticky, 63 trading days, the platform's t": 9, "sticky, 63 trading days, the Newey-West t": 40}
STEP = 21


def old_text(commit: str, name: str) -> str | None:
    done = subprocess.run(["git", "show", f"{commit}:{LISTS}{name}"], capture_output=True, text=True, encoding="utf-8")
    return done.stdout if done.returncode == 0 else None


def rows_by_key(text: str | None) -> dict[str, set]:
    out: dict[str, set] = {}
    if text:
        for row in csv.DictReader(io.StringIO(text)):
            out.setdefault(row["key"], set()).add(tuple(sorted(row.items())))
    return out


def files_at(commit: str, folder: Path, now: prices.Files) -> tuple[prices.Files, dict]:
    """The door's Files with each table as at `commit`; and {table: keys whose rows differ from today's}."""
    changes, fields = {}, {}
    for field, name in TABLES.items():
        text = old_text(commit, name)
        current = Path(getattr(now, field)).read_text(encoding="utf-8") if getattr(now, field) else None
        a, b = rows_by_key(text), rows_by_key(current)
        changes[field] = sorted(key for key in set(a) | set(b) if a.get(key) != b.get(key))
        if text is None:
            fields[field] = None
        else:
            path = folder / f"{commit}_{name}"
            path.write_text(text, encoding="utf-8", newline="\n")
            fields[field] = path
    fields["spin_off_factors"] = tuple(now.spin_off_factors)[:FACTOR_FILES[commit]]
    changes["spin_off_factor_files_left_out"] = [Path(p).name for p in tuple(now.spin_off_factors)[FACTOR_FILES[commit]:]]
    return dataclasses.replace(now, **fields), changes


def loader_for(files: prices.Files):
    cache: dict = {}

    def load(key: str) -> list:
        if key not in cache:
            try:
                cache[key] = prices.stretches_for(key, files)
            except (ValueError, FileNotFoundError):
                cache[key] = []
        return cache[key]
    return load


def table(world, months, hold, load):
    got, _ = calibration.returns_table(world.members, months, world.days, hold, load, universe="sp500", purpose="new_feature",
                                       no_return=world.no_return)
    return got


def differ(now_table, old_table, changes: dict) -> dict:
    a = old_table.set_index(["month", "key"])["ret"]
    b = now_table.set_index(["month", "key"])["ret"]
    keys = sorted(set(a.index) | set(b.index))
    rows, gaps = [], []
    for pair in keys:
        x, y = a.get(pair), b.get(pair)
        x = None if x is None or x != x else float(x)
        y = None if y is None or y != y else float(y)
        if (x is None) != (y is None) or (x is not None and abs(x - y) > 1e-9):
            rows.append(pair)
            gaps.append(None if x is None or y is None else abs(x - y))
    by_key: dict[str, int] = {}
    for _, key in rows:
        by_key[key] = by_key.get(key, 0) + 1
    tables_of = {key: sorted(t for t, ks in changes.items() if isinstance(ks, list) and key in ks) for key in by_key}
    return {"rows": len(keys), "rows_that_differ": len(rows), "one_side_only": sum(g is None for g in gaps),
            "largest_gap_points": max((g for g in gaps if g is not None), default=None), "by_key": dict(sorted(by_key.items())),
            "the_tables_that_changed_for_each_key": tables_of,
            "keys_with_no_changed_table": sorted(key for key, found in tables_of.items() if not found)}


def main() -> int:
    began = time.time()
    world = gates.World()
    now = prices.default_files()
    validation = world.validation
    window = [m for m in world.months if calendar.split_of_month(m.label) in ("discovery", "validation")]
    load_now = loader_for(now)
    out = {"rule": "this script's docstring, written before it was run", "settings": {}}
    with tempfile.TemporaryDirectory() as folder:
        olds = {commit: files_at(commit, Path(folder), now) for commit in FACTOR_FILES}
        loads = {commit: loader_for(files) for commit, (files, _) in olds.items()}
        cache_now: dict = {}
        for name, months, comparisons in (("validation_months (P1-G7, P1-G8)", validation, (("9a46033", (21, 63)), ("d6117ae", (21, 63, 126)))),
                                          ("discovery_and_validation_months (P1-C4, P1-G9, P1-G10)", window,
                                           (("7eed241", (21, 63, 126)), ("522426b", (21,))))):
            for commit, holds in comparisons:
                for hold in holds:
                    if (name, hold) not in cache_now:
                        cache_now[(name, hold)] = table(world, months, hold, load_now)
                    old = table(world, months, hold, loads[commit])
                    got = differ(cache_now[(name, hold)], old, olds[commit][1])
                    out["settings"].setdefault(name, {})[f"as at {commit}, {hold} trading days"] = got
                    print(f"{name} | as at {commit} | {hold:3d} days: {got['rows_that_differ']} of {got['rows']} rows differ "
                          f"({len(got['by_key'])} keys; no changed table: {got['keys_with_no_changed_table']}); largest gap "
                          f"{got['largest_gap_points']}", flush=True)
                    if commit == "9a46033":
                        out.setdefault("g7_tables", {})[hold] = old
        out["the_door_tables_changed"] = {commit: changes for commit, (_, changes) in olds.items()}
        # P1-G7's six counts on the tables as at 9a46033
        labels = [m.label for m in validation]
        drawn = calibration.draw(calibration.SEED, calibration.N_FEATURES, labels, world.members)
        six = {}
        for hold in (21, 63):
            found = {kind: calibration.counts(calibration.summaries(drawn, kind, out["g7_tables"][hold], step=STEP, horizon=hold))
                     for kind in calibration.KINDS}
            for kind in calibration.KINDS:
                six[f"{kind}, {hold} trading days, the platform's t"] = found[kind]["platform_t"]
                if hold != STEP:
                    six[f"{kind}, {hold} trading days, the Newey-West t"] = found[kind]["newey_west_t"]
        del out["g7_tables"]
        out["p1_g7_six_counts_on_the_tables_as_at_9a46033"] = six
        out["p1_g7_saved_six_counts"] = SAVED_G7
        out["the_tables_as_at_9a46033_give_the_saved_counts"] = six == SAVED_G7
        print(f"P1-G7 six counts on the tables as at 9a46033: {six} | the saved counts: {six == SAVED_G7}", flush=True)
    out["minutes"] = round((time.time() - began) / 60, 2)
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"wrote {OUT.name} | {out['minutes']} min")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
