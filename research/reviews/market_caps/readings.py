"""
EACH DIFFERENCE PUT DOWN TO ONE CHOICE: the red team's own market cap made again with ONE choice of its reading moved
to the lab's, for each of eight choices, and with all eight moved. NO RETURN IS READ, NO ENTRY IS RUN, NO CALL IS MADE.

WRITTEN AFTER THE LAB'S CODE WAS READ, and after the comparison as committed was made (compare.json, 359 member months
differ). own_caps.py is not changed: it stays as it was written blind. The rule it serves is in own_caps.py's first
lines: "a kind of difference is put down to a choice only by moving that one choice to the lab's and counting again."

THE EIGHT CHOICES, this side's first and the lab's second:
  forms          every form a count is filed in | annual and quarterly reports alone (10-K, 10-Q, 20-F, 40-F and their
                 amendments; so no transition report, 10-KT or 10-QT)
  one day        of two values filed for one day a count describes, the one filed later | the one filed FIRST
  dated ahead    a count that describes a day after the day it was filed is not read | it is read like any other
  in the count   every split after the day a count describes scales it | a split on or before the day the count was
                 FILED does not, where the count is nearer (as a ratio) to the split's factor times the count before it
                 than to the count before it (the lab's market_cap.split_scaling, in this side's own lines)
  split factor   the simplest fraction near the step, found with this side's thresholds | the step as found: the median
                 ratio of the five bars before over the five from the day, where one bar's ratio differs from the next by
                 over 1%, and a fix matched on its own day (the lab's lab0.splits.split_events, in this side's own lines)
  the average    a quarter of 80 to 100 days, the value filed later | 75 to 100 days, the value filed first, and of the
                 periods that end on one day the shortest
  sheet tag      us-gaap:CommonStockSharesOutstanding | what the lab's market_cap.counts_from hands over as "engine tag"
                 (the engine's own function, with two tags of foreign filers)
  bars           this side's reading of price_pieces.csv | the lab's own door, research.lab.prices.own_bars

Rule C is this side's own in every reading. What is left with all eight moved is read row by row.

COUNTED, for each reading, by index, in every month and in the test window (as-of days to 30 April 2024): each kind of
own_caps.compare. And for the member months that differ as committed: which single choice, moved, makes the two sides
agree (one, several, none but all eight together, or not even those).

Every row of every reading is kept in the working copy's own research/data/reviews/market_caps/readings_<index>.parquet
(git-ignored).

RUN AGAIN, once. The first run (kept as results/readings_run1.json) counted a member month where NEITHER side has a
market cap as a difference: the lab's blank came back from a table as not-a-number and was taken for a figure. So its
counts by reading are too high by the member months with none on both sides (2,279 and 1,879), and its "left with all
eight moved" holds them. The line that reads a blank (`kinds_of`) has a test since. The review reads the second run
alone.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.market_caps.readings
"""
from __future__ import annotations

import gzip
import json
import math
from collections import Counter
from datetime import date
from pathlib import Path
from statistics import median

from research.reviews.market_caps import own_caps as O
from research.reviews.market_caps import own_table as T

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "readings.json"
LOCAL = HERE.parents[1] / "data" / "reviews" / "market_caps"
PERIODIC = frozenset({"10-K", "10-Q", "20-F", "40-F"})
CHOICES = ("forms", "one day", "dated ahead", "in the count", "split factor", "the average", "sheet tag", "bars")
AS_COMMITTED, ALL = "as committed", "all eight"
READINGS = (AS_COMMITTED, *CHOICES, ALL)
AGREES = ("agree", "agree: both none")


# --- the choices, each in this side's own lines --------------------------------------------------------------------

def periodic(rows: list) -> list:
    """Rows (each with a `form` last) filed in an annual or a quarterly report, amendments too."""
    return [row for row in rows if (row[-1] or "").split("/")[0] in PERIODIC]


def first_filed(counts: list) -> list:
    """Of the counts that describe one day, the one filed first."""
    first: dict = {}
    for count in counts:
        if count.end not in first or count.filed < first[count.end].filed:
            first[count.end] = count
    return [first[end] for end in sorted(first)]


def shortest_first_filed(averages: list) -> list:
    """Averages as the lab reads them: of one period the value filed first; of the periods ending one day, the shortest."""
    first: dict = {}
    for row in averages:
        if (row.start, row.end) not in first or row.filed < first[(row.start, row.end)].filed:
            first[(row.start, row.end)] = row
    shortest: dict = {}
    for row in first.values():
        if row.end not in shortest or (row.end - row.start) < (shortest[row.end].end - shortest[row.end].start):
            shortest[row.end] = row
    return [shortest[end] for end in sorted(shortest)]


def not_in_the_count(count, series: list, splits: list, day: date) -> list:
    """The splits that still scale `count` on `day`, when one already in the count is left out: `series` is every
    count of the same source."""
    earlier = [other for other in series if other.end < count.end]
    previous = max(earlier, key=lambda other: other.end) if earlier else None
    ratio = None
    if previous is not None and previous.value > 0 and count.value > 0:
        ratio = count.value / (previous.value * O.factor(splits, after=previous.end, to=count.end))
    kept = []
    for when, size in splits:
        if not count.end < when <= day:
            kept.append((when, size))
        elif when <= count.filed and ratio is not None and abs(math.log(ratio / size)) < abs(math.log(ratio)):
            ratio /= size
        else:
            kept.append((when, size))
    return kept


def splits_as_found(raw: list, adjusted: list) -> list:
    """The steps as the lab finds them: one bar's ratio over the next's off by more than 1%, then the median of the
    five ratios before over the median of the five from the day, kept where that is off by more than 1%."""
    other = dict(adjusted)
    points = [(day, close / other[day]) for day, close in raw if other.get(day) and close and close > 0 and other[day] > 0]
    found, since = [], 0
    for at in range(1, len(points)):
        if abs(points[at - 1][1] / points[at][1] - 1.0) <= 0.01:
            continue
        step = median(ratio for _, ratio in points[max(since, at - 5):at]) / median(ratio for _, ratio in points[at:at + 5])
        if abs(step - 1.0) > 0.01:
            found.append((points[at][0], step))
            since = at
    return found


def fixes_on_their_day(listed: list, fixes: list) -> list:
    out = dict(listed)
    for fix in fixes:
        scaling = fix["count_scaling"].strip()
        if scaling == "none":
            out.pop(fix["day"], None)
        else:
            out[fix["day"]] = float(__import__("fractions").Fraction(scaling))
    return sorted(out.items())


# --- what is read once ---------------------------------------------------------------------------------------------

def _rows(facts: dict, where: tuple) -> list:
    rows = facts.get("facts", {}).get(where[0], {}).get(where[1], {}).get("units", {}).get("shares", [])
    return [(row["filed"], row.get("start"), row["end"], float(row["val"]), row["accn"], row.get("form")) for row in rows
            if row.get("filed") and row.get("end") and row.get("val") is not None]


class Read:
    """A company number's rows and a key's price rows, read once and kept small."""

    def __init__(self, raw_root: Path, rulings: T.Rulings) -> None:
        self.root, self.rulings, self.companies, self.keys = raw_root, rulings, {}, {}

    def company(self, cik: str):
        if cik not in self.companies:
            from research.lab import market_cap

            there = [path for path in (self.root.joinpath(*folder, f"CIK{cik}.json.gz") for folder in T.FACTS_FOLDERS) if path.is_file()]
            if not there:
                self.companies[cik] = None
            else:
                with gzip.open(there[0], "rt", encoding="utf-8") as handle:
                    facts = json.load(handle)
                engine = [(str(row["filed"]), None, str(row["on"]), float(row["value"]), "", "10-Q") for row in market_cap.counts_from(facts)["engine tag"]]
                self.companies[cik] = {"cover": _rows(facts, O.COVER), "sheet": _rows(facts, O.SHEET), "average": _rows(facts, O.AVERAGE), "engine": engine}
        return self.companies[cik]

    def key(self, key: str) -> dict:
        if key not in self.keys:
            raw = {piece: self._price(piece, "raw", key) for piece in T.PRICE_FOLDERS}
            adjusted = {piece: self._price(piece, "split", key) for piece in T.PRICE_FOLDERS}
            self.keys[key] = {"raw": raw, "adjusted": adjusted}
        return self.keys[key]

    def _price(self, piece: str, kind: str, key: str) -> list:
        path = self.root.joinpath(*T.PRICE_FOLDERS[piece], kind, O.file_stem(key) + ".json")
        return json.loads(path.read_text(encoding="utf-8"))["rows"] if path.is_file() else []


def _counts(rows: list, source: str) -> list:
    return [O.Count(filed=date.fromisoformat(filed), end=date.fromisoformat(end), value=value, source=source, accn=accn) for filed, _, end, value, accn, _ in rows]


def _averages(rows: list) -> list:
    return [O.Average(filed=date.fromisoformat(filed), start=date.fromisoformat(start), end=date.fromisoformat(end), value=value, accn=accn)
            for filed, start, end, value, accn, _ in rows if start]


class Reading:
    """The red team's market cap with the choices named in `moved` moved to the lab's."""

    def __init__(self, moved: frozenset, read: Read, rulings: T.Rulings, files) -> None:
        self.moved, self.read, self.rulings, self.files = moved, read, rulings, files
        self.prices, self.sources, self.walks = {}, {}, {}

    def _listed(self, key: str, kept: dict) -> list:
        find = splits_as_found if "split factor" in self.moved else O.splits_in
        found = {piece: find([(T._day(row[0]), row[1]) for row in kept["raw"][piece]], [(T._day(row[0]), row[1]) for row in kept["adjusted"][piece]])
                 for piece in T.PRICE_FOLDERS}
        pieces = [row for row in self.rulings.pieces.get(key, []) if row["piece"] == "earlier"]
        if not kept["raw"]["earlier"]:
            return found["first"]
        cut = pieces[0]["not_after"] if pieces and pieces[0]["not_after"] else None
        if cut is None and kept["raw"]["first"]:
            cut = T._day(kept["raw"]["first"][0][0])
            return [event for event in found["earlier"] if event[0] < cut] + [event for event in found["first"] if event[0] >= cut]
        if cut is None:
            return found["earlier"]
        return [event for event in found["earlier"] if event[0] <= cut] + [event for event in found["first"] if event[0] > cut]

    def of_key(self, key: str) -> tuple:
        if key not in self.prices:
            kept = self.read.key(key)
            if "bars" in self.moved:
                from research.lab import prices

                bars = prices.own_bars(key, self.files)
            else:
                bars = O.own_bars(O.traded(kept["raw"]["first"]), O.traded(kept["raw"]["earlier"]), self.rulings.pieces.get(key, []), self.rulings.ends.get(key))
            fixes = self.rulings.fixes.get(key, [])
            listed = sorted(self._listed(key, kept))
            splits = fixes_on_their_day(listed, fixes) if "split factor" in self.moved else O.share_splits(listed, fixes)
            self.prices[key] = (bars, splits)
        return self.prices[key]

    def of_company(self, cik: str):
        if cik not in self.sources:
            kept = self.read.company(cik)
            if kept is None:
                self.sources[cik] = None
            else:
                rows = {name: (periodic(kept[name]) if "forms" in self.moved else kept[name]) for name in ("cover", "sheet", "average")}
                cover = _counts(rows["cover"], "cover")
                sheet = _counts(kept["engine"], "sheet") if "sheet tag" in self.moved else _counts(rows["sheet"], "sheet")
                averages = _averages(rows["average"])
                if "one day" in self.moved:
                    cover, sheet = first_filed(cover), first_filed(sheet)
                if "the average" in self.moved:
                    averages = shortest_first_filed(averages)
                self.sources[cik] = (cover, sheet, averages)
        return self.sources[cik]

    def one(self, key: str, cik, day: date) -> dict:
        bars, splits = self.of_key(key)
        priced = O.close_on(bars, day)
        price_day, close = priced if priced else (None, None)
        rule = self.rulings.classes.get(key, T.ORDINARY)
        series: list = []
        if rule == T.NONE:
            chosen = O.Chosen(why=O.CLASS_NONE)
        elif rule in (T.BERKSHIRE, T.VISA):
            series = self.rulings.totals[rule]
            chosen = O.dated_total(series, day)
        else:
            counts = self.of_company(cik) if cik else None
            if counts is None:
                chosen = O.Chosen(why=O.NO_COMPANY)
            elif rule == T.AVERAGE:
                series = [O.Count(filed=row.filed, end=row.end, value=row.value, source="average", accn=row.accn) for row in counts[2]
                          if (75 if "the average" in self.moved else O.QUARTER[0]) <= (row.end - row.start).days + 1 <= O.QUARTER[1] and row.value > 0]
                chosen = self._average(counts[2], splits, day)
            else:
                if (cik, key) not in self.walks:
                    self.walks[(cik, key)] = O._walk(counts[0], counts[1], splits)
                chosen = O.ordinary_from(self.walks[(cik, key)], day)
                if chosen.count is not None:
                    series = [row for row in (counts[0] if chosen.count.source == "cover" else counts[1]) if row.value > 0]
        scaling = splits
        if "in the count" in self.moved and chosen.count is not None:
            scaling = not_in_the_count(chosen.count, series, splits, day)
        result = O.market_cap(chosen, scaling, close, price_day, day)
        count = chosen.count
        return {"date": day, "key": key, "close": close, "price_day": price_day, "count": count.value if count else None,
                "count_on": count.end if count else None, "count_filed": count.filed if count else None, "count_source": count.source if count else None,
                "how": chosen.how, "shares": result.shares, "unchecked": result.unchecked, "market_cap": result.market_cap, "why": result.why}

    def _average(self, rows: list, splits: list, day: date) -> O.Chosen:
        if "the average" not in self.moved:
            return O.average(rows, splits, day)
        low, real = O.QUARTER, O.QUARTER
        try:
            O.QUARTER = (75, real[1])
            return O.average(rows, splits, day)
        finally:
            O.QUARTER = low


# --- counted -------------------------------------------------------------------------------------------------------

def kinds_of(mine: list, labs: list) -> list:
    """The kind of each member month. A blank is None on either side: a not-a-number (what a table gives back for a
    blank) is read as a blank, never as a figure."""
    def blank(value):
        return None if value is None or value != value else float(value)
    return [O.compare(blank(own), blank(lab)) for own, lab in zip(mine, labs)]


def put_down_to(kinds: dict) -> str:
    """Which choice a member month's difference is put down to: `kinds` is {reading: its kind there}."""
    if kinds[AS_COMMITTED] in AGREES:
        return "agrees as committed"
    alone = [choice for choice in CHOICES if kinds[choice] in AGREES]
    if len(alone) == 1:
        return alone[0]
    if alone:
        return "any of: " + ", ".join(alone)
    return "no one choice; all eight together" if kinds[ALL] in AGREES else "left with all eight moved"


def main() -> None:
    import pandas as pd

    from research.lab import paths, prices, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    LOCAL.mkdir(parents=True, exist_ok=True)
    rulings = T.Rulings()
    read = Read(paths.raw(), rulings)
    files = prices.default_files()
    dated_ahead_real = O._readable
    out: dict = {"what_it_is": __doc__, "no_return_read": True, **T._commit(), "readings": list(READINGS), "indexes": {}}
    for index in T.INDEXES:
        members = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")), columns=["month", "as_of", "key"])
        lab = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")), columns=["date", "ticker", "cik", "market_cap"])
        lab_of = {(row.date, row.ticker): (row.cik if isinstance(row.cik, str) and row.cik else None, None if row.market_cap != row.market_cap else float(row.market_cap))
                  for row in lab.itertuples(index=False)}
        months = [(member.key, member.as_of if isinstance(member.as_of, date) else date.fromisoformat(str(member.as_of)[:10])) for member in members.itertuples(index=False)]
        labs = [lab_of[(day, key)][1] for key, day in months]        # kept as a list: in a table a blank comes back as not-a-number, which is not None
        table = pd.DataFrame({"date": [day for _, day in months], "key": [key for key, _ in months], "lab_market_cap": labs})
        counted: dict = {}
        for name in READINGS:
            moved = frozenset() if name == AS_COMMITTED else frozenset(CHOICES) if name == ALL else frozenset({name})
            O._readable = (lambda rows: [row for row in rows if row.value > 0]) if "dated ahead" in moved else dated_ahead_real
            try:
                reading = Reading(moved, read, rulings, files)
                rows = [reading.one(key, lab_of[(day, key)][0], day) for key, day in months]
            finally:
                O._readable = dated_ahead_real
            mine = [row["market_cap"] for row in rows]
            table[f"market_cap | {name}"] = mine
            table[f"kind | {name}"] = kinds_of(mine, labs)
            if name in (AS_COMMITTED, ALL):
                for column in ("close", "price_day", "count", "count_on", "count_filed", "count_source", "how", "shares", "why"):
                    table[f"{column} | {name}"] = [row[column] for row in rows]
            inside = table["date"] <= T.WINDOW_END
            counted[name] = {"every month": {str(kind): int(n) for kind, n in table[f"kind | {name}"].value_counts().items()},
                             "in the test window": {str(kind): int(n) for kind, n in table.loc[inside, f"kind | {name}"].value_counts().items()}}
            print(index, name, sum(n for kind, n in counted[name]["every month"].items() if kind not in AGREES), "differ", flush=True)
        table["put_down_to"] = [put_down_to({name: kind for name, kind in zip(READINGS, kinds)})
                                for kinds in zip(*(table[f"kind | {name}"].tolist() for name in READINGS))]
        results.write_new_table(LOCAL / f"readings_{index}.parquet", table)
        differ = table[table["put_down_to"] != "agrees as committed"]
        inside = differ[differ["date"] <= T.WINDOW_END]
        left = table[~table[f"kind | {ALL}"].isin(AGREES)]
        out["indexes"][index] = {
            "member_months": len(table), "by_reading": counted,
            "the_differences_as_committed_put_down_to": {
                "every month": {str(word): int(n) for word, n in differ["put_down_to"].value_counts().items()},
                "in the test window": {str(word): int(n) for word, n in inside["put_down_to"].value_counts().items()},
                "names": {str(word): sorted(part["key"].unique().tolist()) for word, part in differ.groupby("put_down_to")}},
            "left_with_all_eight_moved": {"member_months": len(left), "in_the_test_window": int((left["date"] <= T.WINDOW_END).sum()),
                                          "by_kind": {str(kind): int(n) for kind, n in left[f"kind | {ALL}"].value_counts().items()},
                                          "by_name": {str(key): int(n) for key, n in left["key"].value_counts().items()}}}
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
