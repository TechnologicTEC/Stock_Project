"""
The loader (plan task 2.14, first half): for one name in one month, what the
engine's own scoring code is handed.

  filings   the company the key was that month, and an earlier company's
            filings where a change of number is ruled "carried on"
            (research.lab.company_numbers.filings_for, facts_together), read
            by the engine's own extraction
  prices    the name's own split-adjusted closes, through the price-series
            door (research.lab.prices.stretches_for with adjusted="split"),
            and only the bars SINCE ITS LAST CUT
  splits    what scales a share count (research.lab.prices.share_splits),
            for the market-cap correction
  profile   its sector, raw industry and company name

TWO RULES THAT ARE IN THE CODE, NOT ONLY ON PAPER

1. NOTHING DATED AFTER THE AS-OF DAY IS HANDED OVER: no bar, no filing, no
   split. The engine's own functions already read only what was public on the
   day; the loader cuts it off as well, so a feature written later cannot
   reach forward by reading what it was handed. `check_nothing_after` is the
   check, and every source runs it on what it hands over.

2. NO PRICE CHANGE IS READ ACROSS A CUT (the owner, 7 Dec 2026: "A cut is a day
   ruled no return across, or a join that is not one share for one"). The
   engine's momentum is a price change over a year. So the engine is handed
   only the SEGMENT that holds the name's latest own bar on or before the
   day: that stretch, and the stretches before it joined to it as the same
   shares. Bars before a "gone" end (a gap of more than 30 days, or another
   company's bars under the key) and before a join nobody has ruled are not
   handed over either. With under a year of bars the engine falls back to its
   six-month figure. What that costs was counted first
   (results/momentum_across_cuts_count.json): 43 member months of 2016 to
   August 2021 lose twelve-month momentum, 67 with Arconic's and Howmet's.

Inside a segment two price files are put on one base by the LINK a return
crosses the join with (research.lab.returns.link_across). A level is never
compared between two files.

THE SOURCES. `Lab` reads the lab's own files and is what the one-time
2016-2021 test and every later measurement use. `Phase0` hands over Phase 0's
own inputs, so that the wrapped factors can be checked point for point
against Phase 0's saved panels (the owner, 7 Dec 2026), plain or with the three
corrections recorded under WS00-H2016. `Platform` hands over what the monthly
validation job gets, for gate check P1-G1.

PHASE 0's IDENTITY RULE (a series is a company's own only on days SEC's dated
lists carry its number) is not applied here as a rule. It was counted first,
as the plan said (results/identity_rule_count.json: 30 keys flagged), and
the owner ruled name by name on the night of 7 Dec 2026: the cuts are rows of
series_rulings.csv and price_pieces.csv, which the price door reads (registry
ws-00.yaml, WS00-H2016, identity_cuts).

Nothing here computes a return or a score.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

import pandas as pd

from research.lab import company_numbers as numbers
from research.lab import prices

EMPTY_COLUMNS = ["open", "high", "low", "close", "volume"]        # the engine's own empty frame


class HandedOverLate(ValueError):
    """Something dated after the as-of day was about to be handed to the scoring code."""


@dataclass(frozen=True)
class Handed:
    """One name in one month, as the engine's scoring code is handed it. Nothing in it is dated after `as_of`."""
    key: str
    ticker: str
    as_of: date
    cik: str | None                 # the company the key was that month; None where the lab has no number
    pit: dict                       # the engine's first-filed series ({} = no filings at all)
    prices: pd.DataFrame            # indexed by day, with a "close" column: the closes the engine reads
    raw_close: float | None         # the close as traded on the newest bar handed over
    splits: tuple                   # ((first day on the new share basis, factor), ...): what scales a share count
    profile: tuple | None           # (sector bucket, raw industry, company name)
    notes: dict = field(default_factory=dict)


def upto(closes, as_of: date):
    """The rows of a series or frame indexed by day that are dated on or before `as_of`. A copy."""
    if closes is None or len(closes) == 0:
        return closes
    keep = [day <= as_of for day in closes.index]
    return closes[keep].copy()


def filed_by(pit: dict, as_of: date) -> dict:
    """The engine's filing series with every fact filed after `as_of` left out. Every series keeps its
    place, empty if need be: the engine tells a company with no filings at all ({}: it is not scored)
    from one with nothing filed yet (it is scored on what there is)."""
    limit = as_of.isoformat()
    return {metric: [fact for fact in facts if fact["filed"] <= limit] for metric, facts in (pit or {}).items()}


def segment_closes(stretches: list[dict], as_of: date) -> tuple[pd.Series, dict]:
    """(closes, how): the closes the engine may read on `as_of`, from a name's stretches
    (research.lab.prices.stretches_for). They are the bars, dated on or before the day, of the SEGMENT
    that holds the name's latest own bar by then: that stretch and the stretches before it that end
    "joins the next". Joined stretches are put on the base of the last of them by the link of each join.

    how: {"cut_before": how the stretch before the segment ends (None for a name's first bars),
          "stretches_joined": how many stretches the segment is made of}.
    An empty series where the name has no bar by the day."""
    ordered = sorted(stretches, key=lambda stretch: stretch["closes"].index[0])
    started = [k for k, stretch in enumerate(ordered) if stretch["closes"].index[0] <= as_of]
    if not started:
        return pd.Series(dtype="float64"), {"cut_before": None, "stretches_joined": 0}
    last = first = started[-1]
    while first > 0 and ordered[first - 1]["ends"] == "joins the next":
        first -= 1
    parts = [ordered[last]["closes"].astype(float)]
    multiplier = 1.0
    for k in range(last - 1, first - 1, -1):
        link = ordered[k].get("link")
        if link is None:
            raise ValueError("a stretch that joins the next has no link factor")
        earlier, later = ordered[k]["closes"].astype(float), ordered[k + 1]["closes"].astype(float)
        # the earlier file's base, moved so that its last close times the link is the later file's first
        multiplier *= float(later.iloc[0]) / (float(earlier.iloc[-1]) * float(link))
        parts.insert(0, earlier * multiplier)
    closes = upto(pd.concat(parts), as_of)
    return closes, {"cut_before": ordered[first - 1]["ends"] if first > 0 else None, "stretches_joined": last - first + 1}


def hand_over(*, key: str, ticker: str, as_of: date, cik: str | None, pit: dict, closes, raw, splits, profile,
              notes: dict | None = None) -> Handed:
    """One name in one month, cut off at `as_of` in every part.

    closes   the closes the engine reads: a series indexed by day, or a frame with a "close" column
    raw      {day: the close as traded} (or a series): only the newest handed bar's day is read from it
    splits   [(first day on the new share basis, factor)]"""
    if isinstance(closes, pd.DataFrame):
        frame = upto(closes, as_of) if len(closes) else closes
    elif closes is None or len(closes) == 0:
        frame = pd.DataFrame(columns=EMPTY_COLUMNS)
    else:
        frame = pd.DataFrame({"close": upto(closes, as_of)})
    if frame is None or frame.empty:
        frame = pd.DataFrame(columns=EMPTY_COLUMNS)
    raw_close = None
    if len(frame):
        day = frame.index[-1]
        if raw is not None and day in raw:
            value = raw[day]
            raw_close = float(value) if value is not None and value == value else None
    handed = Handed(key=key, ticker=ticker, as_of=as_of, cik=cik, pit=filed_by(pit, as_of), prices=frame, raw_close=raw_close,
                    splits=tuple((day, float(factor)) for day, factor in splits if day <= as_of), profile=profile, notes=dict(notes or {}))
    check_nothing_after(handed)
    return handed


def check_nothing_after(handed: Handed) -> None:
    """Raise HandedOverLate if any bar, filing or split in `handed` is dated after its as-of day."""
    as_of = handed.as_of
    if len(handed.prices) and max(handed.prices.index) > as_of:
        raise HandedOverLate(f"{handed.key}: a bar dated {max(handed.prices.index)} was handed over for {as_of}")
    limit = as_of.isoformat()
    for metric, facts in (handed.pit or {}).items():
        late = [fact["filed"] for fact in facts if fact["filed"] > limit]
        if late:
            raise HandedOverLate(f"{handed.key}: a filing of {min(late)} ({metric}) was handed over for {as_of}")
    late = [day for day, _ in handed.splits if day > as_of]
    if late:
        raise HandedOverLate(f"{handed.key}: a split of {min(late)} was handed over for {as_of}")


def _pit_of(parts: tuple, facts_of) -> dict:
    """The engine's first-filed series in dollars from several companies' filings (filings_for's answer)."""
    from engine.data_sources import edgar_fundamentals

    read = [(facts_of(cik), last) for cik, last in parts]
    read = [(facts, last) for facts, last in read if facts is not None]
    if not read:
        return {}
    return edgar_fundamentals._to_usd(edgar_fundamentals.pit_series_from_facts(numbers.facts_together(read)))


class Lab:
    """The lab's own files (research.lab.prices.Files), the corrected company numbers and the rulings on
    the split lists. What the one-time 2016-2021 test and every later measurement are scored from.

    today, earlier, carried   the company-number lists (research.lab.company_numbers)
    facts_of(cik)             a company's SEC facts, or None where the lab holds no facts file
    profile_of(key, cik)      (sector bucket, raw industry, company name), or None
    ticker_of(key)            the symbol to show; the key itself by default"""

    def __init__(self, files: prices.Files, *, today: dict, earlier: dict, carried: set, facts_of, profile_of, ticker_of=None):
        self.files, self.today, self.earlier, self.carried = files, today, earlier, carried
        self.facts_of, self.profile_of, self.ticker_of = facts_of, profile_of, ticker_of or (lambda key: key)
        self._stretches: dict[str, list] = {}
        self._raw: dict[str, dict] = {}
        self._splits: dict[str, list] = {}
        self._pit: dict[tuple, dict] = {}

    def name(self, key: str, as_of: date, entry: date) -> Handed:
        if key not in self._stretches:
            self._stretches[key] = prices.stretches_for(key, self.files, adjusted="split")
            self._raw[key] = {day: close for day, close, _ in prices.own_bars(key, self.files)}
            self._splits[key] = prices.share_splits(key, self.files) if self._stretches[key] else []
        closes, how = segment_closes(self._stretches[key], as_of)
        parts = tuple(numbers.filings_for(key, as_of, entry, self.today, self.earlier, self.carried))
        if parts not in self._pit:
            self._pit[parts] = _pit_of(parts, self.facts_of)
        cik = parts[0][0] if parts else None
        return hand_over(key=key, ticker=self.ticker_of(key), as_of=as_of, cik=cik, pit=self._pit[parts], closes=closes,
                         raw=self._raw[key], splits=self._splits[key], profile=self.profile_of(key, cik),
                         notes={**how, "filings_of": [number for number, _ in parts]})


class Phase0:
    """PHASE 0'S OWN INPUTS, for the point-for-point check against its saved panels (the owner, 7 Dec 2026:
    "Step 2's point-for-point check runs on Phase 0's own inputs (its split lists and fixes)... The
    corrected inputs are a second, named run").

    corrected=False   the company number Phase 0 held, all of its filings; Phase 0's own split list as it
                      stands. With the registered correction this must give the saved panel's rows.
    corrected=True    the corrected company numbers with the filings carried on where ruled, and the
                      split-list fix on Phase 0's own list (which begins in November 2020). With the
                      fixed split scaling these are the three corrections recorded under WS00-H2016.

    bars_of(key)            the frame of bars Phase 0 scored the name on (a "close" column)
    raw_and_split_of(key)   (closes as traded, split-adjusted closes) from Phase 0's own pull, or None
    fixes                   research.lab.split_lists.read_fixes of the table of fixes"""

    def __init__(self, *, corrected: bool, today: dict, earlier: dict, carried: set, fixes: dict, facts_of, bars_of,
                 raw_and_split_of, profile_of, ticker_of=None):
        self.corrected, self.today, self.earlier, self.carried, self.fixes = corrected, today, earlier, carried, fixes
        self.facts_of, self.bars_of, self.raw_and_split_of = facts_of, bars_of, raw_and_split_of
        self.profile_of, self.ticker_of = profile_of, ticker_of or (lambda key: key)
        self._name: dict[str, tuple] = {}
        self._pit: dict[tuple, dict] = {}

    def name(self, key: str, as_of: date, entry: date) -> Handed:
        from research.lab import split_lists
        from research.lab0 import splits

        if key not in self._name:
            both = self.raw_and_split_of(key)
            events = splits.split_events(*both) if both else []
            if self.corrected and both:
                events = split_lists.for_share_counts(events, self.fixes.get(key, []), list_begins=min(both[0].index))
            self._name[key] = (self.bars_of(key), both[0] if both else None, events)
        bars, raw, events = self._name[key]
        held = self.today.get(key)
        if self.corrected and held is not None:
            parts = tuple(numbers.filings_for(key, as_of, entry, self.today, self.earlier, self.carried)) or ((held, None),)
        else:
            parts = ((held, None),) if held is not None else ()
        if parts not in self._pit:
            self._pit[parts] = _pit_of(parts, self.facts_of)
        cik = parts[0][0] if parts else None
        return hand_over(key=key, ticker=self.ticker_of(key), as_of=as_of, cik=cik, pit=self._pit[parts], closes=bars, raw=raw,
                         splits=events, profile=self.profile_of(key, cik), notes={"filings_of": [number for number, _ in parts]})


# --- what the monthly validation job gets (gate check P1-G1) ------------------------------------------

# The owner, 8 Dec 2026: "Q and SKYD: no trim, test only. The test fails if the inputs ever hold a bar before 3
# November 2025 (Q) or 7 August 2025 (SKYD)." Those are the first days production stores for the two
# (results/prod_bars_read.json) and Alpaca had nothing older when the job asked. Gate 2b's inputs begin on
# the same days (results/p1g1_inputs_both_ways.json). An earlier bar would mean the inputs are no longer
# the ones the stored validation was reproduced on: that stops the run, it is not cut out.
NO_BAR_BEFORE = {"Q": date(2025, 11, 3), "SKYD": date(2025, 8, 7)}


class InputsChanged(RuntimeError):
    """The stored inputs of the reproduction are not the ones it was registered on."""


def stored_bars(ticker: str, lo: date, hi: date) -> pd.DataFrame:
    """The bars the store holds for a ticker in [lo, hi] under the source "alpaca", laid out as the
    engine's own get_history_df lays them out (indexed by day; open, high, low, close, volume).

    A PURE READ OF THE STORE (engine.cache.get_price_history). It never calls ensure_cached or
    get_history_df, which fetch the days the store lacks (research/RULES.md, added 7 Dec 2026)."""
    from engine import cache

    rows = cache.get_price_history(ticker, "alpaca", lo, hi)
    if not rows:
        return pd.DataFrame(columns=EMPTY_COLUMNS)
    return pd.DataFrame(rows).set_index("date").sort_index()


class Platform:
    """WHAT THE MONTHLY VALIDATION JOB GETS, for gate check P1-G1 and for nothing else (the owner, 8 Dec 2026:
    "The third source hands over Gate 2b's inputs as they are: that is what the job's own fetch gets by
    today's ticker. The identity cut belongs to the corrected runs, not to this reproduction.").

    For a ticker of today's index list: the bars stored under it, EXACTLY AS STORED. No identity cut, no
    price-series door, no ruling, no piece, no trim: another company's bars under the ticker (WestRock's
    under SW) and a padded stretch (EXE) are handed over, because the job scores them. The filings are
    those of the company SEC lists under the ticker today, all of them; the sector profile is the
    platform's. Nothing is handed over for a market-cap correction: the job has none.

    bars_of(ticker)      the ticker's stored bars over the job's span (stored_bars), read once a ticker
    cik_of               {ticker: SEC company number} from SEC's ticker list as saved
    facts_of(cik)        the company's SEC facts, or None where there is no facts file
    profile_of(ticker)   (sector bucket, raw industry, company name), or None

    `name` cuts everything off at the as-of day, as every source does. `bars` gives the whole stored
    frame of a ticker, which the job's price-only return reads (research.lab.returns
    .stored_validation_return: the lock is asked there)."""

    def __init__(self, *, bars_of, cik_of: dict, facts_of, profile_of):
        self.bars_of, self.cik_of, self.facts_of, self.profile_of = bars_of, cik_of, facts_of, profile_of
        self._bars: dict[str, pd.DataFrame] = {}
        self._pit: dict[str | None, dict] = {}

    def bars(self, ticker: str) -> pd.DataFrame:
        """The whole stored frame of a ticker. InputsChanged if it holds a bar of Q or SKYD from before
        the day their stored bars begin."""
        if ticker not in self._bars:
            frame = self.bars_of(ticker)
            if frame is None:
                frame = pd.DataFrame(columns=EMPTY_COLUMNS)
            floor = NO_BAR_BEFORE.get(ticker)
            if floor is not None and len(frame) and min(frame.index) < floor:
                raise InputsChanged(
                    f"{ticker}: the stored inputs hold a bar dated {min(frame.index)}, before {floor}, the first day production "
                    "stores for it and the first day of the inputs the stored validation was reproduced on. The inputs have "
                    "changed. Nothing is trimmed and nothing is scored: bring it to the owner.")
            self._bars[ticker] = frame
        return self._bars[ticker]

    def name(self, key: str, as_of: date, entry: date) -> Handed:
        bars = self.bars(key)
        cik = self.cik_of.get(key)
        if cik not in self._pit:
            self._pit[cik] = _pit_of(((cik, None),), self.facts_of) if cik else {}
        return hand_over(key=key, ticker=key, as_of=as_of, cik=cik, pit=self._pit[cik], closes=bars, raw=None, splits=[],
                         profile=self.profile_of(key), notes={"bars": "as stored: no cut, no door, no trim"})
