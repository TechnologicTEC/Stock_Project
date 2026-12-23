"""Does research.lab.run_settings give, on the lab's real tables, what the
gate checks ran on? (the owner, 12 Dec 2026: "build the module that makes a run's
settings for either index, tests first, before Phase 2".) Written and
committed before it is run. A check of the tool: no return, no score, no
price read beyond the dates the calendar is ended by. No call.

FOR THE S&P 500, field by field against gate_checks.World, which every gate
of Phase 1 ran on: the trading days, the months, the members of every month,
the sectors, the market caps and the months ruled to have no return. EVERY
ONE MUST BE EQUAL, value for value; and a Config made by each for the
validation months must hold the same months, members, days, sectors, market
caps and no-return months.

FOR THE S&P 400, which gate_checks.World does not make: the settings must
load (the module's own checks: the months are the calendar's; the universe
table and the membership table hold the same names), and what they hold is
counted beside the two tables read directly.

SHOWN FOR BOTH: months by split, member months, names with a sector and with
a market cap.

PASSES when the S&P 500's six fields and the Config are equal and the S&P
400's counts are the tables'.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/run_settings_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gate_checks as gates  # noqa: E402  (starts on the scratch database; its World is made, none of its gates is run)

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, paths, pull, results, run_settings  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "run_settings_check.json"


def shape(settings) -> dict:
    by_split = {name: len(settings.months_in(name)) for name in run_settings.SPLITS}
    return {"trading_days": len(settings.days), "first_day": settings.days[0].isoformat(), "last_day": settings.days[-1].isoformat(),
            "months": len(settings.months), "first_month": settings.months[0].label, "last_month": settings.months[-1].label,
            "months_by_split": by_split, "months_with_no_split": len(settings.months) - sum(by_split.values()),
            "member_months": sum(len(keys) for keys in settings.members.values()),
            "member_months_with_a_sector": len(settings.sectors), "member_months_with_a_market_cap": len(settings.market_caps),
            "months_ruled_to_have_no_return": len(settings.no_return)}


def main() -> int:
    world = gates.World()
    mine = run_settings.for_index("sp500")
    fields = {"trading_days": mine.days == world.days, "months": mine.months == world.months, "members": mine.members == world.members,
              "sectors": mine.sectors == world.sectors, "market_caps": mine.market_caps == world.market_caps,
              "no_return": mine.no_return == world.no_return}
    theirs = world.config(world.validation, purpose="new_feature", horizons=(21,), run={"note": "a check"})
    ours = mine.config(mine.months_in("validation"), purpose="new_feature", horizons=(21,), run={"note": "a check"})
    config = {"months": ours.months == theirs.months, "members": ours.panel.members == theirs.panel.members,
              "universe": ours.panel.universe == theirs.panel.universe, "trading_days": ours.trading_days == theirs.trading_days,
              "sectors": ours.sectors == theirs.sectors, "market_caps": ours.market_caps == theirs.market_caps,
              "no_return": ours.no_return == theirs.no_return, "horizons": ours.horizons == theirs.horizons}

    other = run_settings.for_index("sp400")
    tables = {}
    for index, settings in (("sp500", mine), ("sp400", other)):
        membership = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        universe = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")), columns=["month", "ticker", "sector", "market_cap"])
        tables[index] = {"membership_rows": int(len(membership)), "membership_months": int(membership["month"].nunique()),
                         "universe_rows_with_a_sector": int(universe["sector"].map(lambda value: isinstance(value, str)).sum()),
                         "universe_rows_with_a_market_cap": int(universe["market_cap"].notna().sum())}
    shapes = {"sp500": shape(mine), "sp400": shape(other)}
    counts_hold = {index: (shapes[index]["member_months"] == tables[index]["membership_rows"]
                           and shapes[index]["months"] == tables[index]["membership_months"]
                           and shapes[index]["member_months_with_a_sector"] == tables[index]["universe_rows_with_a_sector"]
                           and shapes[index]["member_months_with_a_market_cap"] == tables[index]["universe_rows_with_a_market_cap"])
                   for index in shapes}
    same_calendar = other.days == mine.days and [m.label for m in other.months] == [m.label for m in mine.months]
    passes = all(fields.values()) and all(config.values()) and all(counts_hold.values())
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "a check of the tool on the lab's tables; no return, no score",
           "sp500_against_gate_checks_world": fields, "a_config_for_the_validation_months_against_gate_checks_world": config,
           "the_two_indexes_share_one_calendar_and_months": same_calendar, "what_the_settings_hold": shapes, "the_tables_read_directly": tables,
           "the_counts_are_the_tables": counts_hold, "splits": {"discovery_to": calendar.DISCOVERY_TO, "validation_to": calendar.VALIDATION_TO},
           "passes": passes}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"   the S&P 500 against gate_checks.World: {fields}")
    print(f"   a Config for the validation months: {config}")
    for index in shapes:
        print(f"   {index}: {shapes[index]} | the tables: {tables[index]} | the counts are the tables': {counts_hold[index]}")
    print(f"   the two indexes share one calendar and months: {same_calendar}")
    print(f"PASSES: {passes} | wrote {OUT.name}")
    return 0 if passes else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
