"""
The shared month-end calendar and the three time splits.

ONE calendar for both indexes (registry ws-00.yaml, phase_1_conventions). A
month is named by its entry day: "2016-01" is the observation entered at the
close of the first trading day of January 2016, on information as of the
trading day before. This is Phase 0's monthly grid (lab0.returns.month_starts)
with a name on each month.

The splits are PROGRAM.md Section 6.3, confirmed by the owner on 4 Dec 2026:

    discovery    2016-01 to 2021-10
    validation   2021-11 to 2024-05
    lockbox      2024-06 on, growing until the Phase 3 freeze
    live         from the freeze month on (there is no freeze yet)

The boundary rule (the owner, same day): a month counts in a split only if its whole
holding period ends before the next split starts. A return that starts in one
split and finishes in the next is dropped, not moved.

How "ends before the next split starts" is read here: the holding period's last
close is no later than the next split's first entry close. Then no part of the
return is earned inside any return the next split measures. A holding period
that ends exactly on that close still counts (October 2021 at 21 trading days
does, on the real calendar).
"""
from __future__ import annotations

import re
from bisect import bisect_left
from dataclasses import dataclass
from datetime import date

FIRST_MONTH = "2016-01"
DISCOVERY_TO = "2021-10"
VALIDATION_TO = "2024-05"
# The split that follows each split, and the month it starts in.
_NEXT = {"discovery": ("validation", "2021-11"), "validation": ("lockbox", "2024-06")}
_LABEL = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


@dataclass(frozen=True)
class Month:
    label: str      # "2016-01": the month of the entry day
    as_of: date     # the trading day before: what the feature may know
    entry: date     # the first trading day of the month: entered at its close


def label_of(day: date) -> str:
    return f"{day.year:04d}-{day.month:02d}"


def month_grid(trading_days: list[date], *, first: str = FIRST_MONTH) -> list[Month]:
    """Every month from `first` on whose entry day and the trading day before it
    are both in `trading_days`. The calendar must start before the first month
    wanted, or that month has no as-of day and is left out."""
    out = []
    for before, day in zip(trading_days, trading_days[1:]):
        if (day.year, day.month) != (before.year, before.month) and label_of(day) >= first:
            out.append(Month(label_of(day), before, day))
    return out


def split_of_month(label: str, *, freeze: str | None = None) -> str | None:
    """The split a month belongs to by its name alone, or None before 2016-01.
    `freeze` is the first live-forward month, once Phase 3 has frozen the
    shortlist. Whether a given holding period counts is `place`'s job."""
    for value in (label, freeze):
        if value is not None and not _LABEL.match(value):
            raise ValueError(f"{value!r} is not a month like '2016-01'")
    if label < FIRST_MONTH:
        return None
    if label <= DISCOVERY_TO:
        return "discovery"
    if label <= VALIDATION_TO:
        return "validation"
    if freeze is not None and label >= freeze:
        return "live"
    return "lockbox"


def place(month: Month, n_trading_days: int, trading_days: list[date], *, freeze: str | None = None) -> dict:
    """Where one observation counts: {"split", "exit", "dropped"}.

    split    the split it counts in, or None when it is dropped
    exit     the day whose close ends the holding period, or None if the
             calendar does not reach it
    dropped  None, or why: "not finished", "crosses into <split>", or
             "before the first month"
    """
    split = split_of_month(month.label, freeze=freeze)
    if split is None:
        return {"split": None, "exit": None, "dropped": "before the first month"}
    i = bisect_left(trading_days, month.entry)
    if i == len(trading_days) or trading_days[i] != month.entry:
        raise ValueError(f"{month.entry} is not a trading day")
    if i + n_trading_days >= len(trading_days):
        return {"split": None, "exit": None, "dropped": "not finished"}
    exit_day = trading_days[i + n_trading_days]

    crossed = crosses_into(month.label, exit_day, trading_days, freeze=freeze)
    if crossed:
        return {"split": None, "exit": exit_day, "dropped": f"crosses into {crossed}"}
    return {"split": split, "exit": exit_day, "dropped": None}


def crosses_into(label: str, exit_day: date, trading_days: list[date], *, freeze: str | None = None) -> str | None:
    """The split a hold entered in the month `label` and ending at the close of `exit_day` crosses into, or None where
    it ends no later than the next split's first entry close (the boundary rule). Used by `place` and by the returns
    door (research.lab.returns.forward_return, for "new_feature": the owner, 14 Dec 2026, his ruling 6.3 on report 01a)."""
    split = split_of_month(label, freeze=freeze)
    following = _NEXT.get(split) or (("live", freeze) if split == "lockbox" and freeze else None)
    if following:
        name, starts = following
        first_entry = _first_trading_day_of(starts, trading_days)
        if first_entry is not None and exit_day > first_entry:
            return name
    return None


def covered(trading_days: list[date], *, last_price_day: date) -> list[date]:
    """The market's trading days up to the end of the last COMPLETE month the
    price files cover (the owner, 4 Dec 2026). `last_price_day` is the latest day
    any price file has a bar for, read from the files
    (research.lab.prices.last_price_day), never a fixed date.

    A month is complete when the price files reach its last trading day. Which
    day that was is known only from the market's own days: a trading day is a
    month's last when the next trading day falls in another month. So a month
    with no later trading day in `trading_days` does not count yet.

    Why it matters: a hold is "finished" when the calendar reaches its last
    day. A calendar that runs past the price files calls a hold finished whose
    last days have no price."""
    days = sorted(trading_days)
    month_ends = [day for day, after in zip(days, days[1:]) if (after.year, after.month) != (day.year, day.month)]
    complete = [day for day in month_ends if day <= last_price_day]
    if not complete:
        raise ValueError(f"the price files run to {last_price_day} and cover no complete month of the calendar "
                         f"({days[0]} to {days[-1]})" if days else "the calendar is empty: no complete month")
    return [day for day in days if day <= complete[-1]]


def split_table(trading_days: list[date], horizons=(21, 63, 126, 252), *, freeze: str | None = None) -> dict:
    """Months that count, per split and per holding period, and how many were
    dropped and why: {"discovery": {21: n, ...}, ..., "dropped": {21: {why: n}}}."""
    names = ["discovery", "validation", "lockbox"] + (["live"] if freeze else [])
    table: dict = {name: {h: 0 for h in horizons} for name in names}
    table["dropped"] = {h: {} for h in horizons}
    for month in month_grid(trading_days):
        for h in horizons:
            got = place(month, h, trading_days, freeze=freeze)
            if got["split"]:
                table[got["split"]][h] += 1
            else:
                table["dropped"][h][got["dropped"]] = table["dropped"][h].get(got["dropped"], 0) + 1
    return table


def _first_trading_day_of(label: str, trading_days: list[date]) -> date | None:
    """The first trading day of the month `label`, or None if the calendar does
    not reach that month."""
    i = bisect_left(trading_days, date(int(label[:4]), int(label[5:]), 1))
    if i == len(trading_days) or label_of(trading_days[i]) != label:
        return None
    return trading_days[i]
