"""
Does the share count follow a factor in a split list? (registry phase-1.yaml,
P1-C2; the owner, 7 Dec 2026.)

Why. The lab reads a split from the price series: the close as traded against
the split-adjusted close (research.lab.prices.own_splits). Two events found by
looking on 5 Dec 2026 are in the lists and are not splits of the company's
shares (Community Health, 0.25 on 2 May 2016; Arconic, 0.25 on 1 April 2020):
the share count is the same before and after. Phase 0's market-cap correction
reads the same kind of list.

What is here: the rules that SORT an event from share counts alone, fixed in
the registry before any count was read. They decide nothing about what an
event is. That is read in the company's own filings afterwards.

  BEFORE   the count describing the latest day before the event, among the
           counts FILED before it (so it cannot already be restated for it)
  AFTER    the count describing the earliest day on or after the event
  each no more than 200 days from the event; any OTHER listed event between
  the two counts divided out of the ratio

  TOO CLOSE        the factor is strictly between 0.8 and 1.25: a quarter's
                   buy-backs or issues can be as large as the factor
  NO COUNTS        BEFORE or AFTER is missing
  FOLLOWS          AFTER / BEFORE is within 20% of the factor and nearer the
                   factor than 1 on a ratio scale
  DOES NOT FOLLOW  it is within 20% of 1 and not nearer the factor
  NEITHER          anything else

The 200 days, the 20% and the band are figures the owner accepted on 7 Dec 2026.

THE OPPOSITE FAULT (his addition): a share count that jumps by a split-like
ratio (2, 3, 4, 5, 10 or their inverses) with no listed event within 200
days. How "split-like" is read is the lead's (within 10%; every jump within
20% is kept with its band so the list can be read at another figure).

No price is read here and no return. Share counts and the days of listed
events only.
"""
from __future__ import annotations

import math
from datetime import date, timedelta

MAX_DAYS = 200
WITHIN = 0.20
TOO_CLOSE_BAND = (0.8, 1.25)                  # strictly between: the two edges themselves are judged

FOLLOWS = "follows"
DOES_NOT_FOLLOW = "does not follow"
NEITHER = "neither"
TOO_CLOSE = "too close: the factor is between 0.8 and 1.25"
NO_COUNTS = "no counts"
DISAGREE = "the sources disagree"

HIS_RATIOS = (2.0, 3.0, 4.0, 5.0, 10.0)
SPLIT_LIKE = HIS_RATIOS + tuple(1.0 / ratio for ratio in HIS_RATIOS)
BANDS = ((0.05, "within 5%"), (0.10, "5 to 10%"), (0.20, "10 to 20%"))
SPLIT_LIKE_WITHIN = 0.10                      # the lead's figure for the list put to the owner
_ROUNDING = 1e-9


MOMENTUM_ALONE = "remove for momentum alone"
PRICE_SERIES = ("as is", "spin-off factor", "remove", MOMENTUM_ALONE, "no return across", "gone")       # or "split <ratio>[ and spin-off factor]"


def _ratio(text: str) -> float:
    top, _, bottom = text.partition("/")
    return float(top) / float(bottom) if bottom else float(top)


def read_fixes(path) -> dict[str, list[dict]]:
    """{key: [{"day", "count_scaling", "price_series", "list_factor", "why"}]} from the table of fixes
    (research/workstreams/phase-1/split_list_fixes.csv; the owner's ruling of 7 Dec 2026, every row resting on
    a row of split_list_rulings.csv, which cites the filing).

    list_factor     the factor the price files carry on the day, to four places, or None for a split the
                    files lack. The price door checks the series against it (for_price_series).
    count_scaling   None: the listed factor is not a split of the company's shares and scales no share
                    count. A number ("1/3", "2"): the count scales by this, the split's own ratio from
                    the filing, in the place of the listed factor, or where the list holds nothing.
    price_series    what is done to the adjusted closes before the day; read by the price door.
    Anything this reader does not know is an error."""
    import csv

    out: dict[str, list[dict]] = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            text = row["count_scaling"].strip()
            try:
                scaling = None if text == "none" else _ratio(text)
            except (ValueError, ZeroDivisionError):
                raise ValueError(f"{row['key']} {row['day']}: the count scaling {text!r} is not 'none' or a ratio") from None
            series = row["price_series"].strip()
            if series not in PRICE_SERIES and not series.startswith("split "):
                raise ValueError(f"{row['key']} {row['day']}: the price-series fix {series!r} is not one this reader knows")
            listed = row["list_factor"].strip()
            out.setdefault(row["key"], []).append({"day": date.fromisoformat(row["day"]), "count_scaling": scaling,
                                                   "price_series": series, "list_factor": float(listed) if listed else None,
                                                   "why": row["why"]})
    return out


def spin_off_factor(parent_close: float, handed_out: list[tuple[float, float]]) -> float:
    """What the closes before a spin-off's day are multiplied by, the engine's own rule
    (engine.spinoffs.factor) for one or more companies handed out on one day:

        parent's close / (parent's close + the sum of rate x new company's close)

    handed_out   [(rate, the new company's close on the day)], the rate in new shares for ONE share of
                 the parent. THE RATE AND THE PARENT'S CLOSE MUST BE ON ONE SHARE BASIS (the owner, 7 Dec
                 2026): where a reverse split took effect with the distribution, either the filing's
                 rate per old share with the close per old share, or the rate per new share with the
                 close as traded on the day. Both give the same factor.
    Closes as traded, on the day itself."""
    if not handed_out or parent_close <= 0 or any(rate <= 0 or close <= 0 for rate, close in handed_out):
        raise ValueError("a spin-off factor needs a parent's close, and a rate and a close for each company handed out, all above zero")
    return parent_close / (parent_close + sum(rate * close for rate, close in handed_out))


def for_share_counts(events: list[tuple[date, float]], fixes: list[dict], *, list_begins: date | None = None) -> list[tuple[date, float]]:
    """A key's listed events as they scale a SHARE COUNT, by the rulings: a factor ruled not a split of
    the company's shares is left out; one ruled a split at another ratio scales by that ratio; a split
    the list lacks is added. Oldest first. What is handed in is not changed.

    list_begins   for a list that starts later than the lab's (Phase 0's begin in November 2020): a
                  ruling dated before it has nothing there to act on and is passed over.
    A ruling that takes a factor out must find that event in the list on its day. If it does not, the
    list is not the one the ruling was made on, and that is an error, not a silence."""
    out = dict(events)
    for fix in fixes:
        day = fix["day"]
        if list_begins is not None and day < list_begins:
            continue
        if fix["count_scaling"] is None:
            if day not in out:
                raise ValueError(f"a ruling takes the factor of {day} out of a split list that holds no event on that day")
            del out[day]
        else:
            out[day] = fix["count_scaling"]
    return sorted(out.items())


LIST_FACTOR_WITHIN = 0.0001                   # the table of fixes gives a listed factor to four decimal places


def for_price_series(fixes: list[dict], listed: list[tuple[date, float]], spin_off_factors: dict[date, float]) -> list[dict]:
    """A key's rulings as they change its ADJUSTED CLOSES (the owner, 7 Dec 2026):
    [{"day", "multiplier", "no_return_across", "kind", "why"}], oldest first. Rows left "as is" are not in it.

    A listed factor f on day E means the price file holds every close before E divided by f. `multiplier`
    is what the closes BEFORE the day are multiplied by:
      "spin-off factor"            f (the listed factor out) x the engine's spin-off factor for the day
      "split S and spin-off factor"  f x 1 / S (the split's own share ratio in) x the engine's factor
      "split S"                    1 / S, and f too where the series holds a factor on the day
      "remove"                     f, and nothing put in
      "remove for momentum alone"  the same, for the split-adjusted closes only (the owner, 27 Dec 2026, ruling FF: shares paid that a
                                   reverse split of the same day cancels). The day in the fully adjusted closes is ruled in
                                   days_as_ruled.csv, which puts back all the file takes out: the price door applies this kind to
                                   the split-adjusted closes and holds the day to a row there
      "no return across"           1: no close changes; `no_return_across` says that the stretch before the
                                   day ends there and no return may cross it
      "gone"                       1: no close changes; the stretch before the day ends there as it ends at
                                   a bankruptcy gap, so a hold that contains the day runs to the last
                                   traded close before it (the owner, 8 Dec 2026: a failure where the new
                                   shares trade the next day, so the gap rule cannot see it)

    fixes              the key's rows of the table (read_fixes), each with its "list_factor"
    listed             the events the key's own price files carry (research.lab.prices.own_splits). The
                       factor taken out is the one MEASURED there, which the table gives to four places.
    spin_off_factors   {day: the engine's factor} for the key (the pull of the new companies' first closes)

    A ruling made on a listed factor must find it in the series on its day, at the table's figure; a split
    ruled MISSING must find none there. Anything else means the series is not the one the ruling was made
    on, and that is an error, not a silence. So is a spin-off with no factor for its day."""
    held = dict(listed)
    out = []
    for fix in sorted(fixes, key=lambda fix: fix["day"]):
        kind, day, said = fix["price_series"], fix["day"], fix.get("list_factor")
        if kind == "as is":
            continue
        found = held.get(day)
        if said is None and found is not None:
            raise ValueError(f"the ruling of {day} is on a split missing from the series, and the series holds a factor of {found:.4f} that day")
        if said is not None and (found is None or abs(found - said) > LIST_FACTOR_WITHIN):
            raise ValueError(f"the ruling of {day} was made on a listed factor of {said}; the series holds "
                             + ("no event that day" if found is None else f"{found:.4f}"))
        if kind in ("no return across", "gone"):
            out.append({"day": day, "multiplier": 1.0, "no_return_across": kind == "no return across", "kind": kind, "why": fix["why"]})
            continue
        multiplier = found if found is not None else 1.0
        split, _, rest = kind.partition(" and ")
        if split.startswith("split "):
            multiplier /= _ratio(split[len("split "):])
        elif split not in ("spin-off factor", "remove", MOMENTUM_ALONE) or rest:
            raise ValueError(f"the price-series fix {kind!r} of {day} is not one this door knows")
        if "spin-off factor" in (split, rest):
            if day not in spin_off_factors:
                raise ValueError(f"the ruling of {day} asks for the engine's spin-off factor, and there is none for that day")
            multiplier *= spin_off_factors[day]
        elif rest:
            raise ValueError(f"the price-series fix {kind!r} of {day} is not one this door knows")
        out.append({"day": day, "multiplier": multiplier, "no_return_across": False, "kind": kind, "why": fix["why"]})
    return out


def before_and_after(series: list[dict], day: date, *, max_days: int = MAX_DAYS, averages: bool = False):
    """(BEFORE, AFTER) for an event on `day` from one source's counts, [{"on", "filed", "value"}].
    Either is None where there is none within `max_days` of the day.

    averages   the series is a quarter's AVERAGES ({"days"} as research.lab.share_counts.average_series
               gives it): BEFORE is still an average whose quarter ended before the day and that was
               filed before it; AFTER is an average whose quarter BEGAN on or after the day, so that
               no part of it was counted before the event."""
    earlier = [count for count in series if count["on"] < day and count["filed"] < day]
    if averages:
        later = [count for count in series if count["on"] - timedelta(days=count["days"] - 1) >= day]
    else:
        later = [count for count in series if count["on"] >= day]
    before = max(earlier, key=lambda count: count["on"]) if earlier else None
    after = min(later, key=lambda count: count["on"]) if later else None
    if before is not None and (day - before["on"]).days > max_days:
        before = None
    if after is not None and (after["on"] - day).days > max_days:
        after = None
    return before, after


def others_between(events: list[tuple[date, float]], day: date, before: dict | None, after: dict | None) -> float:
    """The product of the factors of the key's OTHER listed events after the day BEFORE describes and on
    or before the day AFTER describes: what is divided out so that one event is judged alone."""
    if before is None or after is None:
        return 1.0
    out = 1.0
    for when, factor in events:
        if when != day and before["on"] < when <= after["on"]:
            out *= factor
    return out


def verdict(before: dict | None, after: dict | None, factor: float, *, others: float = 1.0) -> dict:
    """One source's verdict on one event: {"verdict", "ratio"}. The ratio is AFTER over BEFORE with the
    other listed events divided out, or None where a count is missing."""
    ratio = None
    if before is not None and after is not None and before["value"] > 0 and after["value"] > 0:
        ratio = after["value"] / (before["value"] * others)
    if TOO_CLOSE_BAND[0] < factor < TOO_CLOSE_BAND[1]:
        return {"verdict": TOO_CLOSE, "ratio": ratio}
    if ratio is None:
        return {"verdict": NO_COUNTS, "ratio": None}
    nearer_the_factor = abs(math.log(ratio / factor)) < abs(math.log(ratio))
    if abs(ratio / factor - 1.0) <= WITHIN + _ROUNDING and nearer_the_factor:
        return {"verdict": FOLLOWS, "ratio": ratio}
    if abs(ratio - 1.0) <= WITHIN + _ROUNDING and not nearer_the_factor:
        return {"verdict": DOES_NOT_FOLLOW, "ratio": ratio}
    return {"verdict": NEITHER, "ratio": ratio}


def of_event(verdicts: dict[str, str]) -> str:
    """The event's verdict from its sources': theirs where every source that has counts gives the same
    one; NO COUNTS where none has; DISAGREE otherwise."""
    said = {found for found in verdicts.values() if found != NO_COUNTS}
    if not said:
        return NO_COUNTS
    return said.pop() if len(said) == 1 else DISAGREE


def goes_to_the_filings(event_verdict: str, factor: float) -> bool:
    """Whether an event is read in the company's filings: every one whose verdict is not FOLLOWS, and
    every one with a factor under 1 whatever its verdict (the owner, 7 Dec 2026)."""
    return event_verdict != FOLLOWS or factor < 1.0


def split_like(ratio: float) -> dict | None:
    """{"nearest", "off", "band"} where a ratio of two counts is within 20% of 2, 3, 4, 5 or 10 or of
    one of their inverses: the nearest of them on a ratio scale, how far off it is (ratio / nearest - 1,
    without its sign) and the band that is in. None where it is further than 20% from every one."""
    if ratio <= 0:
        return None
    nearest = min(SPLIT_LIKE, key=lambda known: abs(math.log(ratio / known)))
    off = abs(ratio / nearest - 1.0)
    for limit, band in BANDS:
        if off <= limit + _ROUNDING:
            return {"nearest": nearest, "off": off, "band": band}
    return None


def unexplained_jumps(series: list[dict], events: list[tuple[date, float]], *, first_bar: date, last_bar: date,
                      max_days: int = MAX_DAYS) -> list[dict]:
    """The opposite fault in one source's counts: each count that is a split-like ratio of the count
    before it, with no listed event from `max_days` before the earlier count's day to `max_days` after
    the later one's. [{"before", "after", "ratio", "nearest", "off", "band"}], oldest first.

    series      one source's counts in the order of the days they describe, zeros already left out
    events      the key's listed events, of any factor
    first_bar, last_bar   the key's first and last own bar: a jump whose later count describes a day
                outside them is not listed, because the list could not have shown an event there"""
    counts = sorted((count for count in series if count["value"] > 0), key=lambda count: count["on"])
    out = []
    for before, after in zip(counts, counts[1:]):
        if not first_bar <= after["on"] <= last_bar:
            continue
        ratio = after["value"] / before["value"]
        like = split_like(ratio)
        if like is None:
            continue
        lo, hi = before["on"] - timedelta(days=max_days), after["on"] + timedelta(days=max_days)
        if any(lo <= when <= hi for when, _ in events):
            continue
        out.append({"before": before, "after": after, "ratio": ratio, **like})
    return out
