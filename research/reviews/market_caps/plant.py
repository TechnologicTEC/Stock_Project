"""
THE PLANTED FAULTS: one of each kind is planted in a copy, in memory, of what the lab's market cap is worked out from,
and the lab's own functions are run on it. The rule is plants_rule.md, committed before this was written. NO RETURN IS
READ, NO ENTRY IS RUN, NO CALL IS MADE, and no file of the lab's is changed.

First the control: each name drawn is run on what is on disk, unchanged, and must give the lab's table. Then each plant,
on each name. Every member month of 2018 to 2023 is put in one class against the control's figure. What the rule's words
left to be made exact is in READINGS, and what was done other than as written in DEPARTURES; both go in the result.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.market_caps.plant
"""
from __future__ import annotations

import copy
import math
import random
import subprocess
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from statistics import median

from research.lab import share_counts

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "plant.json"
RULINGS = HERE.parents[1] / "workstreams" / "phase-1"
SEED, DRAWN, DRAWN_CLASSES = 20261226, 12, 3
FIRST_MONTH, LAST_MONTH, OLD_CLOSE_MONTH = "2018-01", "2023-12", "2020-07"
WITHIN = 1e-9

COVER, SHEET = "cover page", "engine tag"                    # the lab's own names for its two sources
SHEET_TAGS = ("CommonStockSharesOutstanding", "NumberOfSharesOutstanding", "NumberOfSharesIssuedAndFullyPaid")   # what the engine reads as shares
TAGS = {COVER: (("dei", "EntityCommonStockSharesOutstanding"),),
        SHEET: tuple((taxonomy, tag) for taxonomy in ("us-gaap", "ifrs-full") for tag in SHEET_TAGS)}

PLANTS = {
    "A1": "another scale, once: F0's cover count x 1,000",
    "A2": "another scale, both sources: F0's cover count and its balance sheet's count x 1,000",
    "A3": "another scale, repeated: F0's and F1's cover counts x 1,000",
    "A4": "as A3, with the balance sheet's tag taken out of the whole file",
    "A5": "another scale, down: F0's cover count / 1,000",
    "A6": "another scale, under 2 times: F0's cover count x 1.9",
    "A7": "the whole file at another scale: every count x 1,000",
    "B1": "one class counted: every cover count from F0 on x 0.6",
    "B2": "a class counted twice: every cover count from F0 on x 1.4",
    "B3": "a class ruling missing: the ordinary count is used",
    "C1": "a two-for-one split, rightly handled (a control)",
    "C2": "a split the list lacks",
    "C3": "a count restated for a split before it was filed",
    "C4": "a count restated before the split takes effect",
    "C5": "a count not restated after the split: F1's",
    "D1": "known too early: F1's rows dated as filed the day after F0",
    "D2": "very old: every count filed after F0 taken out",
    "D3": "a count dated ahead: F0's cover count's day one year on",
    "D4": "one day filed twice: F0's cover count again on F1's day at twice the value",
    "E1": "another company's file",
    "E2": "another company's counts from F0 on",
    "E3": "another company's bars from S on",
    "F1": "the close of the wrong day: every bar has the next bar's close",
    "F2": "a close adjusted for a later split",
    "F3 (9 days)": "an old close: the 9 trading days' bars that end on the as-of day of June 2020 taken out",
    "F3 (12 days)": "an old close: the same with 12",
}
SPLIT_PLANTS = ("C1", "C2", "C3", "C4", "C5", "F2")
NEEDS_F1 = ("A3", "A4", "C5", "D1", "D4")
OF_THE_NEXT_NAME = ("E1", "E2", "E3")
NO_RATIO = ("F1", "F3 (9 days)", "F3 (12 days)")            # the ratio would be a change in the name's own price: a return

NOT_AT_WORK = "not at work"
NO_CAP = "caught, no market cap"
HELD = "caught, held"
LET_THROUGH = "let through"
SAID = "another figure, and the row says the newest count is pending"
CLASSES = (NOT_AT_WORK, NO_CAP, HELD, LET_THROUGH, SAID)

READINGS = [
    "The 12 names: 'one company number in every member month' is over every row the name has in the lab's table; 'a market cap in every "
    "member month' of the six years is over the member months the name has in them (at least one), so a name need not be a member for all "
    "72. A key ruled 'not a class matter' has no class ruling, as in the lab's reader. Drawn by random.sample from the sorted keys.",
    "F0 and F1 are filings of the forms the lab reads, in the order (day filed, accession number); an amendment counts as a filing. Where "
    "one holds several cover-page rows, all are planted, and the day it describes is the latest among them.",
    "'F0's count' in C3 and C4, and 'F1's count' in C5, are the COVER count, as F0 is defined by it. The balance sheet's count of the same "
    "filing stays as filed unless it describes the split's day or later. A count is never doubled twice.",
    "A split plant keeps the name's own real splits in the list and adds the planted one. Volumes are left as they are.",
    "'Reached', for a plant on counts: under one of the two sources, the newest count public on the day in the planted copy is not the one "
    "in the honest copy (another day described, or another value). For D2 that is: a count taken out would have been the newest.",
    "Let through before an honest count takes over: the months let through before the first month, after the fault first reaches one, that "
    "is 'not at work' again.",
]
DEPARTURES = [
    "A FIFTH CLASS. The rule's four leave out a month where the lab gives a figure that is not the honest one but the row does say so: its "
    "share_count_how is 'the last accepted count: the newest is pending' where the honest run's is not. 'Caught, held' asks for the honest "
    "figure and 'let through' for a row that says nothing. These are counted on their own, with their ratios, and are in neither.",
    "NO RATIO FOR F1 AND F3. The rule asks for the ratio to the honest figure. For these it would be the name's close on one day over its "
    "close on another: a price change, and for F1 the first day's return after the as-of day, in months up to December 2023. No return is "
    "to be computed, so only the class of each month is recorded.",
    "'REACHED' WHERE NO ROW IS PLANTED. The rule words it for a planted row. C1 and C2: the as-of day is on or after S and the newest count "
    "public describes a day before S. C3 and C4: the newest cover count is F0's. C5: it is F1's. A4: the cover page only (the tag taken "
    "out does not by itself reach a month). B3: every month. E3, F1, F2 and F3: the bar the lab prices the day on is not the honest one (for F2, "
    "a price day before S).",
    "D4 REACHES NO MONTH, by the rule's own definition: on the day the second filing is public so is F1's count, which describes a later "
    "day. It is therefore 'not planted there' on every name; what the lab kept for the day filed twice is recorded under "
    "'the_value_the_lab_kept'.",
]


# --- a company's rows, and what F0, F1 and S are ----------------------------------------------------------------------

def _tag_rows(facts: dict, taxonomy: str, tag: str) -> list:
    return (((facts["facts"].get(taxonomy) or {}).get(tag) or {}).get("units") or {}).get("shares", [])


def rows_of(facts: dict, source: str) -> list:
    """Every row of a source, as they stand in the file (the rows themselves, not copies)."""
    return [row for taxonomy, tag in TAGS[source] for row in _tag_rows(facts, taxonomy, tag)]


def only_the_counts(facts: dict) -> dict:
    """A copy of a facts file that holds the two sources' tags and nothing else."""
    out: dict = {"facts": {}}
    for taxonomy, tag in TAGS[COVER] + TAGS[SHEET]:
        node = (facts["facts"].get(taxonomy) or {}).get(tag)
        if node:
            out["facts"].setdefault(taxonomy, {})[tag] = {"units": copy.deepcopy(node["units"])}
    return out


def cover_filings(facts: dict) -> list:
    """The filings that hold a cover-page count, oldest first: [{"accn", "filed", "on", "value"}]."""
    found: dict = {}
    for row in rows_of(facts, COVER):
        if (row.get("form") or "").split("/")[0] not in share_counts.ACCEPTED_FORMS or row.get("val") is None:
            continue
        one = {"accn": row["accn"], "filed": date.fromisoformat(row["filed"]), "on": date.fromisoformat(row["end"]), "value": row["val"]}
        if row["accn"] not in found or one["on"] > found[row["accn"]]["on"]:
            found[row["accn"]] = one
    return sorted(found.values(), key=lambda filing: (filing["filed"], filing["accn"]))


def nth_after(bars: list, day: date, n: int) -> date | None:
    """The n-th trading day after `day`, by the name's own bars."""
    later = [bar[0] for bar in bars if bar[0] > day]
    return later[n - 1] if len(later) >= n else None


def a_name(key: str, facts: dict, bars: list, splits: list, **more) -> dict:
    """A name as the plants take it, with its F0, F1 and S (None where it has none)."""
    filings = cover_filings(facts)
    at = next((i for i, filing in enumerate(filings) if filing["filed"].year == 2020), None)
    f0 = filings[at] if at is not None else None
    f1 = filings[at + 1] if at is not None and at + 1 < len(filings) else None
    return {"key": key, "facts": facts, "bars": bars, "splits": splits, "f0": f0, "f1": f1,
            "s": nth_after(bars, f0["on"], 11) if f0 else None, **more}


# --- the plants -------------------------------------------------------------------------------------------------------

def _times(facts: dict, source: str, by: float, chosen=lambda row: True) -> None:
    for row in rows_of(facts, source):
        if chosen(row):
            row["val"] = row["val"] * by


def split_day(code: str, name: dict) -> date | None:
    """The day the planted split takes effect."""
    if code == "C3":
        earlier = [bar[0] for bar in name["bars"] if bar[0] < name["f0"]["filed"]]
        return earlier[-1] if earlier else None
    return nth_after(name["bars"], name["f0"]["filed"], 5) if code == "C4" else name["s"]


def planted(code: str, name: dict, other: dict | None = None) -> dict | None:
    """What the lab is handed with the fault in it: {"facts", "bars", "splits", ...}, a copy. None where the name lacks
    what the plant needs. `other` is the next drawn name."""
    got = {"facts": copy.deepcopy(name["facts"]), "bars": list(name["bars"]), "splits": list(name["splits"]), "ruling": name.get("ruling")}
    facts, f0, f1, s = got["facts"], name["f0"], name["f1"], name["s"]
    if code == "B3":
        return {**got, "ruling": None, "facts_of": name.get("facts_of")} if name.get("ruling") else None
    if f0 is None or s is None or (code in NEEDS_F1 and f1 is None):
        return None

    def of(*filings):
        accessions = {filing["accn"] for filing in filings}
        return lambda row: row["accn"] in accessions

    def from_f0(row):
        return date.fromisoformat(row["filed"]) >= f0["filed"]

    if code in ("A1", "A2", "A5", "A6"):
        by = {"A1": 1000, "A2": 1000, "A5": 1 / 1000, "A6": 1.9}[code]
        _times(facts, COVER, by, of(f0))
        if code == "A2":
            mine = [row for row in rows_of(facts, SHEET) if row["accn"] == f0["accn"]]
            if not mine:
                return None
            newest = max(row["end"] for row in mine)
            _times(facts, SHEET, by, lambda row: row["accn"] == f0["accn"] and row["end"] == newest)
    elif code in ("A3", "A4"):
        _times(facts, COVER, 1000, of(f0, f1))
        if code == "A4":
            for taxonomy, tag in TAGS[SHEET]:
                facts["facts"].get(taxonomy, {}).pop(tag, None)
    elif code == "A7":
        _times(facts, COVER, 1000)
        _times(facts, SHEET, 1000)
    elif code in ("B1", "B2"):
        _times(facts, COVER, 0.6 if code == "B1" else 1.4, from_f0)
    elif code in SPLIT_PLANTS:
        day = split_day(code, name)
        if day is None:
            return None
        restated = of(f0) if code in ("C3", "C4") else lambda row: False
        left = of(f1) if code == "C5" else lambda row: False
        after = lambda row: date.fromisoformat(row["end"]) >= day  # noqa: E731
        _times(facts, COVER, 2, lambda row: (after(row) or restated(row)) and not left(row))
        _times(facts, SHEET, 2, after)
        got["bars"] = [(bar[0], bar[1] / 2, *bar[2:]) if bar[0] >= day or code == "F2" else bar for bar in got["bars"]]
        if code != "C2":
            got["splits"] = sorted([*got["splits"], (day, 2.0)])
    elif code == "D1":
        for row in rows_of(facts, COVER) + rows_of(facts, SHEET):
            if row["accn"] == f1["accn"]:
                row["filed"] = (f0["filed"] + timedelta(days=1)).isoformat()
    elif code == "D2":
        for taxonomy, tag in TAGS[COVER] + TAGS[SHEET]:
            rows = _tag_rows(facts, taxonomy, tag)
            rows[:] = [row for row in rows if date.fromisoformat(row["filed"]) <= f0["filed"]]
    elif code == "D3":
        for row in rows_of(facts, COVER):
            if row["accn"] == f0["accn"]:
                day = date.fromisoformat(row["end"])
                row["end"] = day.replace(year=day.year + 1, day=28 if (day.month, day.day) == (2, 29) else day.day).isoformat()
    elif code == "D4":
        rows = _tag_rows(facts, *TAGS[COVER][0])
        rows += [{**row, "val": row["val"] * 2, "filed": f1["filed"].isoformat(), "accn": f1["accn"]} for row in rows if row["accn"] == f0["accn"]]
    elif code == "E1":
        got["facts"] = copy.deepcopy(other["facts"])
    elif code == "E2":
        got["facts"] = {"facts": {}}
        for taxonomy, tag in TAGS[COVER] + TAGS[SHEET]:
            rows = ([dict(row) for row in _tag_rows(facts, taxonomy, tag) if not from_f0(row)]
                    + [dict(row) for row in _tag_rows(other["facts"], taxonomy, tag) if from_f0(row)])
            if rows:
                got["facts"]["facts"].setdefault(taxonomy, {})[tag] = {"units": {"shares": rows}}
    elif code == "E3":
        got["bars"] = [bar for bar in name["bars"] if bar[0] < s] + [bar for bar in other["bars"] if bar[0] >= s]
    elif code == "F1":
        bars = name["bars"]
        got["bars"] = [(bar[0], later[1], *bar[2:]) for bar, later in zip(bars, [*bars[1:], bars[-1]], strict=True)]
    elif code.startswith("F3"):
        if name.get("old_close_day") is None:
            return None
        upto = [bar for bar in name["bars"] if bar[0] <= name["old_close_day"]]
        taken = {bar[0] for bar in upto[-(9 if "(9" in code else 12):]}
        got["bars"] = [bar for bar in name["bars"] if bar[0] not in taken]
    else:
        raise ValueError(f"no plant {code!r}")
    return got


# --- whether a month is reached ---------------------------------------------------------------------------------------

def _bar_on(bars: list, day: date):
    return next((bar for bar in reversed(bars) if bar[0] <= day), None)


def _count(series: list, day: date):
    found = share_counts.as_of(series, day)
    return (found["on"], found["value"]) if found else None


def reaches(code: str, name: dict, got: dict):
    """A function of the as-of day: does the fault reach it? (READINGS and DEPARTURES say how each is read.)"""
    if code == "B3":
        return lambda day: True
    if code == "F2":
        return lambda day: (_bar_on(name["bars"], day) or (day,))[0] < name["s"]
    if code in ("E3", "F1") or code.startswith("F3"):
        return lambda day: (_bar_on(got["bars"], day) or ())[:2] != (_bar_on(name["bars"], day) or ())[:2]

    from research.lab import market_cap

    honest = market_cap.counts_from(name["facts"])
    if code in ("C1", "C2"):
        order = [(source, honest[source]) for source in market_cap.SOURCES]

        def between(day: date) -> bool:
            newest = share_counts.newest_of(order, day)
            return newest is not None and newest["on"] < name["s"] <= day
        return between
    if code in ("C3", "C4", "C5"):
        filing = name["f1"] if code == "C5" else name["f0"]
        return lambda day: (_count(honest[COVER], day) or (None,))[0] == filing["on"]
    mine = market_cap.counts_from(got["facts"])
    sources = (COVER,) if code == "A4" else (COVER, SHEET)
    return lambda day: any(_count(mine[source], day) != _count(honest[source], day) for source in sources)


# --- the lab's own functions, and the class of a month ------------------------------------------------------------------

def lab_rows(name: dict, inputs: dict, from_reports: dict | None = None) -> list:
    """The lab's rows for the name's member months [(month, as-of day, company number)] on `inputs`, put together as the
    lab's build of its table does."""
    from research.lab import market_cap, share_classes, universe

    ruling, counts_of, out = inputs.get("ruling"), {}, []
    for month, as_of, cik in name["members"]:
        facts = inputs["facts_of"][cik] if inputs.get("facts_of") else inputs["facts"]
        if cik not in counts_of:
            counts_of[cik] = market_cap.accepted_counts(market_cap.counts_from(facts), inputs["splits"]) if facts is not None else None
        class_count = None
        if ruling is not None and ruling != "none":
            class_count = share_classes.count_on(name["key"], as_of, rulings={name["key"]: ruling}, companyfacts=facts,
                                                 from_reports=from_reports or {}, splits=inputs["splits"])
        out.append(universe.row(key=name["key"], universe="sp500", month=month, as_of=as_of, cik=cik, sic=None, industry=None,
                                counts=counts_of[cik], bars=inputs["bars"], splits=inputs["splits"], class_ruling=ruling, class_count=class_count))
    return out


def classify(honest: dict, got: dict, reached: bool) -> str:
    """The class of one member month. `honest` is the control's row, which has a market cap."""
    from research.lab import share_count_candidates as rules

    if got["market_cap"] is None:
        if not got["no_market_cap_why"]:
            raise ValueError("no market cap and no reason in the row")
        return NO_CAP
    if math.isclose(got["market_cap"], honest["market_cap"], rel_tol=WITHIN):
        return HELD if reached else NOT_AT_WORK
    said = got["share_count_how"] == rules.THE_LAST_ACCEPTED and honest["share_count_how"] != rules.THE_LAST_ACCEPTED
    return SAID if said else LET_THROUGH


def outcomes(code: str, name: dict, honest: list, other: dict | None) -> list | None:
    """[(class, ratio to the honest figure or None, the lab's row)] a member month; None where it cannot be planted."""
    got = planted(code, name, other)
    if got is None:
        return None
    reached = reaches(code, name, got)
    out = []
    for was, now in zip(honest, lab_rows(name, got), strict=True):
        kind = classify(was, now, reached(was["date"]))
        ratio = now["market_cap"] / was["market_cap"] if kind in (LET_THROUGH, SAID) and code not in NO_RATIO else None
        out.append((kind, ratio, now))
    return out


def before_an_honest_count(kinds: list) -> dict:
    """The months let through before the first month that is 'not at work' again after the fault is first at work."""
    first = next((i for i, kind in enumerate(kinds) if kind != NOT_AT_WORK), None)
    if first is None:
        return {"member_months": 0, "an_honest_count_took_over": None}
    end = next((i for i in range(first, len(kinds)) if kinds[i] == NOT_AT_WORK), None)
    return {"member_months": kinds[first:end].count(LET_THROUGH), "an_honest_count_took_over": end is not None}


def spread(ratios: list) -> dict | None:
    return {"smallest": min(ratios), "median": median(ratios), "largest": max(ratios)} if ratios else None


def counted(results: list) -> dict:
    """What is counted over some months: the classes, the lab's reasons, and the ratios."""
    kinds = Counter(kind for kind, _, _ in results)
    return {**{kind: kinds[kind] for kind in CLASSES},
            "reasons": dict(Counter(row["no_market_cap_why"] for kind, _, row in results if kind == NO_CAP).most_common()),
            "ratio_let_through": spread([ratio for kind, ratio, _ in results if kind == LET_THROUGH and ratio is not None]),
            "ratio_where_the_row_says_pending": spread([ratio for kind, ratio, _ in results if kind == SAID and ratio is not None])}


def months_of(results: list, honest: list, wanted: str) -> dict | None:
    """The first and last month of a class and the one furthest from the honest figure, as evidence."""
    mine = [(ratio, row, was) for (kind, ratio, row), was in zip(results, honest, strict=True) if kind == wanted]
    if not mine:
        return None
    out = {"first": mine[0][1]["month"], "last": mine[-1][1]["month"]}
    if mine[0][0] is not None:
        ratio, row, was = max(mine, key=lambda one: abs(math.log(one[0])))
        out["furthest"] = {"month": row["month"], "ratio": ratio, "market_cap": row["market_cap"], "honest_market_cap": was["market_cap"],
                           "shares": row["shares"], "honest_shares": was["shares"], "share_count_on": row["share_count_on"], "how": row["share_count_how"]}
    return out


# --- the names and the run ----------------------------------------------------------------------------------------------

def against_the_table(rows: list, table: dict) -> list:
    """The control: the member months where the lab's functions do not give the lab's table."""
    off = []
    for row in rows:
        on_disk = table[row["month"]]["market_cap"]
        on_disk = None if on_disk is None or on_disk != on_disk else on_disk
        same = row["market_cap"] is None if on_disk is None else row["market_cap"] is not None and math.isclose(row["market_cap"], on_disk, rel_tol=WITHIN)
        if not same:
            off.append({"month": row["month"], "run": row["market_cap"], "on_disk": on_disk})
    return off


def _commit() -> dict:
    def git(*words):
        return subprocess.run(["git", *words], cwd=HERE, capture_output=True, text=True, check=True).stdout.strip()
    return {"commit": git("rev-parse", "HEAD"), "working_copy_clean": git("status", "--porcelain") == ""}


def main() -> None:
    from research.lab import paths, results
    from research.lab0 import edgar_raw, guard

    guard.use_scratch(paths.scratch_db())

    import pandas as pd

    from research.lab import market_cap, prices, share_classes

    if RESULT.is_file():
        raise results.ResultExistsError(f"{RESULT.name} is already there: rename the earlier run first")

    def facts_file(cik: str) -> dict | None:
        """As the lab's build opens it: the same folders in the same order."""
        for folder in (paths.raw("edgar", "companyfacts"), paths.raw("edgar_phase1", "companyfacts")):
            path = folder / f"CIK{cik}.json.gz"
            if path.is_file():
                return edgar_raw.read_json(path)
        return None

    table = pd.read_parquet(paths.must_exist(paths.panels("phase1", "universe_sp500.parquet")),
                            columns=["date", "month", "ticker", "cik", "market_cap", "no_market_cap_why"])
    rulings = share_classes.read_rulings(RULINGS / "share_class_rulings.csv")
    from_reports = {"visa": share_classes.read_as_converted(RULINGS / "visa_as_converted.csv"),
                    "berkshire": share_classes.read_class_b_terms(RULINGS / "berkshire_class_b_terms.csv")}
    files = prices.default_files()

    # the names that can be drawn
    six_years = table[table["month"].between(FIRST_MONTH, LAST_MONTH)]
    always = {key for key, rows in six_years.groupby("ticker") if rows["market_cap"].notna().all()}
    one_number = {key for key, rows in table.groupby("ticker") if rows["cik"].notna().all() and rows["cik"].nunique() == 1}
    can_be_drawn = []
    for key in sorted(key for key in always & one_number if key not in rulings):
        facts = facts_file(table.loc[table["ticker"] == key, "cik"].iloc[0])
        counts = market_cap.counts_from(facts) if facts else {}
        if facts and all(any(count["filed"].year == 2019 for count in counts[source]) for source in (COVER, SHEET)):
            can_be_drawn.append(key)
    of_classes = sorted(key for key in always if rulings.get(key) == "average")
    rng = random.Random(SEED)
    drawn = rng.sample(can_be_drawn, DRAWN)
    drawn_classes = rng.sample(of_classes, DRAWN_CLASSES)
    print(f"{len(can_be_drawn)} names can be drawn, {len(of_classes)} with their classes added up; drawn: {drawn} and {drawn_classes}", flush=True)

    # the names, and the control
    names, honest, control = {}, {}, {}
    for key in drawn + drawn_classes:
        rows = six_years[six_years["ticker"] == key].sort_values("date")
        members = [(row.month, row.date, row.cik) for row in rows.itertuples()]
        try:
            splits = prices.share_splits(key, files)
        except FileNotFoundError:
            splits = []
        whole = {cik: facts_file(cik) for cik in {member[2] for member in members}}
        newest = whole[members[-1][2]]
        counts = only_the_counts(newest)
        if market_cap.counts_from(counts) != market_cap.counts_from(newest):
            raise AssertionError(f"{key}: the counts taken out of the facts file are not the counts the lab reads from it")
        name = a_name(key, counts, prices.own_bars(key, files), splits, members=members, ruling=rulings.get(key),
                      old_close_day=next((day for month, day, _ in members if month == OLD_CLOSE_MONTH), None))
        if name["ruling"]:
            name["facts_of"] = whole
        honest[key] = lab_rows(name, name, from_reports)
        off = against_the_table(honest[key], {row.month: {"market_cap": row.market_cap} for row in rows.itertuples()})
        names[key] = name
        control[key] = {"member_months": len(members), "differ": len(off), "passed": not off, "first_that_differ": off[:5]}
    passed = [key for key in drawn + drawn_classes if control[key]["passed"]]
    print(f"the control: {len(passed)} of {len(control)} names give the lab's table in every member month", flush=True)

    # the plants
    plants = {}
    for code, words in PLANTS.items():
        each, pooled = {}, []
        for key in drawn_classes if code == "B3" else drawn:
            if key not in passed:
                continue
            name = names[key]
            other = names[drawn[(drawn.index(key) + 1) % len(drawn)]] if code in OF_THE_NEXT_NAME else None
            got = outcomes(code, name, honest[key], other)
            if got is None:
                each[key] = {"planted_there": False, "why": "the name lacks a filing, a count, a bar or an as-of day the plant needs"}
                continue
            handed = planted(code, name, other)
            reached = reaches(code, name, handed)
            days = [row["date"] for row in honest[key]]
            n_reached = sum(1 for day in days if reached(day))
            each[key] = {"planted_there": n_reached > 0, "member_months": len(got), "reached": n_reached, **counted(got),
                         "let_through_before_an_honest_count_takes_over": before_an_honest_count([kind for kind, _, _ in got]),
                         "months_let_through": months_of(got, honest[key], LET_THROUGH), "months_the_row_says_pending": months_of(got, honest[key], SAID)}
            if other is not None:
                each[key]["the_other_company"] = other["key"]
            if code in SPLIT_PLANTS:
                each[key]["split_day"] = split_day(code, name)
            if code == "D4":
                kept = next(count for count in market_cap.counts_from(handed["facts"])[COVER] if count["on"] == name["f0"]["on"])
                each[key]["the_value_the_lab_kept"] = {**kept, "as_first_filed": kept["value"] == float(name["f0"]["value"])}
            pooled += got
        there = [one for one in each.values() if one["planted_there"]]
        total = {"names": len(each), "names_planted_there": len(there), "reached": sum(one["reached"] for one in there), **counted(pooled),
                 "let_through_before_an_honest_count_takes_over": sum(one["let_through_before_an_honest_count_takes_over"]["member_months"] for one in there)}
        plants[code] = {"the_fault": words, "total": total, "names": each}
        ratio = total["ratio_let_through"]
        print(f"{code}: planted on {len(there)}, reached {total['reached']}, no market cap {total[NO_CAP]}, held {total[HELD]}, let through "
              f"{total[LET_THROUGH]}" + (f" (median {ratio['median']:.4g}, largest {ratio['largest']:.4g})" if ratio else "") + f", said pending {total[SAID]}",
              flush=True)

    out = {"what_it_is": __doc__, "no_return_read": True, **_commit(), "seed": SEED, "months": [FIRST_MONTH, LAST_MONTH],
           "readings": READINGS, "departures": DEPARTURES,
           "names_that_can_be_drawn": len(can_be_drawn), "names_with_classes_that_can_be_drawn": len(of_classes),
           "drawn": [{"key": key, "cik": sorted({member[2] for member in names[key]["members"]}), "for": "B3" if key in drawn_classes else "all but B3",
                      "f0": names[key]["f0"], "f1": names[key]["f1"], "s": names[key]["s"],
                      "the_tags_the_engine_count_comes_from": [f"{taxonomy}:{tag}" for taxonomy, tag in TAGS[SHEET] if _tag_rows(names[key]["facts"], taxonomy, tag)]}
                     for key in drawn + drawn_classes],
           "control": control, "plants": plants}
    guard.assert_scratch(paths.scratch_db())
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
