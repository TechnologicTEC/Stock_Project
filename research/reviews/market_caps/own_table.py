"""
THE RED TEAM'S OWN MARKET CAP FOR EVERY MEMBER MONTH OF BOTH INDEXES, from the raw files, by own_caps.py. NO RETURN IS
READ, NO ENTRY IS RUN, NO CALL IS MADE.

WRITTEN BLIND, with own_caps.py and before any of the lab's code for its market cap was opened (that file's first
lines say what had been read). Of the lab's tables it reads the member months (month, as_of, key) and the universe
table's `cik` for each, and nothing else: no close, no count and no market cap of the lab's.

It writes one row a member month to the working copy's own research/data/reviews/market_caps/own_<index>.parquet
(git-ignored): the close and its day, the count chosen with its day, filing and source, how it was chosen, the split
factor, the scaled count, the figure before the plausibility check, the market cap, and the reason where there is
none. The counts of each are in results/own_table.json.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.market_caps.own_table
"""
from __future__ import annotations

import csv
import gzip
import json
import subprocess
from collections import Counter
from datetime import date
from pathlib import Path

from research.reviews.market_caps import own_caps as O

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "own_table.json"
LOCAL = HERE.parents[1] / "data" / "reviews" / "market_caps"
RULINGS = HERE.parents[1] / "workstreams" / "phase-1"
INDEXES = ("sp500", "sp400")
WINDOW_END = date(2024, 4, 30)
FACTS_FOLDERS = (("edgar_phase1", "companyfacts"), ("edgar", "companyfacts"))       # the later pull first
PRICE_FOLDERS = {"first": ("alpaca", "phase1_2016"), "earlier": ("alpaca", "phase1_2016_earlier")}

AVERAGE, NONE, BERKSHIRE, VISA, ORDINARY = "average", "none", "berkshire", "visa", "ordinary"


def _day(text) -> date | None:
    return date.fromisoformat(text) if text else None


def _table(name: str) -> list:
    with open(RULINGS / name, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def class_rule(ruling: str) -> str:
    if ruling.startswith("add the classes up"):
        return AVERAGE
    if ruling.startswith("no market cap"):
        return NONE
    if ruling.startswith("by hand: shares in class B terms"):
        return BERKSHIRE
    if ruling.startswith("by hand: class A as converted"):
        return VISA
    if ruling.startswith("not a class matter"):
        return ORDINARY
    raise ValueError(f"a class ruling this reader does not know: {ruling[:60]}")


class Rulings:
    def __init__(self) -> None:
        self.classes = {row["key"]: class_rule(row["ruling"]) for row in _table("share_class_rulings.csv")}
        self.fixes: dict = {}
        for row in _table("split_list_fixes.csv"):
            self.fixes.setdefault(row["key"], []).append({"day": _day(row["day"]), "count_scaling": row["count_scaling"]})
        self.pieces: dict = {}
        for row in _table("price_pieces.csv"):
            self.pieces.setdefault(row["key"], []).append({"piece": row["piece"], "not_before": _day(row["not_before"]), "not_after": _day(row["not_after"])})
        self.ends = {row["key"]: _day(row["not_after"]) for row in _table("series_rulings.csv") if row["ruling"] == "end"}
        self.totals = {
            BERKSHIRE: [O.Count(filed=_day(row["filed"]), end=_day(row["describes"]), value=float(row["class_b_terms"]), source=BERKSHIRE, accn=row["report"])
                        for row in _table("berkshire_class_b_terms.csv")],
            VISA: [O.Count(filed=_day(row["filed"]), end=_day(row["describes"]), value=float(row["as_converted_total"]), source=VISA, accn=row["report"])
                   for row in _table("visa_as_converted.csv")]}


class Prices:
    """A key's own traded bars and what scales its share counts, read once."""

    def __init__(self, raw_root: Path, rulings: Rulings) -> None:
        self.root, self.rulings, self.kept, self.notes = raw_root, rulings, {}, Counter()

    def _rows(self, piece: str, kind: str, key: str) -> list:
        path = self.root.joinpath(*PRICE_FOLDERS[piece], kind, O.file_stem(key) + ".json")
        return json.loads(path.read_text(encoding="utf-8"))["rows"] if path.is_file() else []

    def of(self, key: str) -> tuple:
        if key not in self.kept:
            pieces = self.rulings.pieces.get(key, [])
            raw = {piece: self._rows(piece, "raw", key) for piece in PRICE_FOLDERS}
            adjusted = {piece: self._rows(piece, "split", key) for piece in PRICE_FOLDERS}
            if not raw["first"] and not raw["earlier"]:
                self.notes["keys with no price file"] += 1
            bars = O.own_bars(O.traded(raw["first"]), O.traded(raw["earlier"]), pieces, self.rulings.ends.get(key))
            found = {piece: O.splits_in([(_day(row[0]), row[1]) for row in raw[piece]], [(_day(row[0]), row[1]) for row in adjusted[piece]])
                     for piece in PRICE_FOLDERS}
            earlier_rows = [row for row in pieces if row["piece"] == "earlier"]
            cut = None
            if raw["earlier"]:
                cut = earlier_rows[0]["not_after"] if earlier_rows and earlier_rows[0]["not_after"] else None
                if cut is None and raw["first"]:
                    cut = _day(raw["first"][0][0])
                    listed = [event for event in found["earlier"] if event[0] < cut] + [event for event in found["first"] if event[0] >= cut]
                elif cut is None:
                    listed = found["earlier"]
                else:
                    listed = [event for event in found["earlier"] if event[0] <= cut] + [event for event in found["first"] if event[0] > cut]
            else:
                listed = found["first"]
            fixes = self.rulings.fixes.get(key, [])
            for fix in fixes:
                near = any(abs((event[0] - fix["day"]).days) <= O.FIX_DAYS for event in listed)
                self.notes[f"fixes: {fix['count_scaling']}, {'a step found' if near else 'no step found'}"] += 1
            self.notes["steps found in the price files"] += len(listed)
            self.kept[key] = (bars, O.share_splits(sorted(listed), fixes))
        return self.kept[key]


class Filings:
    """A company number's counts, read once from the facts file."""

    def __init__(self, raw_root: Path) -> None:
        self.root, self.kept, self.notes = raw_root, {}, Counter()

    def of(self, cik: str):
        if cik not in self.kept:
            paths = [self.root.joinpath(*folder, f"CIK{cik}.json.gz") for folder in FACTS_FOLDERS]
            there = [path for path in paths if path.is_file()]
            if not there:
                self.notes["company numbers with no facts file"] += 1
                self.kept[cik] = None
            else:
                read = []
                for path in there:
                    with gzip.open(path, "rt", encoding="utf-8") as handle:
                        facts = json.load(handle)
                    read.append((O.counts_in(facts, O.COVER, "cover"), O.counts_in(facts, O.SHEET, "sheet"), O.averages_in(facts)))
                if len(read) == 2:
                    self.notes["company numbers in both folders"] += 1
                    self.notes["  of them, the same counts in both"] += int(read[0] == read[1])
                self.kept[cik] = read[0]
        return self.kept[cik]


def one(key: str, cik, day: date, rulings: Rulings, prices: Prices, filings: Filings, walks: dict) -> dict:
    bars, splits = prices.of(key)
    priced = O.close_on(bars, day)
    price_day, close = priced if priced else (None, None)
    rule = rulings.classes.get(key, ORDINARY)
    if rule == NONE:
        chosen = O.Chosen(why=O.CLASS_NONE)
    elif rule in (BERKSHIRE, VISA):
        chosen = O.dated_total(rulings.totals[rule], day)
    else:
        counts = filings.of(cik) if cik else None
        if counts is None:
            chosen = O.Chosen(why=O.NO_COMPANY)
        elif rule == AVERAGE:
            chosen = O.average(counts[2], splits, day)
        else:
            if (cik, key) not in walks:
                walks[(cik, key)] = O._walk(counts[0], counts[1], splits)
            chosen = O.ordinary_from(walks[(cik, key)], day)
    result = O.market_cap(chosen, splits, close, price_day, day)
    count = chosen.count
    return {"date": day, "key": key, "cik": cik, "class_rule": rule, "close": close, "price_day": price_day,
            "count": count.value if count else None, "count_on": count.end if count else None, "count_filed": count.filed if count else None,
            "count_source": count.source if count else None, "count_accn": count.accn if count else None, "how": chosen.how,
            "split_factor": O.factor(splits, after=count.end, to=day) if count else None, "shares": result.shares,
            "unchecked": result.unchecked, "market_cap": result.market_cap, "why": result.why}


def _commit() -> dict:
    def git(*words):
        return subprocess.run(["git", *words], cwd=HERE, capture_output=True, text=True, check=True).stdout.strip()
    return {"commit": git("rev-parse", "HEAD"), "working_copy_clean": git("status", "--porcelain") == ""}


def main() -> None:
    import pandas as pd

    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    LOCAL.mkdir(parents=True, exist_ok=True)
    rulings = Rulings()
    prices, filings, walks = Prices(paths.raw(), rulings), Filings(paths.raw()), {}
    out: dict = {"what_it_is": __doc__, "no_return_read": True, **_commit(), "indexes": {}}
    for index in INDEXES:
        members = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")), columns=["month", "as_of", "key"])
        whose = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")), columns=["date", "ticker", "cik"])
        cik_of = {(row.date, row.ticker): (row.cik if isinstance(row.cik, str) and row.cik else None) for row in whose.itertuples(index=False)}
        rows = []
        for member in members.itertuples(index=False):
            day = member.as_of if isinstance(member.as_of, date) else date.fromisoformat(str(member.as_of)[:10])
            if (day, member.key) not in cik_of:
                raise KeyError(f"{index}: the universe table has no row for {member.key} on {day}")
            rows.append({"index": index, "month": member.month, **one(member.key, cik_of[(day, member.key)], day, rulings, prices, filings, walks)})
        frame = pd.DataFrame(rows)
        results.write_new_table(LOCAL / f"own_{index}.parquet", frame)
        inside = frame[frame["date"] <= WINDOW_END]
        out["indexes"][index] = {
            "member_months": len(frame), "with_a_close": int(frame["close"].notna().sum()), "with_a_market_cap": int(frame["market_cap"].notna().sum()),
            "no_market_cap_why": {str(why): int(n) for why, n in frame.loc[frame["market_cap"].isna(), "why"].value_counts().items()},
            "how": {str(how): int(n) for how, n in frame["how"].value_counts().items()},
            "count_source": {str(source): int(n) for source, n in frame.loc[frame["market_cap"].notna(), "count_source"].value_counts().items()},
            "in_the_test_window": {"member_months": len(inside), "with_a_close": int(inside["close"].notna().sum()),
                                   "with_a_market_cap": int(inside["market_cap"].notna().sum())}}
        print(index, len(frame), "member months;", out["indexes"][index]["with_a_market_cap"], "with a market cap", flush=True)
    out["prices"] = dict(sorted(prices.notes.items()))
    out["filings"] = dict(sorted(filings.notes.items()))
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
