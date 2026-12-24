"""
MAY AvailableForSaleSecuritiesCurrent BE READ AS A FIGURE OF short_term_investments? (filed-figures-design.md, rule 18; the owner, 24 Dec 2026.) NO RETURN IS READ, NO
CALL IS MADE. This text is committed before the count.

THE TEST, in the owner's words: "where it and MarketableSecuritiesCurrent are filed for the same day, they differ by over 1% in no more than 10% of cases, over at least 30
companies". As it is taken here: every company whose filings stand for a member of either index in the test window; each day for which it filed both, in a
quarterly or annual report or an amendment, from 1 January 2015 to 31 May 2024; each value as first filed; the difference over the larger of the two in size, as
every comparison of two tags was measured on 23 Dec 2026 (filed_items_tags.py). A day on which both are zero is a case like any other, and is counted apart.

THE PASS RULE. No more than 10% of the cases differ by over 1%, exactly and not as rounded, and at least 30 companies have a case. If it passes, the tag is the
LAST of the item's tags. If it fails, or the companies are too few, it only leaves the mark (rule 17). It is judged once.

COUNTED BESIDE IT, deciding nothing: how many differ by over 10%, which of the two is larger, and the companies mostly apart.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_investments_tag
"""
from __future__ import annotations

from pathlib import Path

from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.phase_2 import filed_items_tags as tags_of
from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_investments_tag.json"
ASKED, HELD_TO = "AvailableForSaleSecuritiesCurrent", "MarketableSecuritiesCurrent"
MOST_OFF, FEWEST_COMPANIES = 0.10, 30


def judge(per_company: dict) -> dict:
    """What {company: its differences} comes to under the rule."""
    has = {company: found for company, found in per_company.items() if found}
    cases = [one for found in has.values() for one in found]
    off = sum(abs(one) > 0.01 for one in cases)
    return {"companies": len(has), "cases": len(cases), "over_1_percent_apart": off, "share": off / len(cases) if cases else None,
            "passes": len(has) >= FEWEST_COMPANIES and off <= MOST_OFF * len(cases)}


def one_company(cik: str) -> tuple[list[float], int]:
    facts = cover._facts_file(cik)
    if facts is None:
        return [], 0
    held, asked = (tags_of.first_filed(cover.rows_of(facts, "us-gaap", tag, "USD"), flow=False) for tag in (HELD_TO, ASKED))
    return tags_of.differences(held, asked), sum(held[day] == asked[day] == 0 for day in held if day in asked)


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    companies = set()
    for index in make.INDEXES:
        settings = run_settings.for_index(index)
        source = settings.source()
        for month in settings.months_in():
            for key in settings.members[month.label]:
                companies |= {cik for cik, _ in make.parts_for(key, month, source)}
    asked = sorted(companies)
    with ProcessPoolExecutor(make.WORKERS, initializer=cover.start_worker) as pool:
        found = dict(zip(asked, pool.map(one_company, asked, chunksize=16)))
    per_company = {cik: differences for cik, (differences, _) in found.items()}
    got = judge(per_company)
    result = {"what_it_is": __doc__, "no_return_read": True, "the_rule": {"most_apart": MOST_OFF, "fewest_companies": FEWEST_COMPANIES}, **got,
              "both_zero": sum(zeros for _, zeros in found.values()), "beside_it": tags_of.tally(per_company)}
    print(results.write_new(RESULT, result).name, "PASSES" if got["passes"] else "DOES NOT PASS", got, "both zero", result["both_zero"], result["beside_it"])


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
