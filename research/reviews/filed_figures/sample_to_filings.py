"""
A SAMPLE OF THE FIGURES WS-02 WOULD READ, DRAWN BY A SEED, TO BE HELD TO THE FILINGS ON DISK. This script only draws it.
NO RETURN IS READ, NO CALL IS MADE. The rule below was committed before the draw.

THE ITEMS, in this order (the 12 the review was given, and the five debt items):
gross_profit, assets, equity, net_income, operating_cash_flow, inventory, cash, short_term_investments, current_assets,
current_liabilities, depreciation, minority_interest, long_term_debt, debt_due_in_a_year, short_term_borrowings,
current_debt_all, long_term_debt_total.

THE POPULATION. Every distinct figure (a set of filings, an item, its tag, its period end, its value) that the lab's helper
hands for one of these items in at least one member month of either index, in any month: read from the lab's side as
compare_reader.py kept it (`lab_handed_<index>.parquet`). Its kind (a balance, a full year as filed, twelve months put
together) is the table's own row for it.

WHAT CAN BE HELD TO A FILING ON DISK. The only filings on disk are the first 2.5 MB of 227 annual reports
(raw/edgar_phase1/annual_reports). A figure can be held to one of them where it is a balance or a full year as filed and
the report that first made it public is one of the 227: the earliest row for its tag and period in SEC's facts, by the
later of the filing day and the acceptance day, from an annual or quarterly form, with the table's own value. For a figure
made from two others, both of them. Twelve months put together from three pieces rest on quarterly reports, and none is
on disk: they cannot be held to a filing here, and their share of what is handed is counted and said.

THE DRAW. For each item, the figures that can be held, sorted (set, tag, period end), are shuffled by
random.Random(f"{SEED} {item}"). Then one is taken from each item in the order above, round after round, until 60 are
drawn or none is left.

HOW EACH IS HELD, by a reader and not by code. The figure is looked for in the report's own statements as the file on
disk has them: the line, the column of its period end, the number printed, and the scale the page states. It is
  EQUAL         the number printed, at the page's scale, is the figure, to the rounding the page prints;
  NOT EQUAL     it is another number: both are written down, with the line read;
  NOT CHECKED   the line or the period is not in the part of the report on disk, or the line cannot be told from another:
                the reason is written down. A figure not checked is never counted as equal.
For each the reader also writes whether the line means what the item's name says (for one made from two others, both
lines), and, where the report of the year before is on disk too, whether the lab's figure a year before is that report's.

COUNTED: by item, the figures of the population and the member months they are handed in; how many are a balance or a
full year, and how many of those rest on a report on disk; the same in member months.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.filed_figures.sample_to_filings
"""
from __future__ import annotations

import random
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from research.reviews.filed_figures import compare_reader as compare
from research.reviews.filed_figures import own_reader as R

RESULT = Path(__file__).resolve().parent / "results" / "sample_drawn.json"
SEED = 24122026
HOW_MANY = 60
ITEMS = ("gross_profit", "assets", "equity", "net_income", "operating_cash_flow", "inventory", "cash", "short_term_investments",
         "current_assets", "current_liabilities", "depreciation", "minority_interest", "long_term_debt", "debt_due_in_a_year",
         "short_term_borrowings", "current_debt_all", "long_term_debt_total")
HELD_KINDS = ("balance", "full year")


def on_disk() -> dict:
    """{(company number, accession number): the file's name} of the annual reports on disk."""
    from research.lab import paths

    out = {}
    for path in sorted(paths.raw("edgar_phase1", "annual_reports").glob("CIK*_*.head.htm")):
        cik, _, number = path.name[3:].removesuffix(".head.htm").partition("_")
        out[(cik, number)] = path.name
    return out


def first_report(facts: dict, acceptance: dict, tag: str, end: date, flow: bool) -> dict | None:
    """The row of SEC's facts that first made a balance, or a full year, of one tag public for one period end."""
    taxonomy, name = ("dei", tag.split(":", 1)[1]) if ":" in tag else ("us-gaap", tag)
    best = None
    for row in ((facts.get("facts") or {}).get(taxonomy) or {}).get(name, {}).get("units", {}).get("USD", ()):
        if (row.get("form") or "").split("/")[0] not in R.PERIODIC_FORMS or row.get("val") is None or date.fromisoformat(row["end"]) != end:
            continue
        if flow != bool(row.get("start")):
            continue
        if flow and not 350 <= (end - date.fromisoformat(row["start"])).days <= 380:
            continue
        day = R.public_day(date.fromisoformat(row["filed"]), acceptance.get(row.get("accn")))
        if end <= day and (best is None or day < best["day"]):
            best = {"day": day, "accn": row["accn"], "form": row["form"], "filed": row["filed"], "val": float(row["val"]), "start": row.get("start")}
    return best


def main() -> None:
    import pandas as pd

    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    reports = on_disk()
    with_a_report = {cik for cik, _ in reports}
    handed, kinds = [], []
    for index in compare.INDEXES:
        lab = pd.read_parquet(paths.must_exist(compare.LOCAL / f"lab_handed_{index}.parquet"))
        lab = lab[lab["item"].isin(ITEMS) & lab["value"].notna()]
        handed.append(lab.assign(universe=index))
        table = run_settings.for_index(index).lab_tables("filed_figures")["filed_figures"]
        table = table[table["item"].isin(ITEMS) & table["kind"].isin(("balance", "full year", "twelve months")).to_numpy()]
        kinds.append(table.astype({"filings": object, "item": object, "tag": object, "kind": object})[["filings", "item", "tag", "period_end", "kind", "value"]])
    handed = pd.concat(handed)
    kinds = pd.concat(kinds).drop_duplicates()
    kinds = kinds.sort_values("kind").drop_duplicates(["filings", "item", "tag", "period_end", "value"])          # "balance", "full year", then "twelve months"
    figures = handed.groupby(["filings", "item", "tag", "period_end", "value"], sort=True).agg(
        member_months=("key", "size"), universe=("universe", "first"), key=("key", "first"), as_of=("date", "first"), before=("before", "first")).reset_index()
    figures = figures.merge(kinds, on=["filings", "item", "tag", "period_end", "value"], how="left")
    counts: dict = {item: Counter() for item in ITEMS}
    can_be_held = defaultdict(list)
    kept: dict = {}
    for row in figures.itertuples(index=False):
        mine = counts[row.item]
        mine["figures"] += 1
        mine["member months"] += row.member_months
        if row.kind not in HELD_KINDS:
            mine[f"{row.kind}: figures"] += 1
            mine[f"{row.kind}: member months"] += row.member_months
            continue
        mine["a balance or a full year: figures"] += 1
        mine["a balance or a full year: member months"] += row.member_months
        ciks = [cik for cik, _ in R.parse_filings(row.filings)]
        if not any(cik in with_a_report for cik in ciks):
            continue
        firsts = []
        for tag in row.tag.split(" less "):
            found = None
            for cik in ciks:
                if cik not in kept:
                    kept[cik] = (compare.facts_of(cik), compare.acceptance_of(cik))
                facts, acceptance = kept[cik]
                got = first_report(facts, acceptance, tag, row.period_end, R.ITEMS[row.item].flow) if facts else None
                if got and (found is None or got["day"] < found["day"]):
                    found = {**got, "cik": cik, "tag": tag}
            firsts.append(found)
        if any(one is None for one in firsts) or len({(one["cik"], one["accn"]) for one in firsts}) != 1:
            continue
        file = reports.get((firsts[0]["cik"], firsts[0]["accn"]))
        made = firsts[0]["val"] - firsts[1]["val"] if len(firsts) == 2 else firsts[0]["val"]
        if file is None or abs(made - row.value) > 1e-6 * max(1.0, abs(row.value)):
            continue
        mine["rests on a report on disk: figures"] += 1
        mine["rests on a report on disk: member months"] += row.member_months
        can_be_held[row.item].append({"item": row.item, "filings": row.filings, "tag": row.tag, "period_end": row.period_end, "kind": row.kind,
                                      "value": row.value, "the_labs_year_before": None if row.before != row.before else row.before,
                                      "member_months": int(row.member_months), "handed_to": f"{row.universe} {row.key} on {row.as_of}",
                                      "report": file, "form": firsts[0]["form"], "filed": firsts[0]["filed"],
                                      "lines": [{"tag": one["tag"], "value": one["val"], "start": one["start"]} for one in firsts]})
    for item in ITEMS:
        can_be_held[item].sort(key=lambda one: (one["filings"], one["tag"], one["period_end"]))
        random.Random(f"{SEED} {item}").shuffle(can_be_held[item])
    drawn, turn = [], 0
    while len(drawn) < HOW_MANY and any(len(can_be_held[item]) > turn for item in ITEMS):
        for item in ITEMS:
            if len(drawn) < HOW_MANY and len(can_be_held[item]) > turn:
                drawn.append({"n": len(drawn) + 1, **can_be_held[item][turn]})
        turn += 1
    out = {"what_it_is": __doc__, "no_return_read": True, "seed": SEED, "annual_reports_on_disk": len(reports),
           "companies_with_one": len(with_a_report), "by_item": {item: dict(counts[item]) for item in ITEMS},
           "drawn": len(drawn), "drawn_by_item": dict(Counter(one["item"] for one in drawn)), "the_sample": drawn}
    print(results.write_new(RESULT, out, default=str).name, "drawn:", len(drawn), dict(Counter(one["item"] for one in drawn)))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
