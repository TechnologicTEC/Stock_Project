"""
Splits read off two price series: the raw close and the split-adjusted close.

Their ratio (raw / adjusted) is flat between splits and steps at each one. A
2-for-1 split makes every earlier adjusted price half the raw one, so the ratio
is 2 before the split and 1 from it on; the step, 2, is the split factor. A
1-for-10 reverse split steps from 0.1 to 1: factor 0.1.

Reading splits this way needs no second data source and no ticker matching: the
two series come from the same request with only the adjustment changed, so they
are the same company by construction, including for a past index member.

A share count dated D is put on the share basis of a later date T by
multiplying it by `factor_between(events, D, T)`.
"""
from __future__ import annotations

from datetime import date
from statistics import median

# A step smaller than this is rounding in the adjusted price, not a split.
TOLERANCE = 0.01
# Days either side used to read the level, so one noisy day cannot fake or bend a split.
WINDOW = 5


def split_events(raw_close, split_close, *, tolerance: float = TOLERANCE, window: int = WINDOW) -> list[tuple[date, float]]:
    """[(first day on the new share basis, split factor)], oldest first, from two
    close series indexed by date. Days missing from either series are skipped."""
    days = sorted(d for d in set(raw_close.index) & set(split_close.index)
                  if raw_close[d] == raw_close[d] and split_close[d] == split_close[d]
                  and raw_close[d] > 0 and split_close[d] > 0)
    ratio = [float(raw_close[d]) / float(split_close[d]) for d in days]
    events: list[tuple[date, float]] = []
    segment_start = 0
    for i in range(1, len(days)):
        if abs(ratio[i - 1] / ratio[i] - 1.0) <= tolerance:
            continue
        before = median(ratio[max(segment_start, i - window):i])
        after = median(ratio[i:i + window])
        step = before / after
        if abs(step - 1.0) > tolerance:
            events.append((days[i], step))
            segment_start = i
    return events


def factor_between(events: list[tuple[date, float]], after: date, upto: date) -> float:
    """Product of the factors of splits effective after `after` and on or before `upto`."""
    out = 1.0
    for day, factor in events:
        if after < day <= upto:
            out *= factor
    return out


def factor_after(events: list[tuple[date, float]], day: date) -> float:
    """Product of the factors of every split effective after `day`."""
    out = 1.0
    for when, factor in events:
        if when > day:
            out *= factor
    return out
