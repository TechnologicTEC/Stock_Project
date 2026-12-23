"""
The lab's one door for a forward return (plan task 2.13).

Every forward return the lab hands out comes through `forward_return`. So the
two locks (research.lab.locks) are checked here, before any price is read, and
nothing gets round them by skipping the harness.

For a name that trades throughout, the number is Phase 0's
(research.lab0.returns.forward_return_td): the close at the entry day, or the
last close within `max_entry_gap_days` before it, to the close
`n_trading_days` trading days later; a name with no bar in the last
`gone_after_trading_days` trading days of the hold is gone and its return runs
to its last traded close (registry WS00-U4).

What is new here is that a name's bars are STRETCHES
(research.lab.series.own_stretches), not one frame:

- A return is measured inside one stretch. The bankruptcy-gap rule (the owner, 4
  Dec 2026; registry phase_1_decisions, bankruptcy_gaps): a name is gone at
  its last bar before a gap of more than 30 days, and the bars after the gap
  are never joined on. They price only an entry that comes after them.
- Two price files for one name (an earlier ticker, then today's) are crossed
  only where the join has been shown to be the same shares, and then by
  chaining RETURNS: each file's adjusted closes sit on their own base, so a
  price level must never be compared between two files.
- A join nobody has ruled on gives no return, with the reason. A missing
  return is counted; a guessed one would not be seen.

A name's stretches are read from its saved files by research.lab.prices.
`for_members` puts a month of index members through the door; `with_excess`
adds the excess over the equal-weighted index and over the sector. The check
against Phase 0's numbers on Phase 0's dates is
research/workstreams/phase-1/returns_match_phase0.py.
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from datetime import date, timedelta
from pathlib import Path

from research.lab import calendar, locks

HORIZONS = (21, 63, 126, 252)          # trading days: 1, 3, 6 and 12 months (PROGRAM.md Section 6.1)


def link_across(link: str, *, last_day: date, first_day: date, earlier_file_adjusted, earlier_raw, later_raw) -> float | None:
    """The total return from the close of `last_day` (the earlier piece's last
    own bar) to the close of `first_day` (the later piece's first), as a
    factor, for a join shown to be the same shares. None for any other join.

    "exact"             the two files hold the same bars on the days they
                        share, so the earlier file holds `first_day` too: the
                        move is read inside that one file, on one adjusted base
    "checked on price"  no shared day; the join was checked on price with
                        the owner's leave (Bemis): the raw close of the first day
                        over the raw close of the last
    "shown by a filing" no shared day; the company's own filing shows one
                        share became one share with nothing handed out, so
                        the raw close carries across the same way
    """
    if link == "exact":
        if first_day not in earlier_file_adjusted.index:
            raise ValueError(f"an exact join needs the earlier file to hold {first_day}; it does not")
        return float(earlier_file_adjusted[first_day]) / float(earlier_file_adjusted[last_day])
    if link in ("checked on price", "shown by a filing"):
        return float(later_raw[first_day]) / float(earlier_raw[last_day])
    return None


def for_members(members, load_name, trading_days: list[date], n_trading_days: int, *, purpose: str,
                registry: Path | None = None, freeze: str | None = None, no_return=frozenset()):
    """One row per row of `members`, each through `forward_return`.

    members    a table with the columns month, entry, universe, key (the lab's
               monthly membership table)
    load_name  load_name(key) -> the name's stretches ([] or None when it has
               no price file); called once for each key
    no_return  {(key, universe, month)} ruled to have no return
               (research/workstreams/phase-1/no_return_months.csv)

    Returns the columns month, entry, universe, key, return_pct, gone,
    last_trade, why. A locked entry day raises Locked for the whole call:
    nothing is handed out for part of a locked month. A hold below 1 raises
    ValueError before any name is loaded, a ruled name-month included."""
    import pandas as pd

    _refuse_a_hold_below_1(n_trading_days)
    names: dict[str, list] = {}
    rows = []
    for month, entry, universe, key in zip(members["month"], members["entry"], members["universe"], members["key"]):
        entry = entry.date() if hasattr(entry, "date") and not isinstance(entry, date) else entry
        if (key, universe, month) in no_return:
            locks.check_entry(entry, universe=universe, purpose=purpose, registry=registry, freeze=freeze)
            got = _nothing("ruled: no return for this name-month")
        else:
            if key not in names:
                names[key] = load_name(key) or []
            got = forward_return(names[key], entry, n_trading_days, trading_days, universe=universe, purpose=purpose,
                                 registry=registry, freeze=freeze)
        rows.append({"month": month, "entry": entry, "universe": universe, "key": key, **got})
    return pd.DataFrame(rows, columns=["month", "entry", "universe", "key", "return_pct", "gone", "last_trade", "why"])


def with_excess(frame, *, min_group: int = 5):
    """`frame` with two columns added, each measured inside one index and one
    month, never across them:

    excess_index   the return less the equal-weighted mean return of the
                   index's names that have a return that month
    excess_sector  the return less the mean return of the names in the same
                   sector, where at least `min_group` of them have a return
                   (Phase 0's rule for the sector-neutral figure,
                   CHANGELOG.md, 2 Dec 2026); empty otherwise

    `frame` needs the columns universe, month, return_pct and sector."""
    import pandas as pd

    out = frame.copy()
    value = pd.to_numeric(out["return_pct"], errors="coerce")
    out["excess_index"] = value - value.groupby([out["universe"], out["month"]]).transform("mean")
    placed = value.notna() & out["sector"].notna()
    sector = out["sector"].where(out["sector"].notna(), "(no sector)")
    grouped = value.where(placed).groupby([out["universe"], out["month"], sector])
    out["excess_sector"] = (value - grouped.transform("mean")).where(placed & (grouped.transform("count") >= min_group))
    return out


def _refuse_a_hold_below_1(n_trading_days: int) -> None:
    """The owner, 20 Dec 2026, his ruling 2e on report 01c: "the returns door refuses a hold below 1". A hold that ran back
    past a name's first bar was given the move to its LAST bar, years ahead of the entry day (finding 2.2)."""
    if n_trading_days < 1:
        raise ValueError(f"a hold of {n_trading_days} trading days: a forward return needs a hold of 1 or more. Nothing is handed out.")


def _nothing(why: str, *, gone: bool = False, last_trade: date | None = None) -> dict:
    return {"return_pct": None, "gone": gone, "last_trade": last_trade, "why": why}


def forward_return(name, entry_day: date, n_trading_days: int, trading_days: list[date], *,
                   universe: str, purpose: str, registry: Path | None = None, freeze: str | None = None,
                   max_entry_gap_days: int = 10, gone_after_trading_days: int = 5) -> dict:
    """{"return_pct", "gone", "last_trade", "why"} for one name from the close
    of `entry_day` to the close `n_trading_days` trading days later.

    name          the name's stretches in any order:
                  [{"closes": fully adjusted closes indexed by day (its own
                  bars only), "ends": as research.lab.series.own_stretches,
                  "link": the factor from `link_across` where it ends "joins
                  the next"}]. [] when there is no price series.
    trading_days  the market's own trading days, covering the hold
    universe, purpose, registry, freeze   for the locks, which are checked before any price is read

    Raises research.lab.locks.Locked when the locks refuse the entry day, and
    for "new_feature" when the hold crosses into the next split (the boundary
    rule, PROGRAM.md Section 6.3: the owner, 14 Dec 2026, his ruling 6.3 on report
    01a). Raises ValueError for a hold below 1 (the owner, 20 Dec 2026, his ruling
    2e on report 01c). None of these reads a price."""
    _refuse_a_hold_below_1(n_trading_days)
    locks.check_entry(entry_day, universe=universe, purpose=purpose, registry=registry, freeze=freeze)

    i = bisect_left(trading_days, entry_day)
    if i == len(trading_days) or trading_days[i] != entry_day:
        raise ValueError(f"{entry_day} is not a trading day")
    if purpose == "new_feature" and i + n_trading_days < len(trading_days):
        exit_day = trading_days[i + n_trading_days]
        crossed = calendar.crosses_into(calendar.label_of(entry_day), exit_day, trading_days,
                                        freeze=locks.freeze_for(purpose, freeze))
        if crossed:
            raise locks.Locked(f"the hold entered {entry_day}, {n_trading_days} trading days, ends {exit_day} and crosses into "
                               f"{crossed}. Under \"new_feature\" a return whose hold crosses into the next split is refused "
                               "(the boundary rule, PROGRAM.md Section 6.3). Nothing is handed out.")
    stretches = sorted(name, key=lambda stretch: stretch["closes"].index[0])
    if not stretches:
        return _nothing("no price series")

    def chain_last(k: int) -> date:
        """The last bar reached from stretch k through joins shown to be the same shares."""
        while stretches[k]["ends"] == "joins the next" and k + 1 < len(stretches):
            k += 1
        return stretches[k]["closes"].index[-1]

    if i + n_trading_days >= len(trading_days):
        return _nothing("the holding period is not finished", last_trade=stretches[-1]["closes"].index[-1])
    end = trading_days[i + n_trading_days]

    # The stretch that prices the entry: the latest one that has started.
    started = [k for k, stretch in enumerate(stretches) if stretch["closes"].index[0] <= entry_day]
    if not started:
        return _nothing("its first bar is after the entry day", last_trade=stretches[-1]["closes"].index[-1])
    k = started[-1]
    closes = stretches[k]["closes"]
    days = list(closes.index)
    at = bisect_right(days, entry_day)
    if days[at - 1] < entry_day - timedelta(days=max_entry_gap_days):
        last = chain_last(k)
        return _nothing(f"no close within {max_entry_gap_days} days of the entry day", gone=last < entry_day, last_trade=last)
    start = float(closes.iloc[at - 1])

    # Forward through any join that falls inside the hold and is shown to be the same shares.
    factor = 1.0
    while (stretches[k]["ends"] == "joins the next" and k + 1 < len(stretches)
           and stretches[k + 1]["closes"].index[0] <= end):
        link = stretches[k].get("link")
        if link is None:
            raise ValueError("a stretch that joins the next has no link factor")
        if not start:
            return _nothing("a close of zero", last_trade=chain_last(k))
        factor *= float(stretches[k]["closes"].iloc[-1]) / start * float(link)
        k += 1
        start = float(stretches[k]["closes"].iloc[0])
    closes = stretches[k]["closes"]
    days = list(closes.index)
    last_trade = chain_last(k)

    if days[-1] < end and stretches[k]["ends"] == "not ruled":
        return _nothing("the hold contains a join between two price files that is not ruled", last_trade=days[-1])
    if days[-1] < end and stretches[k]["ends"] == "no return across":
        return _nothing("the hold contains a join that is ruled to carry no return: "
                        + (stretches[k].get("why") or "it is not one share for one"), last_trade=days[-1])

    first = bisect_right(trading_days, entry_day)
    final_days = trading_days[first:bisect_right(trading_days, end)][-gone_after_trading_days:]
    gone = bool(final_days) and last_trade < final_days[0]
    exit_ = float(closes.iloc[bisect_right(days, end) - 1])
    if not start or not exit_:
        return {"return_pct": None, "gone": gone, "last_trade": last_trade, "why": "a close of zero"}
    return {"return_pct": (factor * exit_ / start - 1.0) * 100.0, "gone": gone, "last_trade": last_trade, "why": ""}


def stored_validation_return(bars, as_of: date, horizon_days: int, *, universe: str, registry: Path | None = None) -> float | None:
    """THE STORED VALIDATION'S OWN RETURN, for gate check P1-G1 and for nothing else: the price-only change,
    in percent, from the last close on or before `as_of` to the last close on or before `as_of` plus
    `horizon_days` CALENDAR days, read from the frame of stored bars the score was made from. It is the
    engine's own number (engine.screener_validation.forward_return_pct), not the lab's: no dividends, no
    delisting rule, no cut. Reproducing what the monthly job measured needs exactly that.

    THE LOCK IS ASKED FIRST, for the purpose "reproduce_stored" and no other: the stored S&P 400 window
    starts on 28 July 2021, and was let through before 1 September 2021 while the lock on 2016-2021 held. That
    lock lifted on 10 Dec 2026, with WS00-H2016's result recorded.

    None where the frame has no bar by either end. Nothing is fetched: with no bars there is no return."""
    locks.check_entry(as_of, universe=universe, purpose="reproduce_stored", registry=registry)
    if bars is None or len(bars) == 0:
        return None                                   # never handed to the engine empty: it would go and fetch
    from engine import screener_validation as validation

    return validation.forward_return_pct("", as_of, horizon_days, bars)
