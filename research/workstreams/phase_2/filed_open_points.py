"""
WHAT THE CHECKS OF THE FILED FIGURES LEFT OPEN, MEASURED, so that each can be put to the owner with its size (24 Dec 2026). NO RETURN IS
READ, NO CALL IS MADE. This text is committed before the count. It changes nothing: no rule, no table. The three checks had been run and
read first (results/filed_check_two_ways.json, filed_check_engine.json, filed_check_filings.json), and the cases named here came from them.

Every count is over the member months of January 2016 to May 2024 in each index, of what a feature is handed by default.

1. TWO BASES IN ONE SUM. Twelve months are the year, plus the year to date, less the same part of the year before, each as first filed. Where
   a company changed what its accounts take in, the year can be on the new basis and the part of the year before on the old: Erie
   Indemnity's twelve-month revenue to September 2016 comes out at minus $1,860 million. The filing that gives the year to date gives the
   part of the year before again, on its own basis. COUNTED, for each flow handed as "twelve months": how often the two differ by more
   than 10% of the larger, and by more than 1%; and how often a revenue handed is below zero.
   THE SUGGESTION MEASURED: such a figure is blank where the two differ by more than 10%. Its cost is the share of member months lost.
2. A PERIOD NOT YET OVER. A fact whose period ends after the day it became public is a mistake in the filing (Penumbra's balance filed
   on 9 August 2021 is dated 30 September 2021). As first filed, it then stands in the way of the right one for that day. COUNTED: member months of a name handed at
   least one such figure.
   THE SUGGESTION MEASURED: a fact whose period ends after the day it became public is not read. How many figures handed would change
   (another value, tag or period), be blank, or be there for the first time.
3. A BANK'S REVENUE. For a bank the tag Revenues is before interest cost; the report's own "total revenue" is after it (TCF Financial, 2016:
   1,396.6 and 1,314.0 million, 82.6 million of interest apart). COUNTED, for names with an SIC code of 6000 to 6199: the member months
   with a revenue, the share of them from the tag Revenues, and the median of interest expense over revenue where both are there.
4. DEBT OVER ASSETS, by the well-known signals' own test, with long_term_debt_total as one more way to have the debt.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_open_points
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from statistics import median

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_check_two_ways as two_ways
from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_open_points.json"
FAR, OFF = 0.10, 0.01
FLOWS = [name for name, item in filed.ITEMS.items() if item.flow]


def apart(a: float, b: float) -> float:
    size = max(abs(a), abs(b))
    return abs(a - b) / size if size else 0.0


def two_bases(rows: list[dict], accepted: dict) -> dict:
    """{period end: (the part of the year before as first filed, the same part as the filing of the year to date gives it, the twelve
    months)} for every twelve months put together from three pieces, where that filing gives the part again."""
    first = filed._first_known(rows, accepted, flow=True)
    years = [(start, end) for start, end in first if 350 <= (end - start).days <= 380]
    parts = [(start, end) for start, end in first if 75 <= (end - start).days <= 290]
    given: dict = defaultdict(dict)
    for row in rows:
        if row.get("start"):
            given[(cover._day(row["start"]), cover._day(row["end"]))].setdefault(filed.known_on(row, accepted), float(row["val"]))
    out = {}
    for a, b in parts:
        whole = next((year for year in years if abs((a - year[1]).days - 1) <= 5), None)
        before = [part for part in parts if whole and abs((part[0] - whole[0]).days) <= 5 and abs((b - part[1]).days - 364) <= 9]
        if before:
            match = min(before, key=lambda part: abs((b - part[1]).days - 365))
            again = given[match].get(first[(a, b)][0])
            if again is not None:
                out.setdefault(b, (first[match][1], again, first[whole][1] + first[(a, b)][1] - first[match][1]))
    return out


def without_the_impossible(facts: dict, accepted: dict) -> dict:
    """The facts, less every one whose period ends after the day it became public."""
    return {**facts, "facts": {taxonomy: {tag: {**node, "units": {unit: [row for row in rows if not (row.get("end") and row.get("filed"))
                                                                          or cover._day(row["end"]) <= filed.known_on(row, accepted)] for unit, rows in node["units"].items()}}
                                           for tag, node in tags.items()} for taxonomy, tags in facts["facts"].items()}}


def one_set(parts: tuple) -> tuple[dict, list | None]:
    """({(tag, period end): two_bases' answer} of every tag of a flow, the set's rows without the impossible facts where it has any)."""
    facts, accepted = make.read_parts(parts)
    if facts is None:
        return {}, None
    bases, tags = {}, {tag for name in FLOWS for tag in filed.ITEMS[name].tags}
    for tag in tags:
        for end, got in two_bases(filed._rows_of(facts, tag, "USD"), accepted).items():
            bases[(tag, end)] = got
    impossible = any(row["period_end"] > row["date"] for row in filed.figures_of(facts, accepted))
    return bases, [tuple(row[name] for name in filed.COLUMNS if name != "filings") for row in filed.figures_of(without_the_impossible(facts, accepted), accepted)] if impossible else None


def handed(job: tuple) -> list[tuple]:
    """[(index, month, key, item, tag, period end, day known, value, stands in)] through the lab's own view, on the table as it is or with
    some sets' rows put in place of theirs."""
    import pandas as pd

    from research.lab import run_settings
    from research.lab.features import filed as helper

    index, labels, instead = job
    settings = run_settings.for_index(index)
    tables = settings.lab_tables("filed_figures", "filed_for", "market_caps")
    keys = None
    if instead is not None:
        frame, whose = tables["filed_figures"], tables["filed_for"]
        keys = set(whose["key"][whose["filings"].isin(set(instead)).to_numpy()])
        kept = frame[frame["filings"].isin(set(instead)).to_numpy()].iloc[:0].astype(object)
        new = pd.DataFrame([(row[0], name, *row[1:]) for name, rows in instead.items() for row in rows], columns=list(filed.COLUMNS))
        tables = {**tables, "filed_figures": pd.concat([kept, new], ignore_index=True)}
    months = [month for month in settings.months_in() if month.label in labels]
    panel, out = settings.panel(months, source=two_ways._NoSplits(), tables=tables), []
    for month in months:
        view = panel.at(month.as_of)
        for item in filed.ITEMS:
            for row in helper.figures(view, item).itertuples():
                if row.value == row.value and (keys is None or row.Index in keys):
                    out.append((index, month.label, row.Index, item, row.tag, row.period_end, row.known_on, row.value, row.stands_in))
        panel.forget(month.as_of)
    return out


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import company_numbers as numbers
    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    whose, total, labels, sics = {}, defaultdict(int), {}, {}
    for index in make.INDEXES:
        settings = run_settings.for_index(index)
        source, months = settings.source(), settings.months_in()
        labels[index] = [month.label for month in months]
        by_day = {month.as_of: month.label for month in months}
        for row in settings.lab_table("sic_codes").frame.itertuples():
            if row.date in by_day:
                sics[(index, by_day[row.date], row.key)] = row.sic
        for month in months:
            for key in settings.members[month.label]:
                total[index] += 1
                whose[(index, month.label, key)] = tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, source.earlier, source.carried))
    asked = sorted({parts for parts in whose.values() if parts}, key=filed.name_of)
    with ProcessPoolExecutor(cover.WORKERS, initializer=cover.start_worker) as pool:
        halves = [(index, frozenset(labels[index][k::2]), None) for index in make.INDEXES for k in range(2)]
        now = [row for found in pool.map(handed, halves) for row in found]
        read = dict(zip(asked, pool.map(one_set, asked, chunksize=8)))
        instead = {filed.name_of(parts): got[1] for parts, got in read.items() if got[1] is not None}
        then = [row for found in pool.map(handed, [(index, some, instead) for index, some, _ in halves]) for row in found]

    # 1. two bases
    far, off, below, lost, examples = defaultdict(int), defaultdict(int), defaultdict(int), defaultdict(int), {}
    twelve = {(parts, tag, end): got for parts, (bases, _) in read.items() for (tag, end), got in bases.items()}
    for index, month, key, item, tag, end, _, value, stands_in in now:
        if item not in FLOWS:
            continue
        if item == "revenue" and value < 0:
            below[(item, index)] += 1
            examples.setdefault(f"revenue below zero {index}", {}).setdefault(key, (end.isoformat(), value))
        pieces = [twelve.get((whose[(index, month, key)], one, end)) for one in tag.split(" less ")]
        pieces = [one for one in pieces if one is not None] if not stands_in else []
        sizes = [apart(one[0], one[1]) for one in pieces]
        off[(item, index)] += any(size > OFF for size in sizes)
        far[(item, index)] += any(size > FAR for size in sizes)
    part_1 = {item: {index: {"off_by_over_1_percent": round(100.0 * off[(item, index)] / total[index], 2), "blank_if_over_10_percent": round(100.0 * far[(item, index)] / total[index], 2),
                             "below_zero_member_months": below[(item, index)]} for index in make.INDEXES} for item in FLOWS}
    # 2. a period not yet over
    names = {name for name in instead}
    odd = {(index, month, key) for index, month, key, _, _, end, known, _, _ in now if end > known}
    before = {row[:4]: row[4:8] for row in now if filed.name_of(whose[row[:3]]) in names}
    after = {row[:4]: row[4:8] for row in then}
    part_2 = {"sets_of_filings_with_one": len(names), "member_months_handed_one": {index: sum(one[0] == index for one in odd) for index in make.INDEXES},
              "names_handed_one": sorted({one[2] for one in odd}), "figures_handed_that_change": sum(where in after and after[where] != one for where, one in before.items()),
              "figures_that_go_blank": sum(where not in after for where in before), "figures_there_for_the_first_time": sum(where not in before for where in after)}
    # 3. a bank's revenue
    banks = {where for where, sic in sics.items() if sic.isdigit() and 6000 <= int(sic) <= 6199}
    revenue = {row[:3]: row for row in now if row[3] == "revenue" and row[:3] in banks}
    interest = {row[:3]: row[7] for row in now if row[3] == "interest_expense" and row[:3] in banks}
    part_3 = {}
    for index in make.INDEXES:
        mine = {where: row for where, row in revenue.items() if where[0] == index}
        shares = [interest[where] / row[7] for where, row in mine.items() if where in interest and row[7] > 0]
        part_3[index] = {"bank_member_months": sum(where[0] == index for where in banks), "with_a_revenue": len(mine), "from_the_tag_Revenues": sum(row[4] == "Revenues" for row in mine.values()),
                         "median_interest_over_revenue_percent": round(100.0 * median(shares), 1) if shares else None, "of": len(shares)}
    # 4. debt over assets
    have = defaultdict(set)
    for row in now:
        have[row[:3]].add(row[3])
    debt = {"long_term_debt", "debt_due_in_a_year"}
    part_4 = {index: {way: round(100.0 * sum(where[0] == index and "assets" in items and bool(items & some) for where, items in have.items()) / total[index], 1)
                      for way, some in (("as counted", debt), ("with long_term_debt_total too", debt | {"long_term_debt_total"}))} for index in make.INDEXES}
    result = {"what": "what the checks left open, measured; the method is the script's own text", "no_return_read": True, "member_months": dict(total),
              "1_two_bases": part_1, "1_examples": examples, "2_a_period_not_yet_over": part_2, "3_a_banks_revenue": part_3, "4_debt_over_assets": part_4}
    print(results.write_new(RESULT, result, default=str).name)
    print("1", {item: [tuple(one.values()) for one in got.values()] for item, got in part_1.items()})
    print("1 below zero", {name: list(one.items())[:8] for name, one in examples.items()})
    print("2", {name: one if name != "names_handed_one" else len(one) for name, one in part_2.items()})
    print("3", part_3)
    print("4", part_4)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
