"""The 2021-26 baseline measured twice more after the days ruled on the returns: once with the ruled price rows TAKEN OUT IN A COPY, once with them in. Written and committed
before either is run (28 Dec 2026). baseline_returns_compare.py has the rule each is held to.

  without   the price door reads copies of three tables as they stood at BEFORE, main before the returns were put right (split_list_fixes.csv, spin_offs_in_no_list.csv, and no
            single days). Everything else is the lab as it stands. So every figure must be the latest baseline's
  with      the lab as it stands. The baseline's own script looks for one kind of day alone, a spin-off in no list from July 2021. It is told of the other ruled days that a row of the
            baseline can look back over or hold across (MORE_DAYS): the stock dividends, the days from August 2020 on, and those where only the returns changed. What the closes before a day are
            multiplied by is what part B did to them, momentum's day before over after (returns_b_every_key_cc.json). Four of the keys are Phase 0's past members (ZD, ENOV,
            VYX and BRBR), whose rows that script cannot score again: as BFH's, they keep their saved scores in every table but the last, where they are left out. Their returns are
            put right like any other's

BESIDE EACH RESULT, each month's IC of every table, for the composite and the four factors (returns_<which>_monthly.json): the function that makes a table is wrapped, and what it gives is
not changed.

RUN AGAIN, `with` ALONE (28 Dec 2026, 6:04pm NZ on). Its first run stopped with an error before any figure was made (returns_with_runlog_..._run1.json): the door "as it was" was handed today's
split list, which asks for a factor (Enovis, 5 Apr 2022) that the files of that morning do not hold. That side is now handed the split list of BEFORE too. It gives a column beside each row, and
no figure of a table. No rule is changed.

It is baseline_stock_lists_rerun.py's way, on part 3's own runner. No call, on the lab's scratch database; the existing score's returns alone, and no new feature's.

    (in a fresh worktree at the commit) RESEARCH_DATA_ROOT=<the data folder>
        python <this working copy>/research/workstreams/phase_2/baseline_returns_rerun.py without|with
"""
from __future__ import annotations

import csv
import dataclasses
import json
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME, BEFORE = "fixes_to_12_dec_baseline_effect", "cbb3b65"
FIRST_SCORED = date(2021, 8, 31)
SAME = 1e-9


def more_days(changes: list[dict], in_no_list: set, look_back_days: int) -> dict:
    """{key: {day: scale, or None where momentum's closes did not change}} for the ruled days the baseline's own script does not look for. in_no_list: the (key, day) it does."""
    out: dict = {}
    for one in changes:
        key, day = one["key"], date.fromisoformat(one["day"])
        if (key, day) in in_no_list or day + timedelta(days=look_back_days) <= FIRST_SCORED:
            continue
        scale = one["momentum_before"] / one["momentum_after"]
        out.setdefault(key, {})[day] = None if abs(scale - 1) <= SAME else scale
    return out


def the_runner():
    """Part 3's runner. Its import takes its own folder off the module path and puts the worktree first, so nothing of the lab is imported before it."""
    sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != HERE]
    sys.path.insert(0, str(HERE.parent / "phase-1" / "audit2"))
    import part3_rerun

    return part3_rerun


def main(argv: list[str], runner) -> int:
    if argv not in (["without"], ["with"]):
        raise SystemExit("without or with")
    which = argv[0]
    import spin_off_days_baseline_effect as base  # the worktree's own

    from engine import screener
    from research.lab import prices, results
    from research.lab0 import stats

    runner.PREFIX, runner.AUDIT2_RESULTS = f"returns_{which}_", HERE / "results"
    write_new, own_files, own_table, tables = results.write_new, prices.default_files, base.first.table, []

    def table(frame):
        points = base.first.points(frame)
        tables.append({factor or "composite": {str(day)[:10]: ic for day, ic in stats.ic_by_date(points, factor=factor).items()} for factor in (None, *base.first.FACTORS)})
        return own_table(frame)

    base.first.table = table
    with tempfile.TemporaryDirectory() as folder:
        for name in ("split_list_fixes.csv", "spin_offs_in_no_list.csv"):
            (Path(folder) / name).write_bytes(subprocess.run(["git", "show", f"{BEFORE}:research/workstreams/phase-1/{name}"], capture_output=True, check=True).stdout)
        if which == "without":
            prices.default_files = lambda: dataclasses.replace(own_files(), fixes=Path(folder) / "split_list_fixes.csv", no_list=Path(folder) / "spin_offs_in_no_list.csv", days_ruled=None)
        else:
            changes = json.loads((HERE / "results" / "returns_b_every_key_cc.json").read_text(encoding="utf-8"))["each"]
            looked_for = {(key, row["day"]) for key, rows in prices.read_no_list(own_files().no_list).items() for row in rows if row["price_series"] == "spin-off factor" and row["day"] >= base.FROM}
            base.MORE_DAYS = more_days(changes, looked_for, screener.MOMENTUM_LOOKBACK_DAYS)
            with open(HERE.parent / "ws-00" / "past_members.csv", encoding="utf-8", newline="") as handle:
                past = {row["key"] for row in csv.DictReader(handle) if row["status"] == "ok"}
            base.MORE_AS_IT_WAS = {"fixes": Path(folder) / "split_list_fixes.csv", "days_ruled": None}
            base.MORE_PAST_NOT_RE_SCORED = tuple(sorted(past & {one["key"] for one in changes}))
            print("more days:", {key: {str(day): scale for day, scale in some.items()} for key, some in base.MORE_DAYS.items()}, "| past members:", base.MORE_PAST_NOT_RE_SCORED)
        code = runner.main([NAME])
    made = HERE / "results" / f"returns_{which}_{NAME}.json"
    if code == 0 and made.is_file():
        names = {index: list(some) for index, some in json.loads(made.read_text(encoding="utf-8"))["tables"].items()}
        order = [(index, "saved_panel") for index in names] + [(index, label) for index, some in names.items() for label in some if label != "saved_panel"]
        if len(order) != len(tables):
            raise SystemExit(f"{len(tables)} tables were made and the result has {len(order)}: the months cannot be named")
        monthly: dict = {index: {} for index in names}
        for (index, label), some in zip(order, tables):
            monthly[index][label] = some
        print(write_new(HERE / "results" / f"returns_{which}_monthly.json", {"what_it_is": __doc__, "monthly_ic": monthly}).name)
    return code


if __name__ == "__main__":
    RUNNER = the_runner()
    from research.lab import paths, pull
    from research.lab0 import guard

    with pull.no_network():
        guard.use_scratch(paths.scratch_db())
        raise SystemExit(main(sys.argv[1:], RUNNER))
