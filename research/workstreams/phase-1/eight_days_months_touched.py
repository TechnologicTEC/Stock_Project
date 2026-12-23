"""The eight spin-off days whose closes the owner's go of 12 Dec 2026 covers (GE's
day of 25 February 2019 and the 7 of 2021-26 read further on 11 Dec): WHAT
EACH DAY TOUCHES, counted from days alone, and the step each of the two
files carries on the day. Written and committed before it is run. NOTHING
IS FIXED: no table and no series is changed.

THE DAYS are the rows of the two terms tables of 12 Dec
(spin_off_terms_seven_new.csv, 3 rows; spin_off_terms_seven_trading.csv, 5
rows): 8 days, each with its rate cited (seven_spin_offs_terms.py).

EVERYTHING ELSE IS big_steps_months_touched.py's own main(), which counted
the 22 spin-offs of 2021-26 on 11 Dec, run on these 8 days: the steps the
two files carry (research.lab.prices.series_step); a cash dividend of the
parent listed with that ex-day, if any; and, members only, by the calendar,
the member months whose twelve-month momentum looks back over the day and
the member months whose hold of 21, 63, 126 or 252 trading days has the day
after its entry day and on or before its last day, each split into
discovery, validation and lockbox by the month. Seven of the eight were
counted by that script on 11 Dec; GE's day of 2019 was not among its days.

No return is read and no score. No call: the whole run is inside
research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/eight_days_months_touched.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import big_steps_months_touched as base  # noqa: E402  (starts on the scratch database; its main() is run on this script's days)

import csv  # noqa: E402
import tempfile  # noqa: E402

from research.lab import pull  # noqa: E402

HERE = Path(__file__).resolve().parent
TABLES = (HERE / "spin_off_terms_seven_new.csv", HERE / "spin_off_terms_seven_trading.csv")
EVENTS = 8


def main() -> int:
    days = []
    for table in TABLES:
        with open(table, encoding="utf-8", newline="") as handle:
            days += [(row["key"], row["day"]) for row in csv.DictReader(handle)]
    if len(days) != EVENTS or len(set(days)) != EVENTS:
        print(f"STOP: the two terms tables hold {len(days)} days, not {EVENTS}. Nothing is counted.")
        return 2
    with tempfile.TemporaryDirectory() as folder:
        together = Path(folder) / "the_eight_days.csv"
        with open(together, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["key", "day"])
            writer.writerows(days)
        base.READ, base.TERMS, base.EVENTS = together, together, EVENTS           # every one of the 8 is in a terms table
        base.OUT = HERE / "results" / "eight_days_months_touched.json"
        return base.main()


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
