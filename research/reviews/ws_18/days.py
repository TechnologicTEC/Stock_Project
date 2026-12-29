"""
The days: for every research and cash flow figure behind a value of WS18-RDM or WS18-OCFP, the day the lab's table says
it became public beside the filing day in SEC's facts files on disk.

THE RULE, written and committed before any facts file was opened for it (research/RULES.md, "How a measurement is made").
  the figures     those behind a value: the own version's member months (own_values.py's file, held to its hashes) where
                  the entry has a value. The comparison holds that the features use the same figure, by tag, period and day.
                  A figure is one company's (its set of filings), one item, tag, last day of period, kind and public day; it
                  is counted once however many member months stand on it
  the facts       SEC's company facts as saved on disk (raw/edgar/companyfacts and raw/edgar_phase1/companyfacts), of every
                  company number in the set of filings; an earlier company's are read up to its last day, as the set's name
                  says. Where a number is in both folders both are read. Only the forms the lab reads (10-K, 10-Q, 20-F,
                  40-F and their amendments), in US dollars, and no fact filed before its own period ended
  the filing day  the first day a fact of the figure's tag was filed for a period that ends on the figure's last day: for a
                  year as filed, a period of 350 to 380 days; for twelve months put together, the part of the year that ends
                  on that day, 75 to 290 days. It is `filed` in the facts file. SEC's acceptance day is not in these files
  what is said    "on the filing day"; "1 to 10 days after"; "more than ten days after"; "dated before its report was filed"
                  (the lab's day is earlier than the filing day); "used before its report was filed" (a scoring day on which
                  the figure stands behind a value is earlier than the filing day); "no such fact on disk"
  what is named   every figure of the last four kinds, with the values it touches: the member months of its entry, and those
                  of WS18-ALL
Twelve months put together are dated by the last of three pieces, so a year or an earlier part filed late dates the figure
later than the part that ends on its day. Such a figure is named like any other, and the review says which piece it was.

NOTHING HERE COMPUTES OR READS A RETURN, and nothing makes a call.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_18.days sp500
"""
from __future__ import annotations

import gzip
import json
from collections import Counter
from datetime import date

import pandas as pd

from research.reviews.ws_18 import own_values as own

FORMS = {"10-K", "10-Q", "20-F", "40-F"}                  # and their amendments: what the lab reads
YEAR_DAYS, PART_DAYS = (350, 380), (75, 290)
LATE = 10                                                 # days after the filing day beyond which a figure is named
ENTRY_OF = {"research_and_development": own.RDM, "operating_cash_flow": own.OCFP}
NAMED = ("more than ten days after", "dated before its report was filed", "used before its report was filed", "no such fact on disk")
FOLDERS = (("edgar", "companyfacts"), ("edgar_phase1", "companyfacts"))


def parts_of(filings: str) -> list:
    """[(company number, its last day to read or None)] from a set of filings' name."""
    out = []
    for part in filings.split("+"):
        cik, _, last = part.partition(" to ")
        out.append((cik.strip(), date.fromisoformat(last.strip()) if last else None))
    return out


def rows_of(parts: list, tag: str) -> list:
    """The facts of one tag, in US dollars, from each company's facts with its last day: [(facts, last day or None)]."""
    out = []
    for facts, upto in parts:
        rows = ((((facts or {}).get("facts") or {}).get("us-gaap") or {}).get(tag) or {}).get("units", {}).get("USD", [])
        out += [row for row in rows if (row.get("form") or "").split("/")[0] in FORMS and row.get("start") and row.get("end") and row.get("filed")
                and row["filed"] >= row["end"] and (upto is None or row["filed"] <= upto.isoformat())]
    return out


def first_filed(rows: list, period_end: date, kind: str) -> date | None:
    """The first day a fact for a period of the kind's length that ends on `period_end` was filed; None where there is none."""
    least, most = YEAR_DAYS if kind == own.YEAR else PART_DAYS
    days = [row["filed"] for row in rows if row["end"] == period_end.isoformat()
            and least <= (date.fromisoformat(row["end"]) - date.fromisoformat(row["start"])).days <= most]
    return date.fromisoformat(min(days)) if days else None


def verdict(public: date, filed: date | None, first_used: date) -> str:
    if filed is None:
        return "no such fact on disk"
    if first_used < filed:
        return "used before its report was filed"
    if public < filed:
        return "dated before its report was filed"
    after = (public - filed).days
    return "on the filing day" if after == 0 else "1 to 10 days after" if after <= LATE else "more than ten days after"


def figures_behind(values: pd.DataFrame) -> list:
    """Each figure behind a value, once: what it is, the first scoring day it stands behind a value, and how many values stand on it."""
    found: dict[tuple, dict] = {}
    for item, short in own.SHORT.items():
        entry = ENTRY_OF[item]
        used = values[(values[f"{short}_state"] == "value") & values[entry].notna()]
        for as_of, key, filings, tag, end, kind, public, both in zip(used["as_of"], used["key"], used["filings"], used[f"{short}_tag"], used[f"{short}_period_end"],
                                                                     used[f"{short}_kind"], used[f"{short}_public"], used[own.ALL]):
            one = found.setdefault((item, filings, tag, end, kind, public), {"item": item, "filings": filings, "tag": tag, "period_end": end, "kind": kind,
                                                                             "public": public, "first_used": as_of, "values": 0, "values_of_the_combination": 0, "keys": set()})
            one["first_used"] = min(one["first_used"], as_of)
            one["values"] += 1
            one["values_of_the_combination"] += both == both
            one["keys"].add(key)
    return [{**one, "keys": sorted(one["keys"])} for _, one in sorted(found.items(), key=lambda pair: tuple(map(str, pair[0])))]


def checked(values: pd.DataFrame, read) -> dict:
    """Every figure behind a value held to its filing day. read(company number) -> its facts as SEC gives them, or None where none is on disk."""
    kept: dict[str, dict | None] = {}

    def facts_of(cik: str):
        if cik not in kept:
            kept[cik] = read(cik)
        return kept[cik]

    said, after, named = Counter(), Counter(), []
    touched = {kind: Counter() for kind in NAMED}
    by_item = Counter()
    figures = figures_behind(values)
    for one in figures:
        rows = rows_of([(facts_of(cik), upto) for cik, upto in parts_of(one["filings"])], one["tag"])
        filed = first_filed(rows, one["period_end"], one["kind"])
        what = verdict(one["public"], filed, one["first_used"])
        said[what] += 1
        by_item[one["item"]] += 1
        if filed is not None:
            after[(one["public"] - filed).days] += 1
        if what in NAMED:
            touched[what][ENTRY_OF[one["item"]]] += one["values"]
            touched[what][own.ALL] += int(one["values_of_the_combination"])
            named.append({"said": what, "keys": one["keys"], "filings": one["filings"], "item": one["item"], "tag": one["tag"], "kind": one["kind"],
                          "period_end": one["period_end"].isoformat(), "public": one["public"].isoformat(), "filed": None if filed is None else filed.isoformat(),
                          "days_after": None if filed is None else (one["public"] - filed).days, "first_used": one["first_used"].isoformat(),
                          "values": one["values"], "values_of_the_combination": int(one["values_of_the_combination"])})
    return {"figures": len(figures), "figures_by_item": dict(sorted(by_item.items())), "by_what_is_said": dict(sorted(said.items())),
            "days_from_the_filing_day_to_the_labs_day": {str(days): count for days, count in sorted(after.items())},
            "values_touched": {kind: dict(sorted(counts.items())) for kind, counts in touched.items() if counts},
            "companies_with_no_facts_file": sorted(cik for cik, facts in kept.items() if facts is None), "named": named}


def reader():
    """read(company number) from the facts files on disk; where a number is in both folders its two files' rows are put together."""
    from research.lab import paths

    def read(cik: str):
        found = None
        for folder in FOLDERS:
            path = paths.raw(*folder, f"CIK{cik}.json.gz")
            if path.exists():
                with gzip.open(path, "rt", encoding="utf-8") as handle:
                    facts = json.load(handle)
                if found is None:
                    found = facts
                else:
                    for taxonomy, tags in (facts.get("facts") or {}).items():
                        for tag, node in tags.items():
                            target = found.setdefault("facts", {}).setdefault(taxonomy, {}).setdefault(tag, {"units": {}})
                            for unit, rows in (node.get("units") or {}).items():
                                target["units"].setdefault(unit, []).extend(rows)
        return found

    return read


def main(index: str) -> None:
    from research.lab import paths, results, working_copy
    from research.lab0 import guard
    from research.reviews.ws_18 import compare_values

    guard.use_scratch(paths.scratch_db())
    commit = working_copy.require_clean()
    result = json.loads((own.RESULTS / f"own_values_{index}.json").read_text(encoding="utf-8"))
    values = compare_values.own_values_held(own.values_file(index), result)
    got = {"what": "the day the lab's table gives each figure behind a value of WS18-RDM or WS18-OCFP, beside the filing day in SEC's facts on disk; no return is read",
           "index": index, "commit": commit, "the_rule": "the opening text of research/reviews/ws_18/days.py",
           "own_values": {"result": f"own_values_{index}.json", "sha256_of_every_value": result["sha256_of_every_value"]}, **checked(values, reader())}
    written = results.write_new(own.RESULTS / f"days_{index}.json", got)
    print(index, got["figures"], "figures behind a value", got["figures_by_item"], "| written to", written.name)
    for what, count in got["by_what_is_said"].items():
        print(f"  {what:40s} {count:6d}   values touched: {got['values_touched'].get(what, '')}")
    print("  companies with no facts file:", len(got["companies_with_no_facts_file"]))


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
