"""
CAN ALL LONG-TERM DEBT BE MADE FROM ITS TWO PARTS? (23 Dec 2026.) The test of the made figure of the item long_term_debt_total
(research/plans/filed-figures-items.md, Section 5). NO RETURN IS READ, NO CALL IS MADE. This text is committed before the count.

THE ITEM is LongTermDebt as filed; or else the part due later plus the part due within a year, of the same day (rule 9), both
from one pair of tags (PAIRS): both without leases, or both with, the pair without leases first. Never one of each.

THE TEST. For every day that a company has both LongTermDebt as filed and a made total, the made total is held to the filed one,
as first filed, 1 January 2015 to 31 May 2024: the first pair that has both parts that day.

THE PASS RULE. It passes if it is off by more than 1% in no more than 10% of those periods, on at least 20 companies. That is
the line set on 23 Dec 2026 for keeping a tag (filed_items_proposals.py), used again. The figure is judged once, as it would be
used. Each pair by itself is printed beside it and decides nothing. IF IT FAILS the item is its own tag alone, and the owner is
told. Known before this was written: LongTermDebt less LongTermDebtCurrent is off LongTermDebtNoncurrent in 12.6% of periods. It
is nearly the first pair's sum the other way round, so a result near that line is expected.

COUNTED BESIDE IT, deciding nothing: the share of member months the item has at 200 days by its own tag and with the made total.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_debt_total
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from research.workstreams.phase_2 import filed_items_proposals as proposals
from research.workstreams.phase_2 import filed_items_tags as tags_of
from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_debt_total.json"
FILED = "LongTermDebt"
PAIRS = (("LongTermDebtNoncurrent", "LongTermDebtCurrent"),
         ("LongTermDebtAndCapitalLeaseObligations", "LongTermDebtAndCapitalLeaseObligationsCurrent"))
MOST_OFF, FEWEST_COMPANIES = 10.0, 20


def made_total(pairs: list[tuple[dict, dict]]) -> dict:
    """{day: the sum} from [(the part due later, the part due within a year)], each {day: value}: the first pair with both."""
    out: dict = {}
    for later, due in pairs:
        out = {day: later[day] + due[day] for day in later if day in due} | out
    return out


def passes(got: dict) -> bool:
    return got["companies"] >= FEWEST_COMPANIES and got["off_by_over_1_percent"] <= MOST_OFF


def one_companys_checks(facts: dict) -> dict:
    def filed(tag: str) -> dict:
        return tags_of.first_filed(tags_of._tag_rows(facts, "long_term_debt", tag), flow=False)

    own, pairs = filed(FILED), [(filed(later), filed(due)) for later, due in PAIRS]
    out = {"as used": tags_of.differences(own, made_total(pairs))}
    for names, pair in zip(PAIRS, pairs):
        out[" plus ".join(names)] = tags_of.differences(own, made_total([pair]))
    return out


def one_set(job: tuple) -> tuple[dict, dict]:
    from research.lab import company_numbers as numbers

    parts, days = job
    read = [(cik, cover._facts_file(cik), last) for cik, last in parts]
    read = [one for one in read if one[1] is not None]
    if not read:
        return {}, {}
    facts = numbers.facts_together([(one, last) for _, one, last in read])
    own = [cover.balances(tags_of._tag_rows(facts, "long_term_debt", FILED))]
    made = [cover.balances(proposals.made_rows(*(tags_of._tag_rows(facts, "long_term_debt", tag) for tag in pair), sign=1)) for pair in PAIRS]
    out = {}
    for day in days:
        first = cover.newest(own, day, max_age=tags_of.AGE)
        out[day] = {word for word, got in (("own", first), ("with the made", first or cover.newest(made, day, max_age=tags_of.AGE))) if got}
    return out, {cik: one_companys_checks(one) for cik, one, _ in read}


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import company_numbers as numbers
    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    rows, jobs = [], defaultdict(set)
    for index in ("sp500", "sp400"):
        settings = run_settings.for_index(index)
        source, months = settings.source(), settings.months_in()
        for month in months:
            for key in settings.members[month.label]:
                parts = tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, source.earlier, source.carried))
                rows.append((index, parts, month.as_of))
                if parts:
                    jobs[parts].add(month.as_of)
    asked = [(parts, sorted(days)) for parts, days in jobs.items()]
    found, checks = {}, {}
    with ProcessPoolExecutor(cover.WORKERS, initializer=cover.start_worker) as pool:
        for (parts, _), (at, of_companies) in zip(asked, pool.map(one_set, asked, chunksize=8)):
            found[parts] = at
            checks.update(of_companies)
    total, count = defaultdict(int), defaultdict(int)
    for index, parts, day in rows:
        total[index] += 1
        for word in found.get(parts, {}).get(day, ()):
            count[(word, index)] += 1
    held = {what: tags_of.tally({cik: got[what] for cik, got in checks.items()}) for what in next(iter(checks.values()))}
    verdict = passes(held["as used"])
    covered = {word: {index: round(100.0 * count[(word, index)] / total[index], 1) for index in ("sp500", "sp400")} for word in ("own", "with the made")}
    result = {"what": "long-term debt made from its two parts, held to LongTermDebt as filed; the method is the script's own text",
              "no_return_read": True, "the_rule": {"most_off_by_over_1_percent": MOST_OFF, "fewest_companies": FEWEST_COMPANIES},
              "passes": verdict, "held_to_the_filed_total": held, "covered_at_200_days": covered}
    print(results.write_new(RESULT, result).name, "PASSES" if verdict else "FAILS")
    for what, got in held.items():
        print(what, got)
    print(covered)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
