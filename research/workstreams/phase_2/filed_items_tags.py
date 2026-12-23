"""
WHETHER THE TAGS LISTED FOR ONE ITEM MEAN THE SAME THING (23 Dec 2026): a measurement for the item list of the filed-figures
tables (research/plans/filed-figures-design.md, rule 3), before they are built. NO RETURN IS READ, NO CALL IS MADE. This text
is committed before the facts are read for it. It chooses nothing: the list is the owner's to settle.

THE ITEMS AND THEIR TAGS are the 37 of filings_coverage.py (FLOWS and BALANCES), in its order. The first tag with a figure in
date is the one used, so a later tag matters where the ones before it are not there.

COUNTED, for each item with more than one tag
  1. WHO SUPPLIES IT. The share (%) of all member months (January 2016 to May 2024, each index) whose figure comes from each
     tag, at 200 days, found as filings_coverage.py finds it. It is the most that taking the tag off the list could lose.
  2. DO TWO TAGS AGREE. For every pair of an item's tags, each company's figures under both for the SAME period: the same
     start and end (a balance: the same day), each as first filed, filed 1 January 2015 to 31 May 2024. A flow's period is one
     that twelve months are made from (75 to 290 or 350 to 380 days). The difference is (the later tag's less the earlier
     tag's) over the larger of the two in size. A company is one SEC number, counted once however many names it stood for.
  3. HOW OFTEN THE TAG CHANGES from one member month to the next, for the same name in the same index.
AND FOR THE TWO FIGURES MADE FROM TWO OTHERS (rule 9: one period for both), held in the same way to the item's own tag
     liabilities    assets less equity, for each of the two equity tags
     gross profit   revenue (the first of its tags that has the period) less cost of revenue, for each of its tags and for the
                    first that has the period

THE FLAG, set before looking. A pair "differs" where more than 5% of its periods are off by more than 1%, on at least 20
companies. On fewer than 20 companies it is "too few to say". Otherwise it "agrees". AN ITEM IS BROUGHT AS ONE WHOSE TAGS MAY
MEAN DIFFERENT THINGS where any pair with a tag that supplies a member month differs or is too few to say, and also wherever
the tags' own definitions (SEC's facts files carry them) say different things, whatever the count. The definitions are read
by the lead and are not copied into the result.

WHAT IT CANNOT SEE. Two tags are compared only in companies that file both, and a company files both most often because they
differ there. A company that files one alone may mean the other by it. So "differs" is a warning and not a measure of how
wrong the item is; the share each tag supplies says how much hangs on it.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_items_tags
"""
from __future__ import annotations

from collections import defaultdict
from itertools import combinations
from pathlib import Path

from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_items_tags.json"
AGE = 200
OFF, FAR_OFF = 0.01, 0.10
MOST_OFF, FEWEST_COMPANIES = 5.0, 20


def _tag_rows(facts: dict, item: str, tag: str) -> list[dict]:
    taxonomy, name = tag.split(":") if ":" in tag else ("us-gaap", tag)
    return cover.rows_of(facts, taxonomy, name, "shares" if item in cover.IN_SHARES else "USD")


def first_filed(rows: list[dict], *, flow: bool) -> dict:
    """{(start, end): the value first filed for it}, of the facts filed in the window. A balance has no start."""
    first: dict[tuple, dict] = {}
    for row in rows:
        if not cover.FIRST_FILED <= row["filed"] <= cover.LAST_FILED:
            continue
        period = (None, row["end"])
        if flow:
            if not row.get("start"):
                continue
            days = (cover._day(row["end"]) - cover._day(row["start"])).days
            if not (75 <= days <= 290 or 350 <= days <= 380):
                continue
            period = (row["start"], row["end"])
        if period not in first or row["filed"] < first[period]["filed"]:
            first[period] = row
    return {period: float(row["val"]) for period, row in first.items()}


def differences(first: dict, other: dict) -> list[float]:
    """For each period in both, the other's figure less the first's, over the larger of the two in size."""
    out = []
    for period in sorted(set(first) & set(other), key=str):
        a, b = first[period], other[period]
        size = max(abs(a), abs(b))
        out.append((b - a) / size if size else 0.0)
    return out


def less(whole: dict, part: dict) -> dict:
    """Rule 9: one figure less another where both are of the same period, and nothing where they are not."""
    return {period: whole[period] - part[period] for period in whole if period in part}


def tally(per_company: dict) -> dict:
    """What {company: its differences} says over all of them."""
    has = {company: found for company, found in per_company.items() if found}
    every = [one for found in has.values() for one in found]

    def share(wanted) -> float | None:
        return round(100.0 * sum(map(wanted, every)) / len(every), 1) if every else None

    return {"companies": len(has), "periods": len(every), "off_by_over_1_percent": share(lambda one: abs(one) > OFF),
            "off_by_over_10_percent": share(lambda one: abs(one) > FAR_OFF), "other_is_larger": share(lambda one: one > OFF),
            "other_is_smaller": share(lambda one: one < -OFF),
            "companies_mostly_off": sum(2 * sum(abs(one) > OFF for one in found) > len(found) for found in has.values())}


def flagged(got: dict) -> str:
    if got["companies"] < FEWEST_COMPANIES:
        return "too few to say"
    return "differ" if got["off_by_over_1_percent"] > MOST_OFF else "agree"


def tag_changes(used: list) -> tuple[int, int]:
    """(changes of tag, pairs of months one after the other that both have a tag), from the tag used each month."""
    pairs = [(a, b) for a, b in zip(used, used[1:]) if a is not None and b is not None]
    return sum(a != b for a, b in pairs), len(pairs)


def one_companys_pairs(facts: dict) -> dict:
    """{what is compared: its differences} for one SEC number's facts: every pair of tags of an item, and the two made figures."""
    out, figures = {}, {}
    for table, flow in ((cover.FLOWS, True), (cover.BALANCES, False)):
        for item, tags in table.items():
            figures[item] = {tag: first_filed(_tag_rows(facts, item, tag), flow=flow) for tag in tags}
            for a, b in combinations(tags, 2):
                out[(item, a, b)] = differences(figures[item][a], figures[item][b])

    def as_listed(item: str) -> dict:
        found: dict = {}
        for of_tag in figures[item].values():
            found = of_tag | found                                     # an earlier tag's figure is kept
        return found

    assets, revenue = figures["assets"]["Assets"], as_listed("revenue")
    own_liabilities, own_gross = figures["liabilities"]["Liabilities"], figures["gross_profit"]["GrossProfit"]
    for tag, equity in figures["equity"].items():
        out[("liabilities, made", "Liabilities", f"Assets less {tag}")] = differences(own_liabilities, less(assets, equity))
    for tag, cost in {**figures["cost_of_revenue"], "the first that has the period": as_listed("cost_of_revenue")}.items():
        out[("gross_profit, made", "GrossProfit", f"revenue less {tag}")] = differences(own_gross, less(revenue, cost))
    return out


def one_set(job: tuple) -> tuple[dict, dict]:
    """({day: {item: which tag supplies it}}, {SEC number: one_companys_pairs}) for one set of filings. Each file is read once."""
    from research.lab import company_numbers as numbers

    parts, days = job
    read = [(cik, cover._facts_file(cik), last) for cik, last in parts]
    read = [one for one in read if one[1] is not None]
    if not read:
        return {}, {}
    series = cover.series_of(numbers.facts_together([(facts, last) for _, facts, last in read]))
    out = {}
    for day in days:
        got = {item: cover.newest(by_tag, day, max_age=AGE) for item, by_tag in series.items()}
        out[day] = {item: found[0] for item, found in got.items() if found}
    return out, {cik: one_companys_pairs(facts) for cik, facts, _ in read}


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
                rows.append((index, key, parts, month.as_of))
                if parts:
                    jobs[parts].add(month.as_of)
    asked = [(parts, sorted(days)) for parts, days in jobs.items()]
    companies = sorted({cik for parts in jobs for cik, _ in parts})
    used, pairs = {}, {}                                                 # a number read for two sets gives the same pairs twice
    with ProcessPoolExecutor(cover.WORKERS, initializer=cover.start_worker) as pool:
        for (parts, _), (at, of_companies) in zip(asked, pool.map(one_set, asked, chunksize=8)):
            used[parts] = at
            pairs.update(of_companies)

    lists = {**cover.FLOWS, **cover.BALANCES}
    total, supplied, by_name = defaultdict(int), defaultdict(int), defaultdict(list)
    for index, key, parts, day in rows:                                  # each name's months are in order
        total[index] += 1
        at = used.get(parts, {}).get(day, {})
        for item in lists:
            by_name[(item, index, key)].append(at.get(item))
            if item in at:
                supplied[(item, at[item], index)] += 1
    changes = defaultdict(lambda: [0, 0])
    for (item, index, _), found in by_name.items():
        changed, both = tag_changes(found)
        changes[(item, index)][0] += changed
        changes[(item, index)][1] += both

    compared = {what: tally({cik: got.get(what, []) for cik, got in pairs.items()}) for what in next(got for got in pairs.values() if got)}
    items = {}
    for item, tags in lists.items():
        items[item] = {"kind": "twelve months" if item in cover.FLOWS else "balance",
                       "tags": [{"tag": tag, **{index: round(100.0 * supplied[(item, k, index)] / total[index], 1) for index in ("sp500", "sp400")},
                                 "member_months": sum(supplied[(item, k, index)] for index in ("sp500", "sp400"))} for k, tag in enumerate(tags)],
                       "changes_of_tag": {index: {"changes": changes[(item, index)][0], "of": changes[(item, index)][1]} for index in ("sp500", "sp400")}}
    result = {"what": "the 37 items, who supplies each and whether its tags agree; the method is the script's own text", "no_return_read": True,
              "member_months": dict(total), "sets_of_filings": len(asked), "companies": len(companies),
              "companies_with_a_facts_file": sum(bool(got) for got in pairs.values()), "items": items,
              "pairs": [{"item": item, "earlier": a, "later": b, "flag": flagged(got), **got} for (item, a, b), got in compared.items()]}
    print(results.write_new(RESULT, result).name, dict(total), len(asked), "sets of filings,", len(companies), "companies")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
