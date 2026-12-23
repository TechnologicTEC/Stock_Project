"""
CHECK 1 OF THE FILED FIGURES: EVERY FIGURE A FEATURE WOULD BE HANDED, READ A SECOND WAY, and what the table covers. The method
and the pass rule are this text, committed before the table is made. NO RETURN IS READ, NO CALL IS MADE.

THE FIRST WAY is a feature's own: the lab's settings, a panel, a view of each month, research.lab.features.filed.figures.
THE SECOND WAY is the design's coverage count (filings_coverage.py), the code that made the design's page, on the approved lists of
tags. It shares no code with the table: it reads SEC's facts files, by the filing day alone. A figure made from two others is put
together here from its two readings.

COMPARED for every member month of January 2016 to May 2024, each index and each of the 40 items: whether there is a figure, and if
so its tag, its period's last day, its value, and whether it stands in for revenue. Share counts are compared before splits.

THE PASS RULE. The two agree in every member month, but for one difference that a rule explains and code can tell: RULE 1, where
the company has a report that SEC accepted after its filing day, and the two agree once the second way waits for the acceptance
day. Every other difference counts as unexplained until it has been read. One kind is marked "may be rule 9": the second way does
not know the first days of its twelve months, so it makes a figure from two halves that begin over 5 days apart and the table does
not. AND THE PAGE: for each item whose tags did not change, the share
of member months the table covers by its own tags is the design's, to the one decimal it prints, in each index and in all years
together; a difference of one step is allowed only where rule 1 explained a member month of that item.

COUNTED, deciding nothing:
  coverage            by item, index and year, beside the old page's, and the well-known signals (filings_coverage.SIGNALS)
                      counted again from the table's items
  where a loss falls  for each item that lost a tag, the member months the old list covered and the new does not, by year. It
                      falls "mainly in 2016 to 2018" where those 36 of the 101 months hold more than half of it
  an older period     member months whose figure comes from the first tag in date though a later tag (or the made figure) has one
                      in date with a newer period, by item and year. Over 1% of an index's member months: brought to the owner
  a blank read as zero   rule 7. Of the member months with operating cash flow and no figure for a cash-flow line: how many
                      where the company did file a figure other than zero for that line, under any tag of the list as it stood
                      before the changes, for a period that ended in the twelve months of that operating cash flow
  transition reports  member months whose figure would be another, or there at all, if 10-KT and 10-QT were read

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_check_two_ways
"""
from __future__ import annotations

import json
import types
from collections import defaultdict
from datetime import date
from pathlib import Path

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_check_two_ways.json"
PAGE = Path(__file__).resolve().parent / "results" / "filings_coverage.json"
CASH_LINES = ("capital_spending", "dividends_paid", "buybacks", "shares_sold", "debt_raised", "debt_repaid")
TRANSITION = {"10-KT", "10-QT"}
SINCE = date(2014, 1, 1)                                   # no figure in date in the window has a period that ended before it
EARLY, MAINLY, MOST_OLDER = {"2016", "2017", "2018"}, 0.5, 1.0
OLD = {**cover.FLOWS, **cover.BALANCES}
# cover.twelve_months and cover.balances, giving every period and not the newest known on each day alone
_ALL = {**vars(cover), "_steps": lambda ready: ready}
every_twelve = types.FunctionType(cover.twelve_months.__code__, _ALL)
every_balance = types.FunctionType(cover.balances.__code__, _ALL)


def second_reading(facts: dict, accepted: dict | None = None, *, forms=None) -> dict:
    """{item: [(tag, [(day known, period end, value, is it a full year as filed)])]}: every period, the made figures last.
    accepted: wait for these acceptance days too (None: by the filing day alone). forms: report forms read as well."""
    def rows(tag: str, unit: str) -> list[dict]:
        taxonomy, name = tag.split(":") if ":" in tag else ("us-gaap", tag)
        node = {"facts": {taxonomy: {name: {"units": {unit: (((facts["facts"].get(taxonomy) or {}).get(name) or {}).get("units", {}).get(unit, []))}}}}}
        if forms:
            found = [dict(row, form="10-Q" if (row.get("form") or "").split("/")[0] in forms else row.get("form")) for row in node["facts"][taxonomy][name]["units"][unit]]
            node["facts"][taxonomy][name]["units"][unit] = found
        got = cover.rows_of(node, taxonomy, name, unit)
        if accepted:
            got = [dict(row, filed=max(row["filed"], accepted.get(row["accn"], date.min).isoformat())) for row in got]
        return got

    def read(tag: str, item) -> list[tuple]:
        if (tag, item.flow) not in kept:
            found = rows(tag, item.unit)
            if item.flow:
                years = [row for row in found if row.get("start") and 350 <= (cover._day(row["end"]) - cover._day(row["start"])).days <= 380]
                whole = {(known, end, value) for known, end, value in every_twelve(years)}
                kept[(tag, item.flow)] = [(*one, one in whole) for one in every_twelve(found)]
            else:
                kept[(tag, item.flow)] = [(*one, False) for one in every_balance(found)]
            kept[(tag, item.flow)] = [one for one in kept[(tag, item.flow)] if one[1] >= SINCE]
        return kept[(tag, item.flow)]

    kept: dict = {}
    out = {}
    for name, item in filed.ITEMS.items():
        out[name] = [(tag, read(tag, item)) for tag in item.tags]
        if item.parts:
            for label, a, b in item.parts.labels():
                seconds = defaultdict(list)
                for one in read(b, item):
                    seconds[one[1]].append(one)
                out[name].append((label, [(max(x[0], y[0]), x[1], x[2] + item.parts.sign * y[2], x[3] and y[3]) for x in read(a, item) for y in seconds[x[1]]]))
    return out


def newest_of(rows: list[tuple], day: date, *, max_age: int, years_only: bool = False) -> tuple | None:
    """(period end, value) of the newest period known on the day, as first made public."""
    there = [one for one in rows if one[0] <= day and (day - one[1]).days <= max_age and (one[3] or not years_only)]
    if not there:
        return None
    end = max(one[1] for one in there)
    known, _, value, _ = min((one for one in there if one[1] == end), key=lambda one: (one[0], not one[3]))
    return end, value


def second_way(reading: dict, name: str, day: date) -> tuple | None:
    """(tag, period end, value, stands in) by the approved rules, or None."""
    item = filed.ITEMS[name]

    def pick(rows: list, *, max_age: int, years_only: bool = False):
        for tag, found in rows[:len(item.tags)]:
            got = newest_of(found, day, max_age=max_age, years_only=years_only)
            if got:
                return tag, *got
        made = [(tag, *got) for tag, found in rows[len(item.tags):] if (got := newest_of(found, day, max_age=max_age, years_only=years_only))]
        return max(made, key=lambda one: one[1]) if made else None                    # the first of the newest: max keeps the first

    got = pick(reading[name], max_age=200)
    if got:
        return *got, False
    if name == "revenue":
        got = pick(reading[name], max_age=400, years_only=True)
        return (*got, True) if got else None
    if name == "gross_profit":
        revenue = second_way(reading, "revenue", day)
        if revenue and revenue[3]:
            of_it = [(tag, found) for tag, found in reading[name] if tag.startswith(revenue[0] + " less ")]
            for tag, found in of_it:
                there = [one for one in found if one[0] <= day and one[1] == revenue[1] and one[3]]
                if there:
                    return tag, revenue[1], min(there)[2], True
    return None


def older_than_a_later_tag(reading: dict, name: str, day: date) -> bool:
    ends = [got[0] if got else None for got in (newest_of(found, day, max_age=200) for _, found in reading[name])]
    first = next((k for k, end in enumerate(ends) if end), None)
    if first is None or first >= len(filed.ITEMS[name].tags):
        return False
    return any(end and end > ends[first] for end in ends[first + 1:])


def filed_but_blank(facts: dict, name: str, day: date, cash_end: date) -> bool:
    """Whether a figure other than zero was filed by the day for the line, under any tag of its old list, for a period that ended in
    the twelve months to `cash_end`."""
    for tag in dict.fromkeys(OLD[name] + filed.ITEMS[name].tags):
        for row in cover.rows_of(facts, "us-gaap", tag, "USD"):
            if row["val"] and row["filed"] <= day.isoformat() and 0 <= (cash_end - cover._day(row["end"])).days < 365:
                return True
    return False


def one_set(job: tuple) -> dict:
    parts, days = job
    facts, accepted = make.read_parts(parts)
    if facts is None:
        return {}
    every = [row for taxonomy in facts["facts"].values() for node in taxonomy.values() for rows in node["units"].values() for row in rows]
    plain = second_reading(facts)
    waits = second_reading(facts, accepted) if any(row["accn"] in accepted and accepted[row["accn"]].isoformat() > row["filed"] for row in every) else None
    changed = second_reading(facts, forms=TRANSITION) if any((row.get("form") or "").split("/")[0] in TRANSITION for row in every) else None
    out = {}
    for day in days:
        got = {name: second_way(plain, name, day) for name in filed.ITEMS}
        cash = got["operating_cash_flow"]
        out[day] = {"plain": got, "waits": {name: other for name in filed.ITEMS if (other := second_way(waits, name, day)) != got[name]} if waits else {},
                    "older": [name for name in filed.ITEMS if older_than_a_later_tag(plain, name, day)],
                    "zero": [name for name in CASH_LINES if cash and got[name] is None and filed_but_blank(facts, name, day, cash[1])],
                    "transition": [name for name in filed.ITEMS if second_way(changed, name, day) != got[name]] if changed else []}
    return out


_SETTINGS: dict = {}


def first_way(job: tuple) -> dict:
    """{(day, key): {item: (tag, period end, value, stands in)}} for some months of one index, through the lab's own view."""
    index, labels = job
    from research.lab import run_settings
    from research.lab.features import filed as helper

    if index not in _SETTINGS:
        _SETTINGS.clear()
        settings = run_settings.for_index(index)
        _SETTINGS[index] = (settings, settings.lab_tables("filed_figures", "filed_for", "market_caps"))
    settings, tables = _SETTINGS[index]
    months = [month for month in settings.months_in() if month.label in labels]
    panel = settings.panel(months, source=_NoSplits(), tables=tables)
    out: dict = {}
    for month in months:
        view = panel.at(month.as_of)
        caps = helper.market_caps(view)
        for key in view.keys():
            out[(month.as_of, key)] = {"market_cap": True} if caps[key] == caps[key] else {}
        for item in filed.ITEMS:
            for row in helper.figures(view, item).itertuples():
                if row.value == row.value:
                    out[(month.as_of, row.Index)][item] = (row.tag, row.period_end, row.value, row.stands_in)
        panel.forget(month.as_of)
    return out


class _NoSplits:
    """A source that hands over a name with no splits: share counts are compared as filed."""

    @staticmethod
    def name(key, as_of, entry):
        return types.SimpleNamespace(splits=())


def alike(one, other) -> bool:
    if one is None or other is None:
        return one is other
    return one[0] == other[0] and one[1] == other[1] and abs(one[2] - other[2]) <= 1e-6 * max(1.0, abs(one[2])) and bool(one[3]) == bool(other[3])


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import company_numbers as numbers
    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    rows, jobs, months_of = [], defaultdict(set), {}
    for index in make.INDEXES:
        settings = run_settings.for_index(index)
        source, months = settings.source(), settings.months_in()
        months_of[index] = [month.label for month in months]
        for month in months:
            for key in settings.members[month.label]:
                parts = tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, source.earlier, source.carried))
                rows.append((index, month.label[:4], key, parts, month.as_of))
                if parts:
                    jobs[parts].add(month.as_of)
    asked = [(parts, sorted(days)) for parts, days in jobs.items()]
    halves = [(index, frozenset(labels[k::2])) for index, labels in months_of.items() for k in range(2)]
    with ProcessPoolExecutor(cover.WORKERS, initializer=cover.start_worker) as pool:
        handed: dict = {}
        for (index, _), got in zip(halves, pool.map(first_way, halves)):
            handed.update({(index, *where): found for where, found in got.items()})
        second = dict(zip([job[0] for job in asked], pool.map(one_set, asked, chunksize=8)))

    total, count = defaultdict(int), defaultdict(int)
    unexplained, explained = [], defaultdict(int)
    for index, year, key, parts, day in rows:
        mine, other = handed[(index, day, key)], second.get(parts, {}).get(day)
        blank = {"plain": {name: None for name in filed.ITEMS}, "waits": {}, "older": [], "zero": [], "transition": []}
        other = other or blank
        have = {name for name in mine}
        for where in ((index, year), (index, "all")):
            total[where] += 1
            for name in have:
                count[("covered", name, *where)] += 1
                if name in filed.ITEMS and mine[name][0] in filed.ITEMS[name].tags and not mine[name][3]:
                    count[("own tag", name, *where)] += 1
                if name in filed.ITEMS and mine[name][3]:
                    count[("stands in", name, *where)] += 1
            for signal, inputs in cover.SIGNALS.items():
                count[("signal", signal, *where)] += cover.covered(inputs, have)
            for word in ("older", "zero", "transition"):
                for name in other[word]:
                    count[(word, name, *where)] += 1
            for name in CASH_LINES:
                count[("blank beside a cash flow", name, *where)] += "operating_cash_flow" in have and name not in have
        for name in filed.ITEMS:
            a, b = mine.get(name), other["plain"][name]
            if alike(a, b):
                continue
            if name in other["waits"] and alike(a, other["waits"][name]):
                explained[("rule 1", name, index)] += 1
            elif filed.ITEMS[name].flow and b and b[0] in filed.ITEMS[name].made and (a is None or a[0] in filed.ITEMS[name].made):
                unexplained.append({"index": index, "key": key, "day": day, "item": name, "handed": a, "second way": b, "may be": "rule 9"})
            else:
                unexplained.append({"index": index, "key": key, "day": day, "item": name, "handed": a, "second way": b})

    page = json.loads(PAGE.read_text(encoding="utf-8"))
    years = sorted({year for _, year in total})

    def table(word: str, names) -> dict:
        return {name: {index: {year: round(100.0 * count[(word, name, index, year)] / total[(index, year)], 1) for year in years} for index in make.INDEXES} for name in names}

    unchanged = [name for name, tags in OLD.items() if name in filed.ITEMS and tuple(tags) == filed.ITEMS[name].tags]
    own = table("own tag", unchanged)
    off_the_page = [{"item": name, "index": index, "page": page["at_200_days"][name][index]["all"], "table": own[name][index]["all"],
                     "rule 1": explained.get(("rule 1", name, index), 0)}
                    for name in unchanged for index in make.INDEXES if own[name][index]["all"] != page["at_200_days"][name][index]["all"]]
    not_the_page = [one for one in off_the_page if not one["rule 1"] or abs(one["page"] - one["table"]) > 0.11]
    covered = table("covered", [*filed.ITEMS, "market_cap"])
    losses = {}
    for name in OLD:
        if name in filed.ITEMS and set(OLD[name]) - set(filed.ITEMS[name].tags):
            for index in make.INDEXES:
                lost = {year: round((page["at_200_days"][name][index][year] - covered[name][index][year]) * total[(index, year)] / 100) for year in years if year != "all"}
                whole = sum(lost.values())
                losses[f"{name} {index}"] = {"member months lost": lost, "all": whole, "share in 2016 to 2018": round(sum(lost[y] for y in EARLY) / whole, 2) if whole > 0 else None,
                                             "mainly in 2016 to 2018": whole > 0 and sum(lost[y] for y in EARLY) / whole > MAINLY}
    older = table("older", filed.ITEMS)
    result = {"what": "every figure a feature would be handed, read a second way; the method is the script's own text", "no_return_read": True,
              "member_months": {f"{index} {year}": n for (index, year), n in sorted(total.items())}, "compared": len(rows) * len(filed.ITEMS),
              "passes": not unexplained and not not_the_page, "explained": {" | ".join(what): n for what, n in sorted(explained.items())},
              "unexplained": len(unexplained), "unexplained_rows": unexplained[:400],
              "items_whose_tags_did_not_change": unchanged, "off_the_page": off_the_page, "off_the_page_and_not_by_rule_1": not_the_page,
              "covered": covered, "by_its_own_tags": table("own tag", filed.ITEMS), "stands_in": table("stands in", ("revenue", "gross_profit")),
              "signals": table("signal", cover.SIGNALS), "where_a_loss_falls": losses, "older_period": older,
              "older_period_over_1_percent": [f"{name} {index}" for name in filed.ITEMS for index in make.INDEXES if older[name][index]["all"] > MOST_OLDER],
              "blank_beside_a_cash_flow": table("blank beside a cash flow", CASH_LINES), "of_them_filed_and_not_zero": table("zero", CASH_LINES),
              "transition_reports": table("transition", filed.ITEMS)}
    print(results.write_new(RESULT, result, default=str).name, "PASSES" if result["passes"] else "DOES NOT PASS")
    print(result["compared"], "compared; explained", result["explained"], "; unexplained", len(unexplained), "; off the page", len(off_the_page), len(not_the_page))
    print("older period over 1%:", result["older_period_over_1_percent"])


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
