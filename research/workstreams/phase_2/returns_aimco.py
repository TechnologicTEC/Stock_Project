"""
AIMCO'S TWO DIVIDENDS PAID IN SHARES, BEFORE AND AFTER RULING FF (the owner, 27 Dec 2026; the review's fault 2). In February 2019 and in November 2020 Aimco paid most of a
dividend in new shares, and a reverse split took as many away.

"Before" is the lab's tables without the one row ruling FF added to split_list_fixes.csv, in a copy that is thrown away. "After" is the lab's tables as they stand. For each side:
  the day       21 Feb 2019: the lab's day in the closes a return is read from, its day in the closes momentum reads, and what the day does to a share count
  momentum      for each of its member months: the figure the engine's own momentum factor reads (engine.screener), from the closes the lab's loader hands the engine
  share count   for each of its member months: the shares and the market cap that the universe table's own code gives (build_universe.frames). NO TABLE IS WRITTEN
A member month has changed where the two sides differ. Of November 2020, a known limit by ruling FF: what the closes show, and the member months that read across the days.

No call is made. The momentum of a month is a level of the closes on two days before it; no return of a hold is worked out, and nothing is joined to a signal.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_aimco
"""
from __future__ import annotations

import dataclasses
import json
import sys
import tempfile
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_aimco.json"
KEY, DAY, ROW = "AIV", date(2019, 2, 21), "AIV,2019-02-21"
DAY_2020, SPLIT_2020, CASH_2020, SHARES_2020 = date(2020, 11, 3), date(2020, 12, 1), 0.82, 7.38         # 0001193125-20-274940
SAME = 1e-9


def changed_months(before: dict, after: dict) -> dict:
    """{month: (before, after)} where the two sides of a figure differ, or one has none."""
    if set(before) != set(after):
        raise ValueError("the two sides do not hold the same months")
    return {month: (before[month], after[month]) for month in sorted(before)
            if (before[month] is None) != (after[month] is None) or (before[month] is not None and abs(before[month] - after[month]) > SAME * abs(before[month] or 1.0))}


def closes_day(files, adjusted: str, day: date) -> float:
    from research.lab import prices
    from research.workstreams.phase_2.returns_b_every_key import days_of

    return days_of(prices.stretches_for(KEY, files, adjusted=adjusted))[day]


def side(files, months: dict) -> dict:
    """One side: the day, and each member month's momentum, shares and market cap by index."""
    sys.path.insert(0, str(HERE.parent / "phase-1"))
    import build_universe

    from engine import screener
    from research.lab import loader, prices

    lab = loader.Lab(files, today={}, earlier={}, carried=set(), facts_of=lambda cik: None, profile_of=lambda key, cik: None)
    tables, _ = build_universe.frames(indexes=tuple(months), keys=[KEY], files=files)
    count = 1.0
    for day, factor in prices.share_splits(KEY, files):
        count *= factor if day == DAY else 1.0
    out: dict = {"returns": closes_day(files, "all", DAY), "momentum": closes_day(files, "split", DAY), "share_count": count}
    for index, mine in months.items():
        rows = {row["month"]: row for row in tables[index].to_dict("records")}
        got = {"momentum": {}, "shares": {}, "market_cap": {}}
        for month in mine:
            read = screener._momentum_return(screener._compute_momentum_raw(lab.name(KEY, month.as_of, month.entry).prices))[0]
            got["momentum"][month.label] = None if read is None else float(read)
            for name in ("shares", "market_cap"):
                value = rows[month.label][name]
                got[name][month.label] = None if value is None or value != value else float(value)
        out[index] = got
    return out


def main() -> None:
    from research.lab import engine_pin, prices, results, run_settings
    from research.workstreams.phase_2.returns_b_plants import without

    settings = {index: run_settings.for_index(index) for index in ("sp500", "sp400")}
    months = {index: [month for month in own.months if KEY in own.members[month.label]] for index, own in settings.items()}
    months = {index: mine for index, mine in months.items() if mine}
    files = prices.default_files()
    with tempfile.TemporaryDirectory() as folder:
        before = side(dataclasses.replace(files, fixes=without(files.fixes, ROW, Path(folder))), months)
    after = side(files, months)
    changed = {index: {name: changed_months(before[index][name], after[index][name]) for name in ("momentum", "shares", "market_cap")} for index in months}
    own = next(iter(settings.values()))
    place = {day: at for at, day in enumerate(own.days)}
    reads = [month.label for mine in months.values() for month in mine for day in (DAY_2020, SPLIT_2020) if place[month.as_of] - 252 < place[day] <= place[month.as_of] - 21]
    step = prices.series_step(KEY, DAY_2020, files)
    old, new = step["close_as_traded_the_day_before"], step["close_as_traded_on_the_day"]
    limit = {"the_day_as_momentum_reads_it": closes_day(files, "split", DAY_2020), "the_same_with_the_shares_paid_in_it": (new + SHARES_2020) / old, "cash_a_share": CASH_2020, "in_shares_a_share": SHARES_2020,
             "member_months_whose_momentum_reads_across_it": reads, "member_months_as_of_on_or_after_the_day": [month.label for mine in months.values() for month in mine if month.as_of >= DAY_2020]}
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "member_months": {index: [mine[0].label, mine[-1].label, len(mine)] for index, mine in months.items()},
           "the_day": {name: {"before": before[name], "after": after[name]} for name in ("returns", "momentum", "share_count")}, "changed": changed, "november_2020": limit}
    print(json.dumps({name: out[name] for name in ("member_months", "the_day", "november_2020")}, default=str, indent=1))
    for index, found in changed.items():
        for name, rows in found.items():
            print(index, name, len(rows), {month: tuple(None if value is None else round(value, 3) for value in pair) for month, pair in rows.items()})
    if before["returns"] != after["returns"]:
        raise SystemExit("the day's return changed, and ruling FF says it does not")
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main()
