"""
WHICH OTHER TAGS DO COMPANIES FILE AN ITEM'S LINE UNDER? A search of SEC's facts by plain words (filed-figures-design.md, rule 17; the owner, 24 Dec
2026: "search SEC's facts by plain words, settle each tag by its meaning, and commit the lists"). This text and the words are committed before it is run. NO RETURN
IS READ, NO CALL IS MADE, and no effect on a member month is counted: what it lists is names.

LOOKED AT: the facts of every company whose filings stand for a member of either index in any month of the test window. A tag of the us-gaap taxonomy, in
US dollars, is listed under an item where its name holds the item's plain words (WORDS), it is of the item's kind (a line of a period, or a balance on a day), and
at least FEWEST companies filed a figure other than zero under it in a 10-K, 10-Q, 20-F or 40-F or an amendment. The item's own tags and its dropped ones
are left out. The list is alphabetical, with the number of companies. Rarer tags are counted and not named.

THE SETTLING is by meaning, by the rule in filed-figures-items.md, Section 8, written before this was run. This script settles nothing.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_zero_tags_search
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_zero_tags_search.json"
FEWEST = 5
_BORROWED = r"Debt|Notes|Loan|Borrow|Credit|CommercialPaper|Mortgage|Bond|Debenture|Overdraft"
WORDS = {
    "buybacks": r"Repurchase|Reacqui|TreasuryStock|TreasuryShares|Redemption.*Stock|Retire.*Stock",
    "dividends_paid": r"Dividend|Distribution",
    "shares_sold": r"Proceeds.*(Stock|Equity|Share|Unit|Warrant|Offering)|StockIssued|IssuanceOf.*(Stock|Share|Unit)",
    "debt_raised": rf"Proceeds.*({_BORROWED})|Borrowings|IssuanceOf.*({_BORROWED})",
    "debt_repaid": rf"(Repay|Payment|Extinguish|Retire|Redemption).*({_BORROWED})",
    "long_term_debt": _BORROWED,
    "debt_due_in_a_year": _BORROWED,
    "short_term_borrowings": _BORROWED,
    "current_debt_all": _BORROWED,
    "long_term_debt_total": _BORROWED,
    "short_term_investments": r"Securities|Investments|CertificatesOfDeposit|TimeDeposits",
    "minority_interest": r"Minority|Noncontrolling",
    "preferred_stock": r"Preferred|TemporaryEquity|RedeemableStock",
    "goodwill": r"Goodwill",
    "inventory": r"Inventor",
    "research_and_development": r"Research|ProductDevelopment|DevelopmentCost|DevelopmentExpense|TechnologyAndDevelopment",
}


def tags_with_the_words(facts: dict, item: str) -> set[str]:
    """The tags of one company listed under an item, each with a figure other than zero in a periodic report."""
    spec, words = filed.ITEMS[item], re.compile(WORDS[item])
    out = set()
    for tag, node in ((facts.get("facts") or {}).get("us-gaap") or {}).items():
        if tag in spec.tags + filed.DROPPED.get(item, ()) or not words.search(tag):
            continue
        if any(row["val"] and bool(row.get("start")) == spec.flow for row in cover.rows_of(facts, "us-gaap", tag, "USD")):
            out.add(tag)
    return out


def one_company(cik: str) -> dict:
    facts = cover._facts_file(cik)
    return {} if facts is None else {item: tags_with_the_words(facts, item) for item in WORDS}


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
    count = {item: Counter() for item in WORDS}
    with ProcessPoolExecutor(make.WORKERS, initializer=cover.start_worker) as pool:
        found = list(pool.map(one_company, sorted(companies), chunksize=16))
    for one in found:
        for item, tags in one.items():
            count[item].update(tags)
    out = {"what_it_is": __doc__, "no_return_read": True, "companies": len(companies), "with_no_facts_file": sum(not one for one in found), "words": WORDS, "fewest": FEWEST,
           "tags": {item: {tag: n for tag, n in sorted(tags.items()) if n >= FEWEST} for item, tags in count.items()},
           "rarer_tags_not_named": {item: sum(n < FEWEST for n in tags.values()) for item, tags in count.items()}}
    print(results.write_new(RESULT, out).name, len(companies), "companies;", {item: len(tags) for item, tags in out["tags"].items()}, "; rarer", out["rarer_tags_not_named"])


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
