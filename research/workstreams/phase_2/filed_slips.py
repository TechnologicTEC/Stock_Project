"""
HOW FAR THE SLIPS THAT CHECK 5 FOUND REACH, MEASURED, so that they can be put to the owner with their size (24 Dec 2026). NO RETURN IS READ, NO
CALL IS MADE. This text is committed before the count. It changes nothing: no rule, no table. Check 5 had been run and its ten read first
(results/filed_check_extremes.json), and the cases named here came from them.

Every count is over the member months of January 2016 to May 2024 in each index, of what a feature is handed by default (read by check
1's second way, which gave the table's figure in every one of them), before a full year stands in for a revenue.

1. ANOTHER SCALE. YUM's, Arthur J. Gallagher's and PG&E's reports give a share count a million times too large, Antero Midstream's a debt a
   thousand times too large, Hill-Rom's its whole balance sheet in millions as if in dollars.
     a jump     the figure is SLIP (100) times or more above or below the same tag's last period, as public by the day. This can be told
                on the day. None where there is no earlier period, or where one of the two is zero
     shown      a filing shows it to be wrong, WITH HINDSIGHT, for this count alone: the same period is given by any other filing SLIP
                times apart; or the next period is SLIP times apart from it in the same direction and within TEN times of the last
   So a jump that is shown is a slip; a jump that is not is most often real (a holding company's balance before a merger); and one that
   is shown and no jump is a slip the day could not tell.
   THE SUGGESTION MEASURED: a balance or a share count that is a jump is blank. Its gain is the slips it takes out, its cost the rest.
   Flows are counted beside them: a cash line can be a hundred times last year's.
2. BELOW ZERO. Hill-Rom's report has its buybacks with the wrong sign. Wynn's year gives 4.7 million of shares sold and its own nine months
   841.9 million, so twelve months put together from them are minus 837 million; ruling 1 does not see it, since the nine months were
   given again unchanged and it is the year that is on another basis. COUNTED: figures below zero in a line that cannot be (LINES), by
   whether the figure is as filed or put together from pieces.
   THE SUGGESTION MEASURED: such a figure is blank. Its cost is the member months lost.

COUNTED AGAIN on 24 Dec 2026, on the table made after the owner's answer: 2 is a rule for the lines that can never be below zero, and what is
left below zero here is in the lines of LINES that are not on its list (filed-figures-items.md, Section 6); 1 is a known limit, and its
share of member months is given by item (`touched`: the shown ones, so the least it can be). The count before is _run1.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_slips
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date
from pathlib import Path

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_check_two_ways as two_ways
from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_slips.json"
SLIP, NEAR = 100.0, 10.0
MAY_BE_BELOW = {"gross_profit", "operating_income", "pretax_income", "income_tax", "net_income", "interest_expense", "operating_cash_flow", "equity", "retained_earnings",
                "minority_interest"}
LINES = [name for name in filed.ITEMS if name not in MAY_BE_BELOW]


def times(a: float, b: float) -> float:
    """How many times larger one is than the other, whatever their signs."""
    a, b = abs(a), abs(b)
    return max(a, b) / min(a, b) if a and b else 0.0


def given_again(facts: dict, tag: str, unit: str, end: date, whole: bool | None) -> list[float]:
    """Every filing's value for the very period of a balance (whole None) or of a full year as filed."""
    out = []
    for row in filed._rows_of(facts, tag, unit):
        if cover._day(row["end"]) == end and (whole is None or (row.get("start") and 350 <= (end - cover._day(row["start"])).days <= 380)):
            out.append(float(row["val"]))
    return out


def judge(facts: dict, reading: dict, name: str, day: date, kept: dict | None = None) -> dict | None:
    """{"jump": True, False or None (nothing to hold it to), "shown": bool, "below zero": "as filed", "put together" or None}, or None where
    the item is blank. kept: given_again's answers so far, for one company."""
    got = two_ways._in_date(reading, name, day)
    if got is None or got[2] is None:
        return None
    tag, end, value, whole = got[0], got[1], got[2], got[3]
    item, rows = filed.ITEMS[name], [one for one in dict(reading[name])[tag] if one[2]]
    earlier = [one for one in rows if one[1] < end and one[0] <= day]
    last = max(earlier, key=lambda one: (one[1], one[3]))[2] if earlier and value else None
    later = [one for one in rows if one[1] > end]
    following = min(later, key=lambda one: (one[1], one[0]))[2] if later else None
    kept, again = {} if kept is None else kept, []
    if tag in item.tags and (whole or not item.flow):
        if (tag, end, item.flow) not in kept:
            kept[(tag, end, item.flow)] = given_again(facts, tag, item.unit, end, whole if item.flow else None)
        again = kept[(tag, end, item.flow)]
    shown = any(times(value, other) >= SLIP for other in again) or bool(
        last and following and times(value, following) >= SLIP and times(value, last) >= SLIP and (abs(value) > abs(following)) == (abs(value) > abs(last))
        and times(last, following) <= NEAR)
    return {"jump": None if last is None else times(value, last) >= SLIP, "shown": shown,
            "below zero": ("as filed" if whole or not item.flow else "put together") if value < 0 and name in LINES else None}


def one_set(job: tuple) -> list[tuple]:
    """[(day, item, tag, period end, value, judge's answer)] of each figure that is any of the things counted."""
    parts, days = job
    facts, _ = make.read_parts(parts)
    if facts is None:
        return []
    reading, out, known = two_ways.second_reading(facts), [], {}
    for day in days:
        for name in filed.ITEMS:
            said = judge(facts, reading, name, day, known)
            if said and (said["jump"] or said["shown"] or said["below zero"]):
                tag, end, value = two_ways._in_date(reading, name, day)[:3]
                out.append((day, name, tag, end, value, said))
    return out


def touched(count: dict, total: dict) -> dict:
    """{item: {index: the share (%) of its member months whose figure is shown to be at another scale}}, for every item."""
    return {name: {index: round(100.0 * sum(count.get((word, name, index), 0) for word in ("a jump that is shown", "shown and no jump")) / months, 2) for index, months in total.items()}
            for name in filed.ITEMS}


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import company_numbers as numbers
    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    total, months_of, days_of = defaultdict(int), defaultdict(list), defaultdict(set)
    for index in make.INDEXES:
        settings = run_settings.for_index(index)
        source = settings.source()
        for month in settings.months_in():
            for key in settings.members[month.label]:
                total[index] += 1
                parts = tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, source.earlier, source.carried))
                if parts:
                    months_of[(parts, month.as_of)].append((index, key))
                    days_of[parts].add(month.as_of)
    asked = [(parts, sorted(days)) for parts, days in days_of.items()]
    with ProcessPoolExecutor(make.WORKERS, initializer=cover.start_worker) as pool:
        found = dict(zip([parts for parts, _ in asked], pool.map(one_set, asked, chunksize=8)))
    count, companies, cases = defaultdict(int), defaultdict(set), {}
    for parts, rows in found.items():
        for day, name, tag, end, value, said in rows:
            words = [word for word, there in (("a jump that is shown", said["jump"] and said["shown"]), ("a jump that is not", said["jump"] and not said["shown"]),
                                              ("shown and no jump", said["shown"] and not said["jump"]), (f"below zero, {said['below zero']}", said["below zero"])) if there]
            for index, key in months_of[(parts, day)]:
                for word in words:
                    count[(word, name, index)] += 1
                    companies[(word, name)].add(parts)
                    case = cases.setdefault((word, name, filed.name_of(parts), end.isoformat()), {"what": word, "item": name, "key": key, "filings": filed.name_of(parts), "tag": tag,
                                                                                                  "period_end": end.isoformat(), "value": value, "member months": 0})
                    case["member months"] += 1
    every = sorted({word for word, _, _ in count})
    by_item = {word: {name: {**{index: count[(word, name, index)] for index in make.INDEXES}, "companies": len(companies[(word, name)])} for name in filed.ITEMS if (word, name) in companies}
               for word in every}
    kinds = {"balances": [n for n, i in filed.ITEMS.items() if not i.flow and i.unit == "USD"], "share counts": [n for n, i in filed.ITEMS.items() if i.unit == "shares"],
             "flows": [n for n, i in filed.ITEMS.items() if i.flow]}
    summed = {word: {kind: {**{index: sum(count[(word, name, index)] for name in names) for index in make.INDEXES},
                            "companies": len(set().union(*(companies[(word, name)] for name in names)))} for kind, names in kinds.items()} for word in every}
    result = {"what": "how far the slips that check 5 found reach; the method is the script's own text", "the_method": __doc__, "no_return_read": True, "member_months": dict(total),
              "share_of_member_months_at_another_scale": touched(count, total), "figures_by_kind": summed, "by_item": by_item, "cases": sorted(cases.values(), key=lambda one: (one["what"], one["item"], one["filings"], one["period_end"]))}
    print(results.write_new(RESULT, result, default=str).name, "member months", dict(total))
    for word in every:
        print(word, summed[word])


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
