"""
WHAT IS LEFT OF THE COMPARISON WITH ALL FIVE SWITCHES MOVED, counted so that the review can name its cause. It reads the
rows compare_reader.py kept (`compared_<index>.parquet`), the lab's table of filed figures and SEC's facts. Counting only:
NO RETURN IS READ, NO CALL IS MADE, and nothing is compared anew. Written after the comparison's result
(results/compare_reader.json) and after its left-over rows were read; what is counted was committed before it was counted.

COUNTED, by index, in member months x items
  1 a blank figure    of the rows left as "blank there, a year before here": those where the figure itself is blank on both
                      sides. The lab's helper hands no year before, no tag and no period end beside a blank figure; own_reader
                      still gives the year before of the period that was blanked. Nothing can be read from it either way
  2 the zero          the rows left as "not there, may be zero here", and of them those where the lab's table has a mark
                      ("filed, not zero") for the item, dated on or before the day, for a period ending in the 365 days up to
                      the lab's cash flow's period end, AND every fact other than zero that SEC holds for the item's tags and
                      those period ends, made public by the day, has no start day. own_reader counts a mark for a flow only
                      from a fact with a start day; the lab's maker counts any fact of the tag
  3 the tag           where both sides hand the same figure as committed: the rows whose tag differs, by item and the two tags

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.filed_figures.read_differences
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from research.reviews.filed_figures import compare_reader as compare
from research.reviews.filed_figures import own_reader as R

RESULT = Path(__file__).resolve().parent / "results" / "read_differences.json"
A_YEAR_BEFORE, ZERO = "blank there, a year before here", "not there, may be zero here"


def _no_start_day(facts: dict, acceptance: dict, item: str, low: date, high: date, day: date) -> bool | None:
    """Do all the facts other than zero for the item's tags, for periods ending after `low` and up to `high`, public by the
    day, lack a start day? None where there is no such fact."""
    spec, found = R.ITEMS[item], []
    for tag in spec.tags + spec.had:
        for row in ((facts.get("facts") or {}).get("us-gaap") or {}).get(tag, {}).get("units", {}).get("USD", ()):
            if (row.get("form") or "").split("/")[0] in R.PERIODIC_FORMS and row.get("val") and low < date.fromisoformat(row["end"]) <= high \
                    and R.public_day(date.fromisoformat(row["filed"]), acceptance.get(row.get("accn"))) <= day:
                found.append(not row.get("start"))
    return all(found) if found else None


def main() -> None:
    import pandas as pd

    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    out: dict = {"what_it_is": __doc__, "no_return_read": True, "indexes": {}}
    for index in compare.INDEXES:
        frame = pd.read_parquet(paths.must_exist(compare.LOCAL / f"compared_{index}.parquet"))
        left = frame[frame["kind_all_five"] != compare.AGREE]
        before = left[left["kind_all_five"] == A_YEAR_BEFORE]
        blank = before[before["lab_value"].isna() & before["moved_value"].isna()]
        zero = left[left["kind_all_five"] == ZERO]
        cash = frame[frame["item"] == "operating_cash_flow"].set_index(["filings", "date"])["lab_period_end"]
        table = run_settings.for_index(index).lab_tables("filed_figures")["filed_figures"]
        marks = table[(table["kind"] == "filed, not zero").to_numpy() & table["filings"].isin(set(zero["filings"])).to_numpy()]
        marks = marks.astype({"filings": object, "item": object})
        kept: dict = {}
        marked = no_start = 0
        for row in zero.itertuples(index=False):
            end = cash[(row.filings, row.date)]
            mine = marks[(marks["filings"] == row.filings).to_numpy() & (marks["item"] == row.item).to_numpy()]
            has_mark = any(when <= row.date and end - timedelta(days=365) < period <= end for when, period in zip(mine["date"], mine["period_end"]))
            marked += row.names * has_mark
            if has_mark:
                if row.filings not in kept:
                    parts = R.parse_filings(row.filings)
                    kept[row.filings] = [(compare.facts_of(cik), compare.acceptance_of(cik)) for cik, _ in parts]
                said = [_no_start_day(facts, acceptance, row.item, end - timedelta(days=365), end, row.date) for facts, acceptance in kept[row.filings] if facts]
                no_start += row.names * any(one is True for one in said) * (not any(one is False for one in said))
        both = frame[(frame["kind_as_committed"] == compare.AGREE) & frame["lab_value"].notna() & (frame["lab_tag"] != frame["own_tag"])]
        out["indexes"][index] = {
            "left_with_all_five_moved": int(left["names"].sum()),
            "a_blank_figure": {"left as a year before here alone": int(before["names"].sum()), "of them, the figure blank on both sides": int(blank["names"].sum())},
            "the_zero": {"left": int(zero["names"].sum()), "sets of filings": int(zero["filings"].nunique()), "of them, the lab's table has the mark": int(marked),
                         "of them, every such fact has no start day": int(no_start), "by item": {item: int(n) for item, n in zero.groupby("item")["names"].sum().items()}},
            "the_tag": {"rows": int(both["names"].sum()),
                        "by item and tags": {f"{item}: the lab's {there}, here {here}": int(n)
                                             for (item, there, here), n in both.groupby(["item", "lab_tag", "own_tag"])["names"].sum().items()}}}
        mine = out["indexes"][index]
        print(index, mine["left_with_all_five_moved"], mine["a_blank_figure"], {word: n for word, n in mine["the_zero"].items() if word != "by item"}, mine["the_tag"]["rows"])
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
