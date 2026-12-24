"""
THE CASES OF THE RIGHT-COMPANY SCREEN THAT WERE READ AS FAULTS, put on record: what the lab hands for the name on the
day, whose filings those are, and what SEC called that company on that day. Counting and copying only: NO RETURN IS READ,
NO CALL IS MADE. The cases come from reading the lists of results/right_company.json (right_company_notes.md); this script
judges nothing and adds none. It was committed before it was run.

FOR EACH CASE (an index, a key, the as-of days named): the set of filings `filed_for` gives, SEC's name for its first
company on that day (the former name whose days hold it, else today's), and what the lab's helper hands for assets,
net_income and revenue: the figure, the figure a year before, the tag and the period end (from `lab_handed_<index>.parquet`,
as compare_reader.py kept it). And for each key, every set `filed_for` gives it with its first and last as-of day and its
number of months.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.filed_figures.right_company_cases
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

from research.reviews.filed_figures import compare_reader as compare
from research.reviews.filed_figures import own_reader as R

RESULT = Path(__file__).resolve().parent / "results" / "right_company_cases.json"
ITEMS = ("assets", "net_income", "revenue")
D = date.fromisoformat
CASES = (
    ("sp500", "JCI", "another company's filings: Tyco's, before the merger of 2 September 2016", ("2016-03-31", "2016-08-31", "2017-02-28")),
    ("sp500", "TYC", "the same set as JCI in the same months", ("2016-03-31",)),
    ("sp500", "CB", "another company's filings: ACE's, before it bought Chubb in January 2016", ("2015-12-31", "2016-01-29")),
    ("sp400", "KNX", "another company's filings: Swift's, before the merger of September 2017", ("2017-07-31", "2017-08-31", "2017-11-30")),
    ("sp500", "SKYD", "the later company, before the merger of August 2025", ("2025-04-30", "2025-05-30", "2025-07-31")),
    ("sp400", "ARRS", "the later company, before it began", ("2015-12-31", "2016-03-31")),
    ("sp500", "AVGO", "the later company, before it began", ("2015-12-31", "2016-01-29", "2016-03-31")),
    ("sp500", "FTI", "a new holding company's own figures", ("2017-03-31", "2017-12-29")),
    ("sp500", "LIN", "a new holding company's own figures", ("2018-11-30", "2019-02-28")),
)


def name_on(cik: str, day: date) -> str | None:
    """What SEC called the company on the day: the former name whose days hold it, else today's name."""
    from research.lab import paths

    for folder in ("edgar", "edgar_phase1"):
        path = paths.raw(folder, "submissions") / f"CIK{cik}.submissions.json.gz"
        if path.is_file():
            body = compare._read_json(path)
            for former in body.get("formerNames") or ():
                if (former.get("from") or "")[:10] <= day.isoformat() <= (former.get("to") or "9999")[:10]:
                    return former["name"]
            return body.get("name")
    return None


def main() -> None:
    import pandas as pd

    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    out: dict = {"what_it_is": __doc__, "no_return_read": True, "cases": []}
    whose = {index: run_settings.for_index(index).lab_tables("filed_for")["filed_for"] for index in compare.INDEXES}
    handed = {index: pd.read_parquet(paths.must_exist(compare.LOCAL / f"lab_handed_{index}.parquet")) for index in compare.INDEXES}
    for index, key, what, days in CASES:
        mine = whose[index][(whose[index]["key"] == key).to_numpy()]
        sets = [{"set": str(name), "first": str(rows["date"].min()), "last": str(rows["date"].max()), "months": len(rows)}
                for name, rows in sorted(mine.groupby("filings"), key=lambda one: one[1]["date"].min())]
        lab = handed[index]
        lab = lab[(lab["key"] == key).to_numpy() & lab["item"].isin(ITEMS).to_numpy()]
        on_days = []
        for day in map(D, days):
            row = mine[(mine["date"] == day).to_numpy()]
            name = str(row["filings"].iloc[0]) if len(row) else None
            first = R.parse_filings(name)[0][0] if name else None
            figures = {one.item: {"figure": None if one.value != one.value else one.value, "a year before": None if one.before != one.before else one.before,
                                  "tag": one.tag, "period_end": str(one.period_end)} for one in lab[(lab["date"] == day).to_numpy()].itertuples()}
            on_days.append({"day": str(day), "set": name, "what SEC called its first company that day": name_on(first, day) if first else None, "handed": figures})
        out["cases"].append({"index": index, "key": key, "read as": what, "the key's sets": sets, "on the days": on_days})
        print(index, key, [(one["day"], one["set"], one["what SEC called its first company that day"]) for one in on_days])
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
