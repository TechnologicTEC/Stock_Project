"""What carrying NorthWestern Corp's filings on changes, COUNTED OVER EVERY
MEMBER MONTH OF BOTH INDEXES. (the owner, 8 Dec 2026: "Yes, carry on NWE's earlier
filings, like APA and Bunge, but after WS00-H2016, before Phase 2"; 10 Dec,
after the result: "(c) NorthWestern Corp's filings carried on".) Written and
committed before it is run. NO PRICE, NO RETURN, NO SCORE, NO CALL.

WHAT CHANGED (research/CHANGELOG.md, 10 Dec, "(c)"): one row in
carried_on.csv (NWE, 0000073088 carried into 0001993004), and
research.lab.company_numbers.filings_for, which now also carries an earlier
row's filings into the months of a successor that is itself a row of the
list of earlier companies.

WHAT IS COUNTED. For every member month of the lab's two membership tables,
whose filings stand for the key, two ways:
  AS IT WAS   the rule as it stood before the change, written out here: an
              earlier company's filings are carried only into the months of
              the number the key has today
  AS IT IS    research.lab.company_numbers.filings_for, with carried_on.csv
              as it stands
and every month whose answer differs, by key and index, with its split.
THE RULE WRITTEN BEFORE THE RUN: every differing month must be NWE's, and
must be a month of its successor (0001993004) that now also reads
0000073088 up to 1 October 2023. If the row is not in the table, or any
differing month is anything else, STOP: it is said, and nothing more is
concluded.

The company numbers are read as the one-time test's run read them: SEC's
current ticker file, then the rows of Phase 0's past members and the lab's
new members, then the two lists of earlier companies.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/nwe_carried_on_count.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, results  # noqa: E402
from research.lab import company_numbers as numbers  # noqa: E402
from research.lab0 import edgar_raw  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "nwe_carried_on_count.json"
INDEXES = ("sp500", "sp400")
KEY, EARLIER_NUMBER, SUCCESSOR, LAST_DAY = "NWE", "0000073088", "0001993004", date(2023, 10, 1)


def rows_of(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def as_it_was(key: str, as_of: date, entry: date, today: dict, earlier: dict, carried: set) -> list:
    """filings_for as it stood at commit 703fc37, before the change."""
    number = numbers.number_for(key, as_of, entry, today, earlier)
    if number is None:
        return []
    out = [(number, None)]
    if number == today.get(key):
        for row in earlier.get(key, []):
            last = date.fromisoformat(row["last_day"])
            if (key, row["cik"]) in carried and last < as_of and (row["cik"], last) not in out:
                out.append((row["cik"], last))
    return out


def main() -> int:
    listing = json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8"))
    today = dict(edgar_raw.ticker_map(listing))
    for row in rows_of(HERE.parent / "ws-00" / "past_members.csv") + rows_of(HERE / "new_members.csv"):
        if row["cik"]:
            today[row["key"]] = row["cik"]
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    carried = numbers.read_carried_on(HERE / "carried_on.csv")
    if (KEY, EARLIER_NUMBER) not in carried:
        print("STOP: carried_on.csv does not rule NWE's change 'carried on'. Nothing is counted.")
        return 2
    months, differing = 0, []
    for index in INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for month, as_of, entry, key in zip(table["month"], table["as_of"], table["entry"], table["key"]):
            months += 1
            was = as_it_was(key, the_day(as_of), the_day(entry), today, earlier, carried)
            now = numbers.filings_for(key, the_day(as_of), the_day(entry), today, earlier, carried)
            if was != now:
                differing.append({"index": index, "month": month, "key": key, "split": calendar.split_of_month(month),
                                  "as_it_was": [[cik, str(upto) if upto else None] for cik, upto in was],
                                  "as_it_is": [[cik, str(upto) if upto else None] for cik, upto in now]})
    expected = [[SUCCESSOR, None], [EARLIER_NUMBER, LAST_DAY.isoformat()]]
    not_as_ruled = [row for row in differing if row["key"] != KEY or row["as_it_was"] != [[SUCCESSOR, None]] or row["as_it_is"] != expected]
    result = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
              "what_this_is": "whose filings stand for a key in a month, before and after NorthWestern Corp's filings are carried on; no price, "
                              "no return, no score",
              "member_months": months, "differing": len(differing),
              "differing_by_key_and_index": {f"{key} {index}": n for (key, index), n in Counter((row["key"], row["index"]) for row in differing).items()},
              "differing_by_split": dict(Counter(row["split"] for row in differing)),
              "first_and_last_differing_month": [min(row["month"] for row in differing), max(row["month"] for row in differing)] if differing else None,
              "not_as_ruled": not_as_ruled, "passes": bool(differing) and not not_as_ruled, "each": differing}
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"member months {months} | differing {len(differing)}: {result['differing_by_key_and_index']} | by split {result['differing_by_split']} | "
          f"{result['first_and_last_differing_month']}")
    if not result["passes"]:
        print(f"STOP: {len(not_as_ruled)} differing months are not NWE's successor months as ruled (or none differs).")
        return 2
    print("every differing month is a month of NWE's successor that now also reads the earlier company's filings to 1 October 2023")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
