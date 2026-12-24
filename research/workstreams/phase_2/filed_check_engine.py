"""
CHECK 2 OF THE FILED FIGURES: THE ITEMS IT SHARES WITH one.pit, VALUE BY VALUE. The method and the pass rule are this text, committed
before the table is made. NO RETURN IS READ, NO CALL IS MADE. one.pit, the engine and the controls are read and not changed.

one.pit is the engine's own reading of the same facts (engine.data_sources.edgar_fundamentals.pit_series_from_facts), one value for
each period end, the first filed under any of its tags. Its flows are single quarters. COMPARED, for every set of filings that
stands for a member, each period that ended from 1 January 2015 on and was filed by 31 May 2024:
  balances   equity, assets, liabilities, long_term_debt, and shares (against shares_engine_tag): the engine's value and day against
             the table's row for the same day, under the first tag on the item's list that has one, else its made figure
  flows      revenue, gross_profit, net_income: the engine's quarter and the three before it, each 80 to 100 days apart, added up,
             against the table's twelve months to the same day. The same is within 1%, since each quarter is rounded

EVERY DIFFERENCE IS PUT DOWN TO A RULE BY CODE, or is unexplained:
  rule 1       the value is the same and the table's day is later, because SEC accepted the report after its filing day
  item list    the engine's value came from another tag than the table's: the approved order, a dropped tag, or a made figure
  rule 8       the engine's value is not in US dollars, or is under a tag of another taxonomy (IFRS)
  rule 2       flows alone: all four quarters are the table's own tag, and as first filed they do not add up to the twelve months as
               first filed: a quarter was restated or reclassified before the year was filed
  none there   flows alone: the table has no twelve months to that day. Rule 2 makes them from a year and parts of years under one
               tag, never from four quarters. Counted and listed, not failed
AND TWO MORE since the owner's rulings of 24 Dec 2026 on report 02b, Section 5, written here before the new table was made:
  two bases    flows alone: the table's twelve months to that day are blank, their pieces being on two bases. Never "the same"
  a period not over   the engine's value, or one of its four quarters, is of a period that ends after the day it was filed. The engine
               reads such a fact and the table does not
  below zero   the table's figure is blank, being below zero, or made from one that is, in a line that can never be (his ruling later
               that day). Never "the same"
THE PASS RULE: nothing is unexplained. The rule 2 ones are counted by size, and the ten largest are printed to be read.

The run of 23 Dec, on the table before those rulings, is results/filed_check_engine_run1.json, and the one before the last of them _run2.
RUN A FOURTH TIME that day, after the decisions on the red team's review: the same rule. No figure changed for them, so what it gives should be
what _run3 gave, less the sets of filings that stand for no member any more.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_check_engine
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_check_engine.json"
BALANCES = {"equity": "equity", "assets": "assets", "liabilities": "liabilities", "long_term_debt": "long_term_debt", "shares": "shares_engine_tag"}
FLOWS = ("revenue", "gross_profit", "net_income")
SINCE, FILED_BY, SAME = date(2015, 1, 1), date(2024, 5, 31), 0.01


def tags_that_gave(facts: dict, metric: str, end: str, value: float, day: str) -> set:
    """The engine's tags for the metric that have this value for this period end, filed this day: (taxonomy, tag, unit)."""
    from engine.data_sources import edgar_fundamentals as engine

    tags, _, is_flow = engine.METRIC_SPEC[metric]
    out = set()
    for taxonomy in ("us-gaap", "ifrs-full"):
        for tag in tags:
            for unit, rows in ((facts["facts"].get(taxonomy) or {}).get(tag) or {}).get("units", {}).items():
                for row in rows:
                    if row.get("end") == end and row.get("filed") == day and row.get("val") is not None and float(row["val"]) == value \
                            and engine._accepted_form(row.get("form")) and (not is_flow or engine._period_kind(row.get("start"), end)):
                        out.add((taxonomy, tag, unit))
    return out


def the_tables_row(rows: list[dict], item: str, end: date, kinds: set) -> dict | None:
    """The row for one period end under the first tag on the item's list that has one, then its made figures."""
    there = {}
    for row in rows:
        if row["period_end"] == end and row["kind"] in kinds:
            blank = (filed.BLANKED, filed.BELOW)
            place = (row["kind"] in blank, row["date"])                                              # a blanked one only where the tag has no other
            if row["tag"] not in there or place < (there[row["tag"]]["kind"] in blank, there[row["tag"]]["date"]):
                there[row["tag"]] = row
    return next((there[tag] for tag in filed.ITEMS[item].tags + filed.ITEMS[item].made if tag in there), None)


def in_other_money(gave: set) -> bool:
    return bool(gave) and all(taxonomy != "us-gaap" or unit not in ("USD", "shares") for taxonomy, _, unit in gave)


def judge_balance(row: dict | None, value: float, day: date, gave: set, accepted_late: bool, end: date | None = None) -> str:
    """What a balance's comparison comes to. `end`: the last day of the engine's period."""
    if row is not None and row.get("kind") == filed.BELOW:
        return "below zero"
    if row is not None and row["value"] == value and row["date"] == day:
        return "the same"
    if end is not None and end > day:
        return "a period not over"
    if in_other_money(gave):
        return "rule 8"
    if row is None:
        return "unexplained"
    if row["tag"] not in {tag for _, tag, _ in gave}:
        return "item list"
    return "rule 1" if row["value"] == value and row["date"] > day and accepted_late else "unexplained"


def judge_flow(row: dict | None, total: float, gave: list[set], early: bool = False) -> str:
    """What four quarters against twelve months come to. `gave`: the tags that gave each quarter. `early`: one of the quarters ends
    after the day it was filed."""
    if row is None:
        return "the table has none"
    if row.get("kind") in (filed.BLANKED, filed.BELOW):
        return row["kind"]
    if abs(row["value"] - total) <= SAME * max(abs(total), abs(row["value"])):
        return "the same"
    if early:
        return "a period not over"
    if any(in_other_money(one) for one in gave):
        return "rule 8"
    if any(row["tag"] not in {tag for _, tag, _ in one} for one in gave):
        return "item list"
    return "rule 2"


def one_set(parts: tuple) -> list[tuple]:
    from engine.data_sources import edgar_fundamentals as engine

    facts, accepted = make.read_parts(parts)
    if facts is None:
        return []
    late = any(number in accepted and accepted[number].isoformat() > row["filed"] for taxonomy in facts["facts"].values() for node in taxonomy.values()
               for rows in node["units"].values() for row in rows for number in (row["accn"],))
    ours = defaultdict(list)
    for row in filed.figures_of(facts, accepted):
        ours[row["item"]].append(row)
    pit, out, name = engine.pit_series_from_facts(facts), [], filed.name_of(parts)
    for metric, item in BALANCES.items():
        for one in pit[metric]:
            end, day = cover._day(one["end"]), cover._day(one["filed"])
            if end < SINCE or day > FILED_BY:
                continue
            row, gave = the_tables_row(ours[item], item, end, {filed.BALANCE, filed.BELOW}), tags_that_gave(facts, metric, one["end"], float(one["value"]), one["filed"])
            verdict = judge_balance(row, float(one["value"]), day, gave, late, end)
            if row is None and verdict == "unexplained" and not {tag for _, tag, _ in gave} & set(filed.ITEMS[item].tags):
                verdict = "item list"                                       # a tag that was dropped, with nothing to make the figure from
            out.append((item, verdict, name, one["end"], float(one["value"]), row and row["value"], row and row["tag"], sorted(tag for _, tag, _ in gave)))
    for item in FLOWS:
        quarters = {cover._day(one["end"]): one for one in pit[item]}
        for end in sorted(quarters):
            four, at = [quarters[end]], end
            while len(four) < 4:
                before = next((other for other in quarters if 80 <= (at - other).days <= 100), None)
                if before is None:
                    break
                four.append(quarters[before])
                at = before
            if end < SINCE or len(four) < 4 or max(one["filed"] for one in four) > FILED_BY.isoformat():
                continue
            total = sum(float(one["value"]) for one in four)
            gave = [tags_that_gave(facts, item, one["end"], float(one["value"]), one["filed"]) for one in four]
            row = the_tables_row(ours[item], item, end, {filed.TWELVE, filed.YEAR, filed.BLANKED, filed.BELOW})
            early = any(one["end"] > one["filed"] for one in four)
            out.append((item, judge_flow(row, total, gave, early), name, end.isoformat(), total, row and row["value"], row and row["tag"], sorted({tag for one in gave for _, tag, _ in one})))
    return out


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    sets = set()
    for index in make.INDEXES:
        settings = run_settings.for_index(index)
        source = settings.source()
        for month in settings.months_in():
            for key in settings.members[month.label]:
                sets.add(make.parts_for(key, month, source))
    asked = sorted((parts for parts in sets if parts), key=filed.name_of)
    with ProcessPoolExecutor(make.WORKERS, initializer=cover.start_worker) as pool:
        rows = [row for found in pool.map(one_set, asked, chunksize=8) for row in found]
    count = defaultdict(Counter)
    for row in rows:
        count[row[0]][row[1]] += 1
    names = ("item", "verdict", "filings", "period_end", "engine", "table", "table_tag", "engine_tags")
    unexplained = [dict(zip(names, row)) for row in rows if row[1] == "unexplained"]
    apart = sorted((row for row in rows if row[1] == "rule 2"), key=lambda row: -abs(row[4] - row[5]) / max(abs(row[4]), abs(row[5])))
    sizes = Counter(next(word for line, word in ((0.02, "1% to 2%"), (0.10, "2% to 10%"), (9e9, "over 10%")) if abs(row[4] - row[5]) / max(abs(row[4]), abs(row[5])) <= line) for row in apart)
    result = {"what": "the items shared with one.pit, value by value; the method is the script's own text", "the_method": __doc__, "no_return_read": True, "sets_of_filings": len(asked),
              "compared": len(rows), "passes": not unexplained, "by_item": {item: dict(found) for item, found in count.items()}, "unexplained": unexplained[:400],
              "rule_2_by_size": dict(sizes), "rule_2_largest": [dict(zip(names, row)) for row in apart[:10]],
              "flows_the_table_lacks": [dict(zip(names, row)) for row in rows if row[1] == "the table has none"][:100]}
    print(results.write_new(RESULT, result, default=str).name, "PASSES" if result["passes"] else "DOES NOT PASS", len(rows), "compared,", len(unexplained), "unexplained")
    for item, found in result["by_item"].items():
        print(" ", item, found)
    print("rule 2 by size", result["rule_2_by_size"])


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
