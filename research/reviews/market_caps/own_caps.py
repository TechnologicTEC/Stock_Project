"""
The red team's own market cap: from the share counts in SEC's raw company facts and the closes in the raw price files
to one figure for a name on a day.

WRITTEN BLIND. When this file was written the red team had read research/RULES.md, research/HANDOFF.md, the section
"Market cap, version 1" of research/lab/README.md with the universe table's columns, the lines on `market_caps` in
research/plans/filed-figures-design.md and in the evaluate-factor skill, the rulings tables it names below, the names
and shapes of the raw files, and the names of the universe table's columns. It had NOT opened research/lab/market_cap.py,
share_counts.py, share_count_candidates.py, share_classes.py, universe.py, prices.py, series.py, split_lists.py,
feature_tables.py, their tests, or any script that builds or checks the universe table. Of the universe table it had
read four columns: date, month, ticker and cik. So a figure that agrees here agrees with the words as a second reader
took them, not with the first reader's code.

WHAT IT READS
  the member months      panels/phase1/membership_monthly_<index>.parquet: month, as_of, key
  which company          the universe table's `cik` for that key and day, and nothing else of that table. So WHOSE
                         filings a name is handed is not tested by this file
  share counts           raw/edgar/companyfacts and raw/edgar_phase1/companyfacts, a company number's file as SEC gives
                         it: rows with `end`, `val`, `accn`, `form`, `filed`
  closes                 raw/alpaca/phase1_2016/raw and phase1_2016_earlier/raw (the close as traded, with volume), and
                         the folders `split` beside them (the same closes adjusted for splits)
  rulings                research/workstreams/phase-1/share_class_rulings.csv, split_list_fixes.csv, price_pieces.csv,
                         series_rulings.csv, berkshire_class_b_terms.csv and visa_as_converted.csv. The last two are
                         the lab's own readings of two companies' reports: for those two names this file is not a
                         second reading of the count, only of what is done with it

HOW THE WORDS WERE TAKEN. Each line is a choice a second reader made where the words left one. Where the lab's code
chose otherwise, the comparison shows it.
  the day                 a member month's as-of day: the last trading day before the month
  the close               "the close as traded on the name's newest own bar": the newest row on or before the day
                          that has a volume above zero, in the name's own file. A file's name is the key with
                          anything but letters, digits, "@" and "-" turned to "_"
  whose bars              price_pieces.csv: an "earlier" piece gives the bars up to its last day, from the folder of
                          earlier files; where it names no day, the first file's bars win from its first bar on. A
                          "first" piece gives the bars inside its days. series_rulings.csv: a series ruled to "end"
                          has no bar after its last day. A cut does not move a close
  stale                   more than 14 calendar days between the bar and the day: no market cap
  the cover count         dei:EntityCommonStockSharesOutstanding, in shares
  the balance sheet's     us-gaap:CommonStockSharesOutstanding, in shares ("the tag the website's engine reads"; the
                          words do not name it)
  what day a count is of  its `end`. A count whose `end` is after the day it was filed is not read. Of two rows of
                          one source with one `end`, the one filed later
  known by the day        filed on or before the day
  the newer of two        on each day a company files, the newest count of each source by `end`; of the two, the one
                          with the later `end`; the cover's on a tie
  200 days                the day less the count's `end`, at most 200
  zero                    a row of zero is not read
  rule C                  the counts are walked by filing day, one candidate a day (the newer of two). "More than 2
                          times, or less than half": the candidate over the last accepted count is above 2 or below
                          0.5. "A known split explains it": divided by the splits after the accepted count's day and
                          up to the candidate's filing day, it is back inside 0.5 to 2. "The other source agrees on
                          that day": the other source's newest count known that day is newer than the last accepted
                          one and within 0.5 to 2 of the candidate. "A shell company's": the last accepted count is
                          under 100,000. "The next filing repeats it": the next candidate is within 0.5 to 2 of the
                          pending one; "unless the other source contradicts it": the other source's newest count known
                          that day is newer than the last accepted one and outside 0.5 to 2 of the candidate. A
                          candidate back at the accepted level is accepted and the pending one dropped; any other
                          takes the pending one's place
  a split                 a step in (close as traded) over (split-adjusted close) from one bar to the next, held by
                          the ten bars each side; the factor is the ratio before over the ratio after, set to the
                          simplest fraction within 0.3% (a denominator up to 20). split_list_fixes.csv, `count_scaling`:
                          "none" takes the step out, a fraction puts its own factor in its place, and a row with no
                          step in the file adds one. A fix is matched to a step within 3 days
  scaled for a split      the count times every factor whose day is after the count's `end` and on or before the day
  more than one class     share_class_rulings.csv, by key. "add the classes up" (73): us-gaap:
                          WeightedAverageNumberOfSharesOutstandingBasic for a length of 80 to 100 days (the words say
                          "the quarter's average" and not which of the two averages), the newest `end` filed by the
                          day, at most 280 days old, scaled like a count. Rule C is not applied to it. Berkshire and
                          Visa: the newest row of the lab's table filed by the day, by the day it describes, at most
                          200 days old. "no market cap" (16): none. "not a class matter: not settled" (15): the
                          words name no rule for them, so the ordinary count
  the plausibility check  under $0.2 billion or over $20 trillion is no market cap; the figure is kept as unchecked

THE RULE OF THE COMPARISON, written and committed before any figure of the lab's was read. For a member month the two
AGREE when both have a market cap or both have none, and, where both have one, this side's is within 1e-6 of the lab's
(as a share of the lab's). Every other member month is one of five kinds, by `compare` below: the lab has one and this
side none; this side has one and the lab none; both and within 2%; both and 2% to 2 times apart; both and over 2 times
apart. The same rule is put to the unchecked figure. Beside it, where both sides have a close: the close and its day
are equal or not; and where both have a count: the scaled share count is within 1e-6 or not. The lab's side is the
universe table's `market_cap`, and the table `market_caps` as a feature is handed it; the two are also held to each
other. Counted by index, in every month and in the months of the test window (as-of days to 30 April 2024) apart. A
kind of difference is put down to a choice above only by moving that one choice to the lab's and counting again.

THE SAMPLE AND THE JUMPS, committed with this file and before either is drawn. The sample: 40 member months drawn with
random.Random(20261225) from the member months of both indexes that have a close in the lab's table, 20 from each
index, after sorting each index's rows by (as-of day, key). The jumps: for a key in one index and two months in a row
that both have a market cap in the lab's table, the unexplained jump is |ln(market cap now / market cap before) -
ln(close as traded now / close as traded before) - ln(this side's split factor between the two days)|; the 20 largest
across both indexes, at most two for one key, ties by index, key and day.
"""
from __future__ import annotations

import bisect
import math
import re
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from statistics import median

COVER = ("dei", "EntityCommonStockSharesOutstanding")
SHEET = ("us-gaap", "CommonStockSharesOutstanding")
AVERAGE = ("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic")

MAX_AGE, MAX_AGE_AVERAGE, STALE_DAYS = 200, 280, 14
LEVEL_LOW, LEVEL_HIGH, SHELL = 0.5, 2.0, 100_000
QUARTER = (80, 100)
PLAUSIBLE = (0.2e9, 20e12)
AGREE_WITHIN, NEAR = 1e-6, 1.02
SPLIT_WINDOW, SPLIT_SNAP, SPLIT_DENOMINATOR, FIX_DAYS = 10, 0.003, 20, 3

NONE_FILED = "no count filed by the day"
TOO_OLD = "the newest count is over 200 days old"
PENDING_TOO_OLD = "the newest count is pending and the last accepted one is over 200 days old"
AVERAGE_NONE_IN_AGE = "more than one class: no average in age that day"
CLASS_NONE = "more than one class: ruled no market cap"
NO_COMPANY = "no company number, or no facts file"
OUTSIDE = "outside 0.2 billion to 20 trillion dollars"
NO_CLOSE = "no close on the day"
STALE = "the price is over 14 days old"

NEWEST, LAST_ACCEPTED, BY_AVERAGE, BY_TABLE = "newest", "last accepted, newest pending", "the quarter's average", "the lab's table of its reports"


@dataclass(frozen=True)
class Count:
    filed: date
    end: date
    value: float
    source: str
    accn: str


@dataclass(frozen=True)
class Average:
    filed: date
    start: date
    end: date
    value: float
    accn: str


@dataclass(frozen=True)
class Chosen:
    count: Count | None = None
    how: str | None = None
    why: str | None = None


@dataclass(frozen=True)
class Result:
    shares: float | None
    unchecked: float | None
    market_cap: float | None
    why: str | None


# --- closes --------------------------------------------------------------------------------------------------------

def file_stem(key: str) -> str:
    return re.sub(r"[^A-Za-z0-9@\-]+", "_", key)


def traded(rows) -> list:
    """A file's rows (day, close, volume) as bars that traded: a close and a volume above zero."""
    return [(date.fromisoformat(day), float(close), float(volume)) for day, close, volume in rows
            if close is not None and volume is not None and volume > 0]


def own_bars(first: list, earlier: list, piece_rows: list, ends: date | None) -> list:
    """The name's own bars from its two files, by the rows of price_pieces.csv for its key and the day a series ruling
    ends it on."""
    earlier_rows = [row for row in piece_rows if row["piece"] == "earlier"]
    first_rows = [row for row in piece_rows if row["piece"] == "first"]
    bound = earlier_rows[0]["not_after"] if earlier_rows else None
    kept = []
    if earlier_rows:
        if bound is not None:
            kept += [bar for bar in earlier if bar[0] <= bound]
        else:
            starts = first[0][0] if first else None
            kept += [bar for bar in earlier if starts is None or bar[0] < starts]
    for bar in first:
        if bound is not None and bar[0] <= bound:
            continue
        if first_rows and not any((row["not_before"] is None or bar[0] >= row["not_before"]) and
                                  (row["not_after"] is None or bar[0] <= row["not_after"]) for row in first_rows):
            continue
        kept.append(bar)
    kept.sort(key=lambda bar: bar[0])
    return [bar for bar in kept if ends is None or bar[0] <= ends]


def close_on(bars: list, day: date):
    """(the bar's day, its close) for the newest bar on or before `day`, or None."""
    at = bisect.bisect_right([bar[0] for bar in bars], day)
    return (bars[at - 1][0], bars[at - 1][1]) if at else None


def stale(price_day: date, day: date) -> bool:
    return (day - price_day).days > STALE_DAYS


# --- splits --------------------------------------------------------------------------------------------------------

def _noise(adjusted: float) -> float:
    """How far rounding can move the ratio: the adjusted closes are kept to 2 places from a dollar up, 4 below."""
    return (0.0051 if adjusted >= 1 else 0.000051) / adjusted


def _simplest(value: float) -> float:
    for bottom in range(1, SPLIT_DENOMINATOR + 1):
        top = round(value * bottom)
        if top > 0 and abs(value / (top / bottom) - 1) <= SPLIT_SNAP:
            return float(Fraction(top, bottom))
    return round(value, 6)


def splits_in(raw: list, adjusted: list) -> list:
    """[(first day on the new basis, the factor a share count before it is multiplied by)] from two lists of
    (day, close): as traded, and adjusted for splits."""
    other = dict(adjusted)
    points = [(day, close, other[day]) for day, close in raw if other.get(day) and close and close > 0 and other[day] > 0]
    ratios = [close / adj for _, close, adj in points]
    found, since = [], 0
    for at in range(1, len(points)):
        step = math.log(ratios[at - 1] / ratios[at])
        if abs(step) <= 2.5 * (_noise(points[at][2]) + _noise(points[at - 1][2])) + 0.004:
            continue
        before = median(ratios[max(since, at - SPLIT_WINDOW):at])
        after = median(ratios[at:at + SPLIT_WINDOW])
        if abs(math.log(before / after)) <= 0.004:
            continue
        found.append((points[at][0], _simplest(before / after)))
        since = at
    return found


def share_splits(listed: list, fixes: list) -> list:
    """What scales a share count: the steps found in the price file, after the rows of split_list_fixes.csv for the
    key (each a dict with `day` and `count_scaling`)."""
    kept = list(listed)
    for fix in fixes:
        near = [event for event in kept if abs((event[0] - fix["day"]).days) <= FIX_DAYS]
        kept = [event for event in kept if event not in near]
        scaling = fix["count_scaling"].strip()
        if scaling != "none":
            kept.append((fix["day"], float(Fraction(scaling))))
    return sorted(kept)


def factor(splits: list, after: date, to: date) -> float:
    out = 1.0
    for day, by in splits:
        if after < day <= to:
            out *= by
    return out


# --- the ordinary count --------------------------------------------------------------------------------------------

def _readable(rows: list) -> list:
    return [row for row in rows if row.value > 0 and row.end <= row.filed]


def _newest(rows: list, day: date):
    known = [row for row in rows if row.filed <= day]
    return max(known, key=lambda row: (row.end, row.filed)) if known else None


def _newer(cover, sheet):
    if cover is None or sheet is None:
        return cover or sheet
    return sheet if sheet.end > cover.end else cover


def _level(new: float, old: float) -> bool:
    return LEVEL_LOW <= new / old <= LEVEL_HIGH


def _walk(cover: list, sheet: list, splits: list) -> list:
    """[(filing day, accepted count, pending count or None)], a row for each day the candidate changed."""
    cover, sheet = _readable(cover), _readable(sheet)
    accepted = pending = last = None
    out = []
    for day in sorted({row.filed for row in cover + sheet}):
        newest_cover, newest_sheet = _newest(cover, day), _newest(sheet, day)
        candidate = _newer(newest_cover, newest_sheet)
        if candidate is None or candidate == last:
            continue
        last = candidate
        other = newest_sheet if candidate.source == "cover" else newest_cover
        if accepted is None:
            accepted, pending = candidate, None
        else:
            says = other is not None and other.end > accepted.end
            ratio = candidate.value / accepted.value
            by_split = factor(splits, after=accepted.end, to=candidate.filed)
            if LEVEL_LOW <= ratio <= LEVEL_HIGH or (by_split != 1.0 and LEVEL_LOW <= ratio / by_split <= LEVEL_HIGH):
                accepted, pending = candidate, None
            elif says and _level(other.value, candidate.value):
                accepted, pending = candidate, None
            elif accepted.value < SHELL:
                accepted, pending = candidate, None
            elif pending is not None and _level(candidate.value, pending.value) and not says:
                accepted, pending = candidate, None
            else:
                pending = candidate
        out.append((day, accepted, pending))
    return out


def ordinary(cover: list, sheet: list, splits: list, day: date) -> Chosen:
    """The ordinary count on `day`: the newer of two, no more than 200 days old, with rule C."""
    return ordinary_from(_walk(cover, sheet, splits), day)


def ordinary_from(walked: list, day: date) -> Chosen:
    at = bisect.bisect_right([row[0] for row in walked], day)
    if not at:
        return Chosen(why=NONE_FILED)
    _, accepted, pending = walked[at - 1]
    in_age = (day - accepted.end).days <= MAX_AGE
    if pending is None:
        return Chosen(count=accepted, how=NEWEST) if in_age else Chosen(why=TOO_OLD)
    return Chosen(count=accepted, how=LAST_ACCEPTED) if in_age else Chosen(why=PENDING_TOO_OLD)


# --- more than one class -------------------------------------------------------------------------------------------

def average(rows: list, splits: list, day: date) -> Chosen:
    """The quarter's average count on `day`: the newest quarter filed by the day, up to 280 days old."""
    known = [row for row in rows if row.filed <= day and row.value > 0 and row.end <= row.filed
             and QUARTER[0] <= (row.end - row.start).days + 1 <= QUARTER[1]]
    if not known:
        return Chosen(why=AVERAGE_NONE_IN_AGE)
    newest = max(known, key=lambda row: (row.end, row.filed))
    if (day - newest.end).days > MAX_AGE_AVERAGE:
        return Chosen(why=AVERAGE_NONE_IN_AGE)
    return Chosen(count=Count(filed=newest.filed, end=newest.end, value=newest.value, source="average", accn=newest.accn), how=BY_AVERAGE)


def dated_total(rows: list, day: date) -> Chosen:
    """Berkshire's and Visa's: the newest row of the lab's table of their reports filed by the day."""
    newest = _newest([row for row in rows if row.value > 0], day)
    if newest is None:
        return Chosen(why=NONE_FILED)
    if (day - newest.end).days > MAX_AGE:
        return Chosen(why=TOO_OLD)
    return Chosen(count=newest, how=BY_TABLE)


# --- the market cap ------------------------------------------------------------------------------------------------

def market_cap(chosen: Chosen, splits: list, close: float | None, price_day: date | None, day: date) -> Result:
    shares = chosen.count.value * factor(splits, after=chosen.count.end, to=day) if chosen.count is not None else None
    if close is None or price_day is None:
        return Result(shares, None, None, NO_CLOSE)
    if stale(price_day, day):
        return Result(shares, None, None, STALE)
    if shares is None:
        return Result(None, None, None, chosen.why)
    unchecked = shares * close
    if unchecked < PLAUSIBLE[0] or unchecked > PLAUSIBLE[1]:
        return Result(shares, unchecked, None, OUTSIDE)
    return Result(shares, unchecked, unchecked, None)


# --- the facts file ------------------------------------------------------------------------------------------------

def counts_in(facts: dict, where: tuple, source: str) -> list:
    rows = facts.get("facts", {}).get(where[0], {}).get(where[1], {}).get("units", {}).get("shares", [])
    return [Count(filed=date.fromisoformat(row["filed"]), end=date.fromisoformat(row["end"]), value=float(row["val"]),
                  source=source, accn=row["accn"]) for row in rows if row.get("filed") and row.get("end") and row.get("val") is not None]


def averages_in(facts: dict) -> list:
    rows = facts.get("facts", {}).get(AVERAGE[0], {}).get(AVERAGE[1], {}).get("units", {}).get("shares", [])
    return [Average(filed=date.fromisoformat(row["filed"]), start=date.fromisoformat(row["start"]), end=date.fromisoformat(row["end"]),
                    value=float(row["val"]), accn=row["accn"]) for row in rows
            if row.get("filed") and row.get("start") and row.get("end") and row.get("val") is not None]


# --- the rule of the comparison ------------------------------------------------------------------------------------

def compare(mine: float | None, labs: float | None) -> str:
    if mine is None and labs is None:
        return "agree: both none"
    if mine is None:
        return "the lab has one, this side none"
    if labs is None:
        return "this side has one, the lab none"
    if abs(mine - labs) <= AGREE_WITHIN * abs(labs):
        return "agree"
    apart = max(mine / labs, labs / mine)
    return "within 2%" if apart <= NEAR else "2% to 2 times" if apart <= LEVEL_HIGH else "over 2 times"
