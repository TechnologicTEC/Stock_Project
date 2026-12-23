"""
WHAT CHANGED BETWEEN THE TABLE OF FILED FIGURES OF 23 DEC 2026 AND THE ONE OF 24 DEC, and three counts the report needs. It decides nothing and
changes nothing. NO RETURN IS READ, NO CALL IS MADE.

  the rows        each figure (filings, item, tag, period, as a full year or not) of the two tables, the marks left out: the same; blank for
                  two bases; gone, there for the first time, or with another value or day. Those last three are put down to a period
                  not yet over where the company has such a fact under a tag of the figure, and else to the other change made that day:
                  of several ways to put twelve months together the one first made public is kept, where before a year or a part given
                  again later with its days a little off could take its place
  every version   ruling 1 is read as every version public by the day, held to the first. How many blanks turn on that: those where the
                  newest version alone is within 10% of the first
  market caps     the lab's own market cap of each case of a share count that filed_slips.py shows to be wrong, in the months of the
                  index the company was in while it was handed: how many are over ten trillion dollars or under ten million, which would say
                  that the slip reached them
  a narrow rule   filed_slips.py's jumps for the share counts and for assets, liabilities and equity alone, in member months

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_table_changes
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.phase_2 import filings_coverage as cover

HERE = Path(__file__).resolve().parent / "results"
RESULT, SLIPS = HERE / "filed_table_changes.json", HERE / "filed_slips.json"
NARROW = ("shares_engine_tag", "shares_cover_page", "assets", "liabilities", "equity")
KEY = ["filings", "item", "tag", "period_end", "whole"]
HIGH, LOW = 1e13, 1e7


def changes(old: pd.DataFrame, new: pd.DataFrame, early: set) -> dict:
    """{what became of a figure: how many}. early: {(filings, tag)} with a fact whose period ends after it became public."""
    def laid(frame: pd.DataFrame) -> pd.DataFrame:
        frame = frame[(frame["kind"] != filed.MARK).to_numpy()]
        out = pd.DataFrame({name: frame[name].astype(str) for name in ("filings", "item", "tag", "kind")})
        return out.assign(period_end=pd.to_datetime(frame["period_end"]), date=pd.to_datetime(frame["date"]), value=frame["value"].astype(float), whole=out["kind"] == filed.YEAR)

    both = laid(old).merge(laid(new), on=KEY, how="outer", suffixes=("", "_new"), indicator="side")
    paired = both["side"] == "both"
    same = paired & (both["date"] == both["date_new"]) & (both["value"] == both["value_new"])
    blank = paired & (both["kind_new"] == filed.BLANKED)
    out = Counter({"the same": int(same.sum()), "blank for two bases": int(blank.sum())})
    for row in both[~same & ~blank].itertuples(index=False):
        what = {"left_only": "gone", "right_only": "there for the first time"}.get(row.side, "another value or day")
        why = "a period not yet over" if any((row.filings, tag) in early for tag in row.tag.replace(" plus ", " less ").split(" less ")) else "the way first made public"
        out[f"{what}: {why}"] += 1
    return dict(out)


def newest_alone(given: list, known: date) -> tuple[bool, bool]:
    """research.lab.filed_figures._second_versions with the newest version public by the day alone held to the first."""
    _, value, filing = given[0]
    others = [other for day, other, its in given[1:] if day <= known and (its != filing or other != value)]
    return bool(others), bool(others) and filed._far_apart(value, others[-1])


def blanks(rows: list[dict], accepted: dict) -> tuple[int, int]:
    """(how many twelve months of one tag are blank, how many of them would not be by newest_alone)."""
    rows = filed._over_when_filed(rows, accepted)
    first, versions, kept = filed._first_known(rows, accepted, flow=True), filed._versions(rows, accepted), filed._second_versions

    def ends() -> set:
        return {one[2] for one in filed._twelve_months(first, versions) if one[3] == filed.BLANKED}

    by_all = ends()
    try:
        filed._second_versions = newest_alone                       # in this process alone, for the count
        by_newest = ends()
    finally:
        filed._second_versions = kept
    return len(by_all), len(by_all - by_newest)


def one_set(parts: tuple) -> tuple[list, int, int]:
    """([the tags with a period not over], the blanks, those that turn on a version that is not the newest)."""
    facts, accepted = make.read_parts(parts)
    if facts is None:
        return [], 0, 0
    early, counted = [], [0, 0]
    for tag, item in {tag: item for item in filed.ITEMS.values() for tag in item.tags + (item.parts.first + item.parts.second if item.parts else ())}.items():
        rows = filed._rows_of(facts, tag, item.unit)
        if len(filed._over_when_filed(rows, accepted)) < len(rows):
            early.append(tag)
        if item.flow:
            counted = [one + more for one, more in zip(counted, blanks(rows, accepted))]
    return early, *counted


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import company_numbers as numbers
    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    slips = json.loads(paths.must_exist(SLIPS).read_text(encoding="utf-8"))
    wrong = [case for case in slips["cases"] if case["item"] in ("shares_engine_tag", "shares_cover_page") and case["what"] in ("a jump that is shown", "shown and no jump")]
    sets, caps, frames = set(), [], {}
    for index in make.INDEXES:
        settings = run_settings.for_index(index)
        source, tables = settings.source(), settings.lab_tables("filed_figures", "filed_for", "market_caps")
        for month in settings.months:
            for key in settings.members[month.label]:
                sets.add(tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, source.earlier, source.carried)))
        frames[index] = tables["filed_figures"]
        mine, cap = tables["filed_for"], tables["market_caps"].set_index(["date", "key"])["market_cap"]
        in_window = {month.as_of for month in settings.months_in()}
        for case in wrong:
            end = date.fromisoformat(case["period_end"])
            for row in mine[(mine["filings"] == case["filings"]).to_numpy()].itertuples():
                if row.date in in_window and end < row.date <= end + timedelta(days=200) and (row.date, row.key) in cap.index:
                    caps.append({"index": index, "key": row.key, "day": row.date.isoformat(), "market_cap": float(cap[(row.date, row.key)])})
    asked = sorted((parts for parts in sets if parts), key=filed.name_of)
    with ProcessPoolExecutor(make.WORKERS, initializer=cover.start_worker) as pool:
        found = dict(zip([filed.name_of(parts) for parts in asked], pool.map(one_set, asked, chunksize=8)))
    early = {(name, tag) for name, (tags, _, _) in found.items() for tag in tags}
    rows = {index: changes(pd.read_parquet(paths.panels("phase2") / f"filed_figures_{index}_run1.parquet"), frames[index], early) for index in make.INDEXES}
    odd = [one for one in caps if not LOW <= one["market_cap"] <= HIGH]
    narrow = {word: {name: slips["by_item"].get(word, {}).get(name, {"sp500": 0, "sp400": 0, "companies": 0}) for name in NARROW} for word in ("a jump that is shown", "a jump that is not", "shown and no jump")}
    result = {"what": "what changed between the two tables, and three counts for the report; the method is the script's own text", "the_method": __doc__, "no_return_read": True,
              "rows": rows, "blanks_by_tag": sum(one[1] for one in found.values()), "of_them_by_a_version_that_is_not_the_newest": sum(one[2] for one in found.values()),
              "market_caps_beside_a_wrong_share_count": len(caps), "market_caps_out_of_all_reason": odd, "highest": max((one["market_cap"] for one in caps), default=None),
              "lowest": min((one["market_cap"] for one in caps), default=None), "a_narrow_rule": narrow,
              "a_narrow_rule_in_all": {word: {index: sum(one[index] for one in by.values()) for index in make.INDEXES} for word, by in narrow.items()}}
    print(results.write_new(RESULT, result, default=str).name)
    for name in ("rows", "blanks_by_tag", "of_them_by_a_version_that_is_not_the_newest", "market_caps_beside_a_wrong_share_count", "highest", "lowest", "a_narrow_rule_in_all"):
        print(name, result[name])
    print("odd market caps", len(odd), odd[:4])


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
