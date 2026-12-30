"""EACH SHARE COUNT OF WS18-NSI HELD TO THE AVERAGE COUNT OF THE REPORT THAT FIRST GAVE IT (ruling F15, 29 Dec 2026). THE RULE IS THIS TEXT, for both versions, committed before
either is measured. NO RETURN IS READ, no IC is worked out and no call is made. The averages come from SEC's facts files on disk. Nothing here is a feature of the lab.

THE CONDITION. The value is the design's (share_counts.py), chosen and blanked as before. Then each of its two counts must be borne out by the average in its own report:
    the report      the one that first made the count public, by the lab's rule for the filed figures (share_counts.report_of)
    the average     us-gaap WeightedAverageNumberOfSharesOutstandingBasic, in shares, as that report gives it. Of the periods in the report the one that ends nearest to the
                    count's day, and of those the shortest. An annual report often gives the year's average alone, and then that is the one
    the splits      only those in effect by the count's day are put into the average. The count is taken as filed
    borne out       where the larger of the two is no more than 1.15 times the smaller
Where either count is not, the value is blank, and no other item is tried. A count whose report gives no average stands, and how many do is counted.

VERSION 1 is that. VERSION 2 is the same, but a count also stands where the lab's list of deals (research.lab.deals) has a deal with an S-4 completed between the first day of
the average's period and the count's day.

WHICH IS USED. Both are measured on the sixty values already held to filings (share_counts_check.json, share_counts_second_check.json). The one that blanks all five wrong
values and keeps the most of the fifty-five right ones; if they are equal, version 1. If neither blanks all five, WS18-NSI is dropped. The 1.15 is not moved.

SETTLED HERE BEFORE ANYTHING IS MEASURED, to be struck if wrong
    a split between the period's end and the count's day may already be in the average, since a report restates its averages for one that comes before it is filed. Whether it is
        is read by the lab's own rule for a count (market_cap.split_scaling), from the average before; it is not put in twice
    a split after the count's day is not put in, though the count or the average may hold it. That is ruling F15's word
    two periods that end equally near: the earlier end. Two values for one period in one report: the first in SEC's order
    an average of zero is no average ("A zero count is no count", 5 Dec 2026), and a period that ends after its report was filed is not read
    just 1.15 times is borne out, however it is rounded
    a deal's day is the day its report was filed, as the lab's list has it, both ends of the span counted; the S-4 is the deal's by the lab's own 24 months; the company is the
        one whose report gives the count. A deal completed by the count's day and reported after it is not seen

THE TABLE, panels/ws_18/count_averages.parquet, one for both indexes: one row for each key, set of filings, item and count from 4 January 2016 on, dated the day the count's
report became public ("date"), so that a view hands over nothing filed later. count, average (on the count's day's basis), average_start, average_end, accession, within
(borne out), deal (its day, or none). It is held to its hash, results/count_averages.json. The run that makes it stops unless every count equals the lab's own table's, and each
row takes its day from that table, which is what the entry reads. (Added 29 Dec 2026, after the first try to make it stopped and before anything was measured: the older filing
lists were fetched a day after the lab's table was made, and give one report of June 2020 an acceptance day in 2022. A count whose day differs is named in the record.)

THE LINE AFTER IT. If over 10% of WS18-NSI's values are blanked in either index by the version used, the work stops: that is likely a fault.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_18.count_averages make | sixty | blanks sp500|sp400
"""
from __future__ import annotations

import hashlib
import json
from datetime import date
from functools import lru_cache

import pandas as pd

from research.workstreams.ws_18 import share_counts as first

AVERAGE = "WeightedAverageNumberOfSharesOutstandingBasic"
MOST_APART, MOST_BLANKED, WORKERS, VERSIONS = 1.15, 10.0, 8, (1, 2)
NOT_BORNE_OUT = "a count its report's average does not bear out"
FOLDER, TABLE, RECORD = "ws_18", "count_averages.parquet", first.RESULTS / "count_averages.json"
COLUMNS = ["date", "key", "filings", "item", "period_end", "accession", "count", "average", "average_start", "average_end", "within", "deal"]
END = ["key", "filings", "item", "period_end"]


# --- one count and its average ----------------------------------------------------------------------------

def _averages(facts: dict, accepted: dict) -> list[dict]:
    """Every average above zero of a set of filings, in SEC's order, whose period was over by the day it became public."""
    from research.lab import filed_figures as filed

    return [row for row in filed._over_when_filed(filed._rows_of(facts, AVERAGE, "shares"), accepted) if row.get("start") and float(row["val"]) > 0]


def _nearest(rows: list[dict], day: date) -> dict | None:
    """Of one report's averages, the one whose period ends nearest to the day, and of those the shortest."""
    if not rows:
        return None
    end = min({date.fromisoformat(row["end"]) for row in rows}, key=lambda one: (abs((one - day).days), one))
    row = max((row for row in rows if row["end"] == end.isoformat()), key=lambda one: one["start"])                      # the first of equals: max keeps it
    return {"start": date.fromisoformat(row["start"]), "end": end, "filed": date.fromisoformat(row["filed"]), "value": float(row["val"])}


def average_in(facts: dict, report: str, day: date, accepted: dict | None = None) -> dict | None:
    """The average a report gives for a count's day: {"start", "end", "filed", "value"}, or None where it gives none."""
    return _nearest([row for row in _averages(facts, accepted or {}) if row["accn"] == report], day)


def on_the_counts_day(average: dict, series: list[dict], splits: list[tuple[date, float]], day: date) -> float:
    """The average with the splits put in that took effect after its period and by the count's day, by the lab's own rule for a split already in a count."""
    from research.lab import market_cap

    count = {"on": average["end"], "filed": average["filed"], "value": average["value"]}
    return average["value"] * market_cap.split_scaling(count, market_cap.count_before(count, series), splits, day)["factor"]


def borne_out(count: float, average: float | None) -> bool:
    """Whether the larger of the two is no more than 1.15 times the smaller; a count with no average beside it stands."""
    return average is None or max(count, average) <= MOST_APART * min(count, average) * (1 + 1e-12)


def deal_between(listed: dict | None, start: date, day: date) -> date | None:
    """The last deal with an S-4 from the first day of the average's period to the count's day, by the lab's list; None where there is none."""
    from research.lab import deals

    return next((deal for deal in reversed(listed["deals"]) if start <= deal <= day and deals.after_an_s4(deal, listed["s4"], deals.WITHIN)), None) if listed else None


def rows_of(facts: dict, accepted: dict, splits: list[tuple[date, float]], listed_for) -> list[dict]:
    """The table's rows of one name under one set of filings, without the two names. listed_for(report) gives the deals and S-4s of the company that filed it."""
    from research.lab import filed_figures as filed
    from research.lab import share_counts

    averages, out = {}, []
    for row in _averages(facts, accepted):
        averages.setdefault(row["accn"], []).append(row)
    series = [one for one in share_counts.average_series(facts, "us-gaap", AVERAGE) if one["value"] > 0]
    for item in first.ITEMS:
        by_day: dict = {}
        for row in filed._over_when_filed(filed._rows_of(facts, filed.ITEMS[item].tags[0], "shares"), accepted):
            by_day.setdefault(date.fromisoformat(row["end"]), []).append(row)
        for day, rows in sorted(by_day.items()):
            if day < first.SPLIT_LIST_STARTS:
                continue
            report = min(rows, key=lambda row: filed.known_on(row, accepted))
            found = _nearest(averages.get(report["accn"], []), day)
            average = on_the_counts_day(found, series, splits, day) if found else None
            out.append({"date": filed.known_on(report, accepted), "item": item, "period_end": day, "accession": report["accn"], "count": float(report["val"]), "average": average,
                        "average_start": found["start"] if found else None, "average_end": found["end"] if found else None, "within": borne_out(float(report["val"]), average),
                        "deal": deal_between(listed_for(report["accn"]), found["start"], day) if found else None})
    return out


def on_the_labs_days(rows: list[dict], labs: dict) -> tuple[list[dict], list[dict]]:
    """(the rows with each count dated as the lab's own table of filed figures dates it, the counts whose day the lists on disk now give otherwise). labs: {(filings, item, day
    counted): (the day it became public, the count)}. A count the table here lacks, or has at another value, stops the run."""
    mine = {(row["filings"], row["item"], row["period_end"]): row["count"] for row in rows}
    unlike = sorted(one for one, (_, value) in labs.items() if mine.get(one) != value)
    if unlike:
        raise SystemExit(f"{len(unlike)} counts are not the lab's own table's, {unlike[0]} the first. Nothing is written. STOP.")
    out, moved = [], {}
    for row in rows:
        day = labs.get((row["filings"], row["item"], row["period_end"]), (row["date"], None))[0]
        if day != row["date"]:
            moved[row["filings"], row["item"], row["period_end"]] = {"filings": row["filings"], "item": row["item"], "period_end": row["period_end"].isoformat(), "the lab's day": day.isoformat(),
                                                                     "the day by the lists on disk now": row["date"].isoformat()}
        out.append({**row, "date": day})
    return out, list(moved.values())


# --- the entry's value with the condition -----------------------------------------------------------------

def with_the_condition(rows: pd.DataFrame, table: pd.DataFrame, version: int) -> pd.DataFrame:
    """The entry's rows with the values blanked whose counts are not both borne out; `value_before` keeps what they were. `no_average` counts the ends with none."""
    if version not in VERSIONS:
        raise ValueError(f"no version {version}")
    stands = table["within"].astype(bool) | (table["deal"].notna() if version == 2 else False)
    held = {(row[:4]): row[4:] for row in zip(table["key"].astype(str), table["filings"].astype(str), table["item"].astype(str), table["period_end"], stands, table["average"].isna())}
    fits, none = [], []
    for key, filings, item, now, before, value in zip(rows["key"], rows["filings"], rows["item"], rows["period_end"], rows["before_period_end"], rows["value"]):
        if pd.isna(value):
            fits.append(True)
            none.append(0)
            continue
        ends = [held.get((key, filings, item, day)) for day in (now, before)]
        if None in ends:
            raise ValueError(f"{key} {filings} {item} {now} or {before}: in no row of the table of averages")
        fits.append(all(one[0] for one in ends))
        none.append(sum(one[1] for one in ends))
    fits = pd.Series(fits, index=rows.index, dtype=bool)
    why = rows["why_blank"].where(fits, NOT_BORNE_OUT)
    return rows.assign(value_before=rows["value"], value=rows["value"].where(fits), why_blank=why.astype(object).where(why.notna(), None), no_average=none)


def chosen(measured: dict) -> int | None:
    """The version that keeps none of the wrong and the most of the right, the first if they are equal; None where each keeps a wrong one."""
    good = [version for version in VERSIONS if measured[version]["wrong_kept"] == 0]
    return max(good, key=lambda version: (measured[version]["right_kept"], -version)) if good else None


def _part(values: pd.DataFrame) -> dict:
    n, gone = len(values), int(values["value"].isna().sum())
    return {"values": n, "blanked": gone, "percent": round(100 * gone / n, 2) if n else None}


def blanked(rows: pd.DataFrame) -> dict:
    """How many of the values the condition blanks: in all, by year and by sign."""
    there = rows[rows["value_before"].notna()]
    signs = {"above zero": there["value_before"] > 0, "below zero": there["value_before"] < 0, "zero": there["value_before"] == 0}
    return {"all": _part(there), "by year": {year: _part(some) for year, some in there.groupby(there["month"].str[:4])}, "by sign": {name: _part(there[where]) for name, where in signs.items()}}


# --- the runs ---------------------------------------------------------------------------------------------

@lru_cache(maxsize=64)
def _listed(cik: str):
    from research.lab import deals

    return deals.on_disk(cik)


def one_set(job: tuple) -> tuple[list[dict], list[str]]:
    """(the rows of every name that had one set of filings, the company numbers whose filing list names a page of 2015 or later that is not on disk)."""
    from research.workstreams.phase_2 import filed_figures_make as make
    from research.workstreams.phase_2.filings_coverage import _facts_file

    filings, names = job
    parts = first.parts_of(filings)
    facts, accepted = make.read_parts(parts)
    if facts is None:
        return [], []
    whose: dict = {}
    for cik, _ in parts:
        own = _facts_file(cik) if len(parts) > 1 else facts
        for taxonomy, tag in (("dei", "EntityCommonStockSharesOutstanding"), ("us-gaap", "CommonStockSharesOutstanding")):
            for row in ((((own or {}).get("facts") or {}).get(taxonomy) or {}).get(tag) or {}).get("units", {}).get("shares", []):
                whose.setdefault(row["accn"], cik)
    out = [{"key": key, "filings": filings, **row} for key, splits in names for row in rows_of(facts, accepted, splits, lambda report: _listed(whose[report]))]
    gone = [cik for cik, _ in parts if (listed := _listed(cik)) is None or any(last >= date(2015, 1, 1) for _, last in listed["pages_not_on_disk"])]
    return out, gone


def make_table() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import paths, prices, run_settings, working_copy
    from research.lab.results import write_new, write_new_table
    from research.workstreams.phase_2.filings_coverage import start_worker

    commit, names, labs, from_tables, splits = working_copy.require_clean(), {}, {}, {}, {}
    for index in first.INDEXES:
        lab = run_settings.for_index(index)
        tables = lab.lab_tables("filed_figures", "filed_for")
        from_tables[index] = {name: lab.lab_table(name).about["sha256"] for name in tables}
        whose, figures = tables["filed_for"], tables["filed_figures"]
        for key, filings in whose[["key", "filings"]].astype(str).drop_duplicates().itertuples(index=False):
            if key not in splits:
                splits[key] = [(day, float(size)) for day, size in prices.share_splits(key, lab.files)]
            names.setdefault(filings, {})[key] = splits[key]
        mine = figures[(figures["item"].isin(first.ITEMS) & (figures["kind"] == "balance")).to_numpy()]
        labs.update({row[:3]: row[3:] for row in mine[["filings", "item", "period_end", "date", "value"]].astype({"filings": str, "item": str}).itertuples(index=False, name=None)
                     if row[2] >= first.SPLIT_LIST_STARTS})
    jobs = [(filings, sorted(keys.items())) for filings, keys in sorted(names.items())]
    with ProcessPoolExecutor(WORKERS, initializer=start_worker) as pool:
        got = list(pool.map(one_set, jobs, chunksize=8))
    dated, moved = on_the_labs_days([row for rows, _ in got for row in rows], labs)
    frame = pd.DataFrame(dated, columns=COLUMNS).sort_values(["key", "filings", "item", "period_end"], ignore_index=True)
    path = write_new_table(paths.panels(FOLDER) / TABLE, frame)
    by_item = {item: {"counts": len(some), "with no average": int(some["average"].isna().sum()), "borne out, or with no average": int(some["within"].sum()),
                      "not borne out, with a deal": int((~some["within"].astype(bool) & some["deal"].notna()).sum())} for item, some in frame.groupby("item")}
    write_new(RECORD, {"what_it_is": "the average share count of the report that first gave each count, by the rule in count_averages.py; no return is read", "commit": commit,
                       "made from": from_tables, "file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "rows": len(frame), "sets of filings": len(jobs),
                       "counts equal to the lab's own table's": len(labs), "counts whose day the lists on disk now give otherwise": moved, "by item": by_item, "companies with a page of filings from 2015 on not on disk": sorted({cik for _, gone in got for cik in gone})})
    print(len(frame), "rows,", len(jobs), "sets of filings;", by_item)


def table() -> pd.DataFrame:
    """The table, held to the hash its record names."""
    from research.lab import paths

    path = paths.must_exist(paths.panels(FOLDER) / TABLE)
    if hashlib.sha256(path.read_bytes()).hexdigest() != json.loads(RECORD.read_text(encoding="utf-8"))["sha256"]:
        raise ValueError(f"{path.name} is not the file {RECORD.name} names")
    return pd.read_parquet(path)


def the_sixty() -> pd.DataFrame:
    """The sixty values already held to filings, with their verdicts."""
    out = []
    for check, index in ((check, index) for check in ("", "second_") for index in first.INDEXES):
        said = json.loads((first.RESULTS / f"share_counts_{check}check.json").read_text(encoding="utf-8"))["values"][index]
        verdicts = {(row["number"], row["key"]): row["verdict"] for row in said}
        for row in json.loads((first.RESULTS / f"share_counts_{check}draw_{index}.json").read_text(encoding="utf-8"))["drawn"]:
            out.append({"check": "second" if check else "first", "index": index, "verdict": verdicts[row["number"], row["key"]], "why_blank": None,
                        **{name: row[name] for name in ("number", "key", "filings", "item", "value")}, **{name: date.fromisoformat(row[name]) for name in ("period_end", "before_period_end")}})
    return pd.DataFrame(out)


def sixty() -> None:
    from research.lab import working_copy
    from research.lab.results import write_new

    commit, held, rows, measured, out = working_copy.require_clean(), table(), the_sixty(), {}, {}
    if dict(rows["verdict"].value_counts()) != {"right": 55, "wrong": 5}:
        raise ValueError(f"not the sixty: {dict(rows['verdict'].value_counts())}")
    ends = held.set_index(END)
    for version in VERSIONS:
        got = with_the_condition(rows, held, version)
        kept = got["value"].notna()
        measured[version] = {"wrong_kept": int((kept & (got["verdict"] == "wrong")).sum()), "right_kept": int((kept & (got["verdict"] == "right")).sum())}
        out[version] = {**measured[version], "wrong_kept_by_name": got.loc[kept & (got["verdict"] == "wrong"), "key"].tolist(),
                        "right_lost": [f"{row.check} {row.index_} {row.number} {row.key}" for row in got[~kept & (got["verdict"] == "right")].rename(columns={"index": "index_"}).itertuples()]}
    each = []
    for row in rows.to_dict("records"):
        said = {name: row[name] for name in ("check", "index", "number", "key", "item", "value", "verdict")}
        for name, day in (("now", row["period_end"]), ("before", row["before_period_end"])):
            one = ends.loc[(row["key"], row["filings"], row["item"], day)]
            has = pd.notna(one["average"])
            said[name] = {"day": day, "count": one["count"], "average": one["average"] if has else None, "times": round(max(one["count"], one["average"]) / min(one["count"], one["average"]), 4) if has else None,
                          "average_start": one["average_start"], "average_end": one["average_end"], "borne_out": bool(one["within"]), "deal": one["deal"] if pd.notna(one["deal"]) else None}
        each.append(said)
    no_average = {name: sum(one[name]["average"] is None for one in each) for name in ("now", "before")}
    write_new(first.RESULTS / "count_averages_sixty.json", {"what_it_is": "both versions of the condition of ruling F15 on the sixty values held to filings; no return is read", "commit": commit,
                                                            "table": json.loads(RECORD.read_text(encoding="utf-8"))["sha256"], "version used": chosen(measured), "versions": out,
                                                            "counts whose report gives no average": no_average, "each": each}, default=str)
    print("version used:", chosen(measured), "; counts with no average:", no_average)
    for version, said in out.items():
        print(version, said)


def blanks(index: str) -> None:
    """The share of the entry's values each version blanks, and the rows themselves, kept for the second check."""
    from research.lab import paths, run_settings, working_copy
    from research.lab.results import write_new, write_new_table
    from research.workstreams.ws_18 import share_counts_second as second

    commit, held = working_copy.require_clean(), table()
    rows, _ = second.all_months(index, run_settings.for_index(index))
    got = {version: with_the_condition(rows, held, version) for version in VERSIONS}
    path = write_new_table(paths.panels(FOLDER) / f"nsi_rows_{index}.parquet", rows)
    there = got[1][got[1]["value_before"].notna()]
    said = {version: blanked(one) for version, one in got.items()}
    write_new(first.RESULTS / f"count_averages_blanks_{index}.json", {
        "what_it_is": "the share of WS18-NSI's values that each version of the condition of ruling F15 blanks; no return is read", "index": index, "commit": commit,
        "table": json.loads(RECORD.read_text(encoding="utf-8"))["sha256"], "rows": {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()},
        "values with a count whose report gives no average": {"one": int((there["no_average"] == 1).sum()), "both": int((there["no_average"] == 2).sum())}, "versions": said})
    print(index, {version: (one["all"], one["by sign"]) for version, one in said.items()})


def main(argv: list[str]) -> None:
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    with pull.no_network():
        if argv in (["make"], ["sixty"]):
            {"make": make_table, "sixty": sixty}[argv[0]]()
        elif argv[:1] == ["blanks"] and argv[1:] and argv[1] in first.INDEXES:
            blanks(argv[1])
        else:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    import sys

    main(sys.argv[1:])
