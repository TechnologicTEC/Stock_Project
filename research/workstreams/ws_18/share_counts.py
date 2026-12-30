"""THE CHECK OF THE CHANGE IN A SHARE COUNT, before WS18-NSI is registered (rulings F9 and F11, design.md, Sections 3 and 8). THE RULE IS THIS TEXT, committed before
the draw and before any value of the entry is seen. NO RETURN IS READ, no IC is worked out and no call is made. Nothing here is a feature of the lab.

THE VALUE, the design's own, every point of its Section 3:
    -(count now - count a year before) / count a year before
of shares_cover_page where it has both counts, else of shares_engine_tag where it has both, else blank. The pair is chosen first. It is then blank where the count before
describes a day before 4 January 2016, where either count is zero, and where the count now is more than twice, or less than half, the one before; no other item is tried
in its place. SIC code 6798 has no value. Months: discovery and validation, January 2016 to May 2024.

THE DRAW. In each index, the TWENTY values farthest from zero, either side, among those the definition leaves standing. A value that stands in several months is one:
one company's filings, one item and one pair of days. Equal distances go by the key, then the month. The twenty do not change afterwards, whatever is found or fetched.

WHAT A FILING ON DISK IS. A document a company filed, or its own XBRL data file, under raw/edgar_phase1/annual_reports or raw/edgar_phase1/filings_read, folders in it
included. That is what "the filings on disk" has meant in the lab's checks since 23 Dec 2026 (filed_check_filings.py). SEC's facts files, its filing lists and a filing's
index page are not filings: the counts were made from the facts files, so holding a count to them would hold it to itself.

HELD TO A FILING. A value is held where documents on disk give the company's shares outstanding at BOTH ends: on a day within 75 days of each count's day, from a cover, a
balance sheet or a statement of equity (one report can give both); or at one end, with the number of shares issued, bought, exchanged or split in between that gives the other.
Otherwise it is NOT CHECKED: counted neither right nor wrong, listed by name, and none is drawn in its place.

RIGHT OR WRONG. The filings' two figures are put on one share basis by the splits the filings themselves state, and the same sum is made of them. The value is
    right    where the filings' change is within a quarter of the value's own size from the value
    wrong    otherwise: the company's shares did not change by about that much. The reason is written beside it: a split missed or put in twice; a figure at another
             scale; shares issued for shares outstanding; one class for all; another company's count; or in words where it is none of these
Shares issued in a merger are right. What each filing says is written by hand in share_counts_said.csv, with the document and its words; the verdict is worked out from it here.

WHAT FOLLOWS
    fewer than fifteen of the twenty held, in either index    the check does not count. The reports missing are asked for by name in research/requests/, with their exact
                                                              number, and nothing is registered until they are read or a ruling is given
    more than five wrong, in either index                     it comes back for a ruling, and nothing is registered before it
    otherwise                                                 each error is recorded as a known limit, and the work goes on
The size rule is not moved for anything found here.

WHAT IS MISSING. For each value that is not checked, the two reports that first made its two counts public (their covers and balance sheets state the counts, and their notes
the splits and issues between), each named once, less those on disk. One document a report: the one SEC's filing list names as its main document.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_18.share_counts draw sp500|sp400
                                                                       python -m research.workstreams.ws_18.share_counts outcome
"""
from __future__ import annotations

import csv
import gzip
import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

ITEMS = ("shares_cover_page", "shares_engine_tag")                       # the cover's count first
TABLES = ("filed_figures", "filed_for", "sic_codes")
SPLIT_LIST_STARTS = date(2016, 1, 4)
PROPERTY_TRUST = "6798"
DRAWN, LEAST_HELD, MOST_WRONG, NEAR, DAYS_APART = 20, 15, 5, 0.25, 75
INDEXES = ("sp500", "sp400")
FOLDERS = ("annual_reports", "filings_read")
HERE = Path(__file__).resolve().parent
RESULTS, SAID = HERE / "results", HERE / "share_counts_said.csv"


# --- the entry's value ------------------------------------------------------------------------------------

def codes_of(view) -> pd.Series:
    """The SIC code of every name on the view's day; blank where it has none."""
    table = view.table("sic_codes")
    return table[(table["date"] == view.as_of).to_numpy()].set_index("key")["sic"].reindex(view.keys())


def nsi(cover: pd.DataFrame, engine: pd.DataFrame, codes: pd.Series) -> pd.DataFrame:
    """One row a name: value, item, now, before, period_end, before_period_end, and why a value is blank."""
    names = ["value", "before", "period_end", "before_period_end"]
    has = {item: frame["value"].notna() & frame["before"].notna() for item, frame in zip(ITEMS, (cover, engine))}
    pair = cover[names].astype(object).where(has[ITEMS[0]], engine[names].astype(object).where(has[ITEMS[1]]))
    now, before = pair["value"].astype(float), pair["before"].astype(float)
    why = pd.Series(None, index=cover.index, dtype=object)
    old = pd.Series([isinstance(day, date) and day < SPLIT_LIST_STARTS for day in pair["before_period_end"]], index=cover.index)
    for reason, where in (("a property trust", codes.reindex(cover.index).astype(str) == PROPERTY_TRUST), ("no item has both counts", now.isna()),
                          ("a count from before the split list", old), ("a count of zero", (now == 0) | (before == 0)),
                          ("more than double or less than half", (now > 2 * before) | (now < before / 2))):
        why = why.mask(why.isna() & where, reason)
    item = pd.Series(np.where(has[ITEMS[0]], ITEMS[0], np.where(has[ITEMS[1]], ITEMS[1], None)), index=cover.index, dtype=object)
    value = (-(now - before) / before.where(before != 0)).where(why.isna())
    return pd.DataFrame({"value": value, "item": item, "now": now, "before": before, "period_end": pair["period_end"],
                         "before_period_end": pair["before_period_end"], "why_blank": why.where(why.notna(), None)})


def farthest(rows: pd.DataFrame, most: int = DRAWN) -> pd.DataFrame:
    """The values farthest from zero, one row for each company's pair of counts, with the months it stands in."""
    pair = ["filings", "item", "period_end", "before_period_end"]
    there = rows[rows["value"].notna()]
    there = there.assign(distance=there["value"].abs().round(12)).sort_values(["distance", "key", "month"], ascending=[False, True, True], kind="mergesort")
    stands = there.groupby(pair, sort=False)["month"].agg(months="nunique", first_month="min", last_month="max").reset_index()
    return there.drop_duplicates(pair).merge(stands, on=pair).head(most).drop(columns="distance").reset_index(drop=True)


# --- the check --------------------------------------------------------------------------------------------

def judged(value: float, before: float | None, now: float | None) -> str:
    """The verdict on a value from the two share counts the filings give, on one basis; either of them None where no filing on disk gives it."""
    if before is None or now is None:
        return "not checked"
    return "right" if abs(-(now - before) / before - value) <= NEAR * abs(value) else "wrong"


def outcome(verdicts: dict) -> dict:
    """What follows, from {index: [the twenty verdicts]}."""
    counted = {index: Counter(said) for index, said in verdicts.items()}
    few = [index for index, said in counted.items() if said["right"] + said["wrong"] < LEAST_HELD]
    wrong = [index for index, said in counted.items() if said["wrong"] > MOST_WRONG]
    return {"goes on": not few and not wrong, "fewer than fifteen held": few, "more than five wrong": wrong}


def missing(values: list[dict]) -> list[dict]:
    """The reports of the values not checked that are not on disk, each once, in the order they are met."""
    out: dict = {}
    for row in values:
        if row["verdict"] == "not checked":
            for report in (row["report_now"], row["report_before"]):
                if not report["on_disk"]:
                    out.setdefault(report["accession"], report)
    return list(out.values())


# --- where a count came from, and what is on disk ---------------------------------------------------------

def parts_of(filings: str) -> tuple:
    """((company number, the last day its filings stand, or None), ...) of a set of filings' name (filed_figures.name_of)."""
    return tuple((one.split(" to ")[0], date.fromisoformat(one.split(" to ")[1]) if " to " in one else None) for one in filings.split("+"))


def report_of(facts: dict, accepted: dict, tag: str, end: date) -> dict:
    """The report that first made one count public, read as the lab's table reads it."""
    from research.lab import filed_figures as filed

    rows = [row for row in filed._over_when_filed(filed._rows_of(facts, tag, "shares"), accepted) if row["end"] == end.isoformat()]
    first = min(rows, key=lambda row: filed.known_on(row, accepted))
    return {"accession": first["accn"], "form": first["form"], "filed": first["filed"], "as_filed": float(first["val"])}


def _read(path: Path) -> dict:
    return json.loads(gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes())


def filing_list(cik: str) -> dict:
    """{accession number: its form, filing day, main document and size} from every filing list on disk for a company."""
    from research.lab import paths

    out: dict = {}
    for folder in (("edgar", "submissions"), ("edgar_phase1", "submissions"), ("edgar_phase1", "submissions_older")):
        for path in sorted(paths.raw(*folder).glob(f"CIK{cik}[.-]*")):
            body = _read(path)
            lists = body["filings"]["recent"] if "filings" in body else body
            for number, form, filed, main, size in zip(*(lists[name] for name in ("accessionNumber", "form", "filingDate", "primaryDocument", "size"))):
                out[number] = {"form": form, "filed": filed, "main_document": main, "bytes": size}
    return out


def documents() -> dict:
    """{company number: {accession number: [the documents on disk]}}, an index page, a manifest and a filing list left out."""
    from research.lab import paths

    out: dict = {}
    root = paths.raw("edgar_phase1")
    for folder in FOLDERS:
        for path in sorted(paths.must_exist(root / folder).rglob("CIK*_*")):
            cik, number = path.name[3:].split("_")[0], path.name.split("_")[1].split(".")[0]
            if path.is_file() and not path.name.endswith("_index.json"):
                out.setdefault(cik, {}).setdefault(number, []).append(path.relative_to(root).as_posix())
    return out


def traced(row: dict, on_disk: dict) -> dict:
    """The two reports of a drawn value, and every document of the company on disk filed from 75 days before the first count's day to 400 after the second's."""
    from research.lab.filed_figures import ITEMS as LAB_ITEMS
    from research.workstreams.phase_2 import filed_figures_make as make

    parts = parts_of(row["filings"])
    facts, accepted = make.read_parts(parts)
    lists = {number: about for cik, _ in parts for number, about in filing_list(cik).items()}
    held = {number: files for cik, _ in parts for number, files in on_disk.get(cik, {}).items()}
    out = {"company_numbers": [cik for cik, _ in parts]}
    for name, day in (("report_now", row["period_end"]), ("report_before", row["before_period_end"])):
        report = report_of(facts, accepted, LAB_ITEMS[row["item"]].tags[0], day)
        listed = lists.get(report["accession"], {})
        out[name] = {**report, "main_document": listed.get("main_document"), "bytes": listed.get("bytes"), "on_disk": held.get(report["accession"], [])}
    first, last = row["before_period_end"] - timedelta(days=DAYS_APART), row["period_end"] + timedelta(days=400)
    near = {number: files for number, files in held.items() if number not in lists or first.isoformat() <= lists[number]["filed"] <= last.isoformat()}
    return {**out, "documents_near": [{"accession": number, **{name: lists.get(number, {}).get(name) for name in ("form", "filed")}, "files": files}
                                      for number, files in sorted(near.items(), key=lambda one: lists.get(one[0], {}).get("filed") or "")]}


# --- the runs ---------------------------------------------------------------------------------------------

def _values_of(lab, tables: dict, splits: dict) -> pd.DataFrame:
    """Every member month's row of the entry."""
    from research.lab.features import filed

    source = SimpleNamespace(name=lambda key, day, entry: SimpleNamespace(splits=tuple(one for one in splits[key] if one[0] <= day)))
    counts = tables["filed_figures"]
    panel = lab.panel(lab.months_in(), source=source, tables={**tables, "filed_figures": counts[counts["item"].isin(ITEMS).to_numpy()]})
    whose, parts = tables["filed_for"], []
    for month in lab.months_in():
        view = panel.at(month.as_of)
        cover, engine = (filed.figures(view, item) for item in ITEMS)
        got = nsi(cover, engine, codes_of(view))
        of = whose[(whose["date"] == month.as_of).to_numpy()].set_index("key")["filings"].astype(str).reindex(got.index)
        parts.append(got.assign(filings=of, month=month.label).rename_axis("key").reset_index())
        panel.forget(month.as_of)
    return pd.concat(parts, ignore_index=True)


def draw(index: str) -> None:
    from research.lab import prices, run_settings, working_copy
    from research.lab.results import write_new

    commit = working_copy.require_clean()
    lab = run_settings.for_index(index)
    splits = {key: [(day, float(size)) for day, size in prices.share_splits(key, lab.files)] for key in sorted({key for month in lab.months_in() for key in lab.members[month.label]})}
    rows = _values_of(lab, lab.lab_tables(*TABLES), splits)
    drawn, on_disk, out = farthest(rows), documents(), []
    for number, row in enumerate(drawn.to_dict("records"), start=1):
        between = [[day.isoformat(), size] for day, size in splits[row["key"]] if row["before_period_end"] < day <= row["period_end"]]
        out.append({"number": number, **{name: row[name] for name in ("key", "value", "item", "filings", "before", "now")},
                    **{name: row[name].isoformat() for name in ("before_period_end", "period_end")}, **{name: row[name] for name in ("months", "first_month", "last_month")},
                    "splits_put_in_between": between, **traced(row, on_disk)})
    whole = rows[rows["value"].notna()]
    got = {"what_it_is": "the twenty values of WS18-NSI farthest from zero, drawn by the rule in share_counts.py; no return is read", "index": index, "commit": commit,
           "tables": {name: lab.lab_table(name).about["sha256"] for name in TABLES}, "member_months_with_a_value": len(whole),
           "different_pairs_of_counts": int(len(whole.drop_duplicates(["filings", "item", "period_end", "before_period_end"]))), "drawn": out}
    print(index, len(out), "drawn, both reports on disk for", sum(bool(one["report_now"]["on_disk"] and one["report_before"]["on_disk"]) for one in out),
          "; some document of the time for", sum(bool(one["documents_near"]) for one in out), "; written to", write_new(RESULTS / f"share_counts_draw_{index}.json", got).name)


def check() -> None:
    """The verdicts on the forty, from the two draws and share_counts_said.csv, and what follows."""
    from research.lab import working_copy
    from research.lab.results import write_new

    commit = working_copy.require_clean()
    with open(SAID, encoding="utf-8", newline="") as handle:
        said = {(row["index"], row["number"]): row for row in csv.DictReader(handle)}
    values: dict = {}
    for index in INDEXES:
        values[index] = []
        for row in json.loads((RESULTS / f"share_counts_draw_{index}.json").read_text(encoding="utf-8"))["drawn"]:
            read = said.pop((index, str(row["number"])))
            if read["key"] != row["key"]:
                raise ValueError(f"{index} {row['number']}: the table of what was read has {read['key']}, the draw {row['key']}")
            before, now = (float(read[name]) if read[name] else None for name in ("filing_before", "filing_now"))
            values[index].append({**{name: row[name] for name in ("number", "key", "value", "before_period_end", "period_end", "report_now", "report_before")},
                                  "filing_before": before, "filing_now": now, "verdict": judged(row["value"], before, now)})
    if said:
        raise ValueError(f"rows of what was read that are in no draw: {sorted(said)}")
    says = outcome({index: [row["verdict"] for row in rows] for index, rows in values.items()})
    gone = {index: missing(rows) for index, rows in values.items()}
    both = missing([row for rows in values.values() for row in rows])
    write_new(RESULTS / "share_counts_check.json", {
        "what_it_is": "the check of the share counts by the rule in share_counts.py; no return is read", "commit": commit, "what_follows": says,
        "counted": {index: dict(Counter(row["verdict"] for row in rows)) for index, rows in values.items()},
        "reports_missing": {**{index: len(rows) for index, rows in gone.items()}, "both_together_each_once": len(both)}, "missing": both, "values": values})
    print(says, {index: dict(Counter(row["verdict"] for row in rows)) for index, rows in values.items()}, "reports missing:", len(both))


def main(argv: list[str]) -> None:
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    with pull.no_network():
        if argv[:1] == ["draw"] and argv[1:] and argv[1] in INDEXES:
            draw(argv[1])
        elif argv == ["outcome"]:
            check()
        else:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    import sys

    main(sys.argv[1:])
