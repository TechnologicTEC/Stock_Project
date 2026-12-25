"""Ten lost values that rest on the second kind of tag alone (coverage_change.py: a total of debt, or a tag for another part of debt), drawn by a seed and laid
beside SEC's own facts, to be read one by one: was the line that had been read as zero really zero? NO RETURN IS READ and no call is made. THIS TEXT, THE
SEED AND THE RULE OF THE READING ARE COMMITTED BEFORE THE DRAW.

THE DRAW. From second_kind_alone_sp500.json and _sp400.json together, the values whose lines lost are all lines of debt, five of WS02-NOA and five of
WS02-ACCR: the two entries lose theirs to different things. The rows of an entry are put in order (index, month, name) and shuffled by the seed, and the
first five of companies not yet drawn are taken: so a value is drawn, and no company twice. SEED is this workstream's and no registry entry's.

WHAT IS WRITTEN DOWN for each: every balance in US dollars that the company had filed by the scoring day, for the day of its assets and for the day a year
before, under a tag of debt by its plain words (WORDS), with the lab's own lines and the totals beside them; and the payments of debt due by year
(WORDS_DUE), filed for the day of the assets. Each as first filed.

THE RULE OF THE READING, for each line that had been read as zero, on the day of the assets, and for WS02-ACCR on the day a year before too, since it
reads a change. Only SEC's facts are read, and each verdict names the figures it stands on.
  the zero was wrong   the facts show some of that very line on that day: a figure under a tag whose definition names it; or, for long-term debt, an amount
                       of debt above everything the company owed within a year (its current liabilities), or above all of its debt filed as due within a year;
                       or a payment of debt due after the next twelve months. For a line of the debt within a year, a total of that debt above the
                       other line's figure
  the zero was right   the facts account for all of the debt that they show, and none of it is that line: the second kind's figure is the other line's, or is
                       a part of a figure the entry already reads
  not settled          neither. A guess from amounts is not a finding
The verdicts are written by hand in SECOND_KIND_TEN.md, with the figures. Ten are a look and not an estimate: no share of the whole is taken from them.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_02.second_kind_ten
"""
from __future__ import annotations

import json
import re
from datetime import date

import numpy as np

from research.lab import filed_figures as table
from research.workstreams.ws_02 import candidate_values as cv
from research.workstreams.ws_02 import coverage_change as cc

SEED, EACH = 2_000_900, 5
INDEXES = ("sp500", "sp400")
WORDS = re.compile(r"Debt|Notes|Loan|Borrow|LineOfCredit|LinesOfCredit|CommercialPaper|Mortgage|Bond|Debenture|Overdraft|LeaseObligation")
WORDS_DUE = re.compile(r"MaturitiesRepaymentsOfPrincipal")
BESIDE = ("Assets", "Liabilities", "LiabilitiesCurrent", "LiabilitiesNoncurrent")


def drawn(rows: dict) -> list[dict]:
    """rows: {index: second_kind_alone's rows}. The ten, each with its index."""
    every = sorted(({"index": index, **row} for index, found in rows.items() for row in found if all(line in cc.DEBT_LINES for line in row["lines"])),
                   key=lambda row: (row["entry"], row["index"], row["month"], row["key"]))
    rng, taken, out = np.random.default_rng(SEED), set(), []
    for entry in (cc.NOA, cc.ACCR):
        mine, n = [row for row in every if row["entry"] == entry], 0
        for at in rng.permutation(len(mine)):
            if n < EACH and mine[at]["filings"] not in taken:
                taken.add(mine[at]["filings"])
                out.append(mine[at])
                n += 1
    return out


def on_the_day(facts: dict, accepted: dict, words, day: date, as_of: date) -> dict:
    """{tag: the figure first filed for the day by the scoring day}, for the tags with the words and those of BESIDE."""
    out = {}
    for tag in sorted((facts.get("facts") or {}).get("us-gaap") or {}):
        if not words.search(tag) and tag not in BESIDE:
            continue
        found = [(table.known_on(row, accepted), float(row["val"])) for row in table._rows_of(facts, tag, "USD") if row["end"] == day.isoformat() and not row.get("start")]
        found = [one for one in found if one[0] <= as_of]
        if found:
            out[tag] = min(found, key=lambda one: one[0])[1]
    return out


def a_year_before(facts: dict, accepted: dict, day: date, as_of: date) -> date | None:
    """The day of total assets nearest to a year before, within the lab's nine days."""
    ends = {date.fromisoformat(row["end"]) for row in table._rows_of(facts, "Assets", "USD") if table.known_on(row, accepted) <= as_of}
    near = [end for end in ends if abs((day - end).days - 364) <= 9]
    return min(near, key=lambda end: abs((day - end).days - 365)) if near else None


def laid_out(row: dict, facts: dict, accepted: dict) -> dict:
    day, as_of = date.fromisoformat(row["day"]), date.fromisoformat(row["as_of"])
    before = a_year_before(facts, accepted, day, as_of)
    return {**row, "company": facts.get("entityName"), "on_the_day": on_the_day(facts, accepted, WORDS, day, as_of), "day_a_year_before": before and before.isoformat(),
            "a_year_before": on_the_day(facts, accepted, WORDS, before, as_of) if before else {},
            "payments_due": {tag: value for tag, value in on_the_day(facts, accepted, WORDS_DUE, day, as_of).items() if tag not in BESIDE}}


def main() -> None:
    from research.lab.results import write_new
    from research.workstreams.phase_2 import filed_figures_make as make

    cv._start()
    ten = drawn({index: json.loads((cv.RESULTS / f"second_kind_alone_{index}.json").read_text(encoding="utf-8"))["rows"] for index in INDEXES})
    got = [laid_out(row, *make.read_parts(cc.of_name(row["filings"]))) for row in ten]
    path = write_new(cv.RESULTS / "second_kind_ten.json", {"what_it_is": "ten lost values that rest on the second kind of tag alone, beside SEC's facts", "seed": SEED,
                                                           "no_return_read": True, "rows": got})
    print("written to", path.name)
    for one in got:
        print(f"{one['entry']} {one['index']} {one['month']} {one['key']} ({one['company']}), {one['day']}: {one['lines']}")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
