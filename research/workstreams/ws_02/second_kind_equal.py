"""How many of the lost values that rest on the second kind of tag alone rest on a figure that is only the other line's again? Four of the ten that were read
(SECOND_KIND_TEN.md) did: the total of current debt was the long-term debt falling due, to the dollar, so there were no short-term borrowings. NO RETURN IS READ
and no call is made. THIS TEXT IS COMMITTED BEFORE THE COUNT, and it was written after the ten were read: it is a measurement of a suggestion, and not a rule
anyone has adopted. Nothing in the lab is changed.

LOOKED AT: the rows of second_kind_alone_<index>.json whose lines lost are all lines of debt. For each line, every figure other than zero under a tag of the second
kind that holds it back: for a day 0 to 374 days before the last day of the cash flow, public by the scoring day.

A FIGURE IS THE OTHER LINE'S AGAIN where, for the same day, it equals to the dollar (both as first made public, by the scoring day):
  for short_term_borrowings   the long-term debt falling due: LongTermDebtCurrent, or LongTermDebtAndCapitalLeaseObligationsCurrent
  for debt_due_in_a_year      ShortTermBorrowings
  for long_term_debt          the debt within a year: DebtCurrent, any of the three above, or ShortTermBorrowings and one of the first two added up
A VALUE WOULD COME BACK where every such figure, of every line it lost, is the other line's again. A figure that is near and not equal does not count: a guess
from amounts is not a finding.

WRITTEN DOWN, by index and entry: the values looked at, those that would come back, by line, their companies, and what the entry's share of the companies that
are not financial would then be. And the tags of the figures that are not the other line's again.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_02.second_kind_equal
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import date

from research.lab import filed_figures as table
from research.workstreams.ws_02 import candidate_values as cv
from research.workstreams.ws_02 import coverage_change as cc

FALLING_DUE = ("LongTermDebtCurrent", "LongTermDebtAndCapitalLeaseObligationsCurrent")
BORROWED = "ShortTermBorrowings"
INDEXES = ("sp500", "sp400")


def first_public(facts: dict, accepted: dict, tag: str, as_of: date) -> dict:
    """{day: the figure first made public for it, by the scoring day} under one tag."""
    out: dict[date, tuple] = {}
    for row in table._over_when_filed(table._rows_of(facts, tag, "USD"), accepted):
        end, known = date.fromisoformat(row["end"]), table.known_on(row, accepted)
        if known <= as_of and not row.get("start") and (end not in out or known < out[end][0]):
            out[end] = (known, float(row["val"]))
    return {end: value for end, (_, value) in out.items()}


def the_others(line: str, facts: dict, accepted: dict, as_of: date, day: date) -> set:
    """The other line's own figures for a day, as the rule names them for each line. A figure of nil is none."""
    falling = [first_public(facts, accepted, tag, as_of).get(day) for tag in FALLING_DUE]
    borrowed = first_public(facts, accepted, BORROWED, as_of).get(day)
    if line == "short_term_borrowings":
        found = falling
    elif line == "debt_due_in_a_year":
        found = [borrowed]
    else:
        found = [first_public(facts, accepted, "DebtCurrent", as_of).get(day), *falling, borrowed, *(one + borrowed for one in falling if one and borrowed)]
    return {one for one in found if one}


def not_explained(line: str, tags: list, facts: dict, accepted: dict, day: date, as_of: date) -> list[str]:
    """The tags of the figures holding a line back that are not the other line's again; [] where all are."""
    out = set()
    for tag in tags:
        for end, value in first_public(facts, accepted, tag, as_of).items():
            if value and 0 <= (day - end).days < cc.LAST_YEARS and value not in the_others(line, facts, accepted, as_of, end):
                out.add(tag)
    return sorted(out)


def some_rows(job: tuple) -> list[dict]:
    """The rows of one set of filings, each with the tags that are not explained, by line. job: (filings, its rows)."""
    from research.workstreams.phase_2 import filed_figures_make as make

    filings, rows = job
    facts, accepted = make.read_parts(cc.of_name(filings))
    return [{**row, "not_explained": {line: not_explained(line, tags, facts, accepted, date.fromisoformat(row["day"]), date.fromisoformat(row["as_of"]))
                                      for line, tags in row["lines"].items()}} for row in rows]


def told(rows: list[dict], after: dict) -> dict:
    """rows: some_rows'. after: coverage_change's coverage of the side after."""
    out = {}
    for entry in (cc.NOA, cc.ACCR):
        mine = [row for row in rows if row["entry"] == entry]
        back = [row for row in mine if not any(row["not_explained"].values())]
        now = after["each"][entry]["name_months"]
        out[entry] = {"values_looked_at": len(mine), "would_come_back": len(back), "companies": len({row["filings"] for row in back}),
                      "by_lines": dict(Counter(" + ".join(sorted(row["lines"])) for row in back).most_common()),
                      "of_those_not_financial_now": cc._pct(now, after["not_financial"]), "and_with_them_back": cc._pct(now + len(back), after["not_financial"]),
                      "the_figures_not_explained_by_tag": dict(Counter(tag for row in mine for tags in row["not_explained"].values() for tag in tags).most_common())}
    return out


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab.results import write_new

    cv._start()
    got = {}
    with ProcessPoolExecutor(cv.WORKERS, initializer=cv._start) as pool:
        for index in INDEXES:
            rows: dict[str, list] = {}
            for row in json.loads((cv.RESULTS / f"second_kind_alone_{index}.json").read_text(encoding="utf-8"))["rows"]:
                if all(line in cc.DEBT_LINES for line in row["lines"]):
                    rows.setdefault(row["filings"], []).append(row)
            found = [one for some in pool.map(some_rows, sorted(rows.items()), chunksize=2) for one in some]
            after = json.loads((cv.RESULTS / f"coverage_change_{index}.json").read_text(encoding="utf-8"))["coverage"]["after"]
            got[index] = told(found, after)
    path = write_new(cv.RESULTS / "second_kind_equal.json", {"what_it_is": "lost values held back only by a figure that is the other line's again", "no_return_read": True, **got})
    print("written to", path.name)
    for index, both in got.items():
        for entry, one in both.items():
            print(index, entry, one)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
