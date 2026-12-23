"""
The owner's rules of 8 Dec 2026 for the close a spin-off's factor is worked out
from (registry phase-1.yaml, decisions_added_8_dec_2026_evening). Pure
functions on saved answers: no call is made here, and no return is computed.

An answer is the rows of one saved Alpaca answer, bars as traded:
[[day as text, close, volume]] or [[day, close, volume, open]].

BARS BEFORE THE LISTED DAY. "Bars up to 10 trading days before the listed day
are taken as trading in the shares before issue and ignored. The listed day's
close is used if it passes the identity rule." (`a_new_listing`.) The
identity rule for such a bar: traded that day with volume above zero, and,
before 2021, the answers asked as of two days are one series. THE LEAD'S
READING: a bar more than 10 trading days before the listed day is not covered
by the rule, and the event then has no factor.

A COMPANY THAT ALREADY TRADES IS HANDED OUT. "its close on the distribution
day times the cited shares per parent share." (`already_trades`.) The check
"its first bar must be the listed day" does not apply; the identity rule
does: traded, volume above zero; before 2021 two answers that are one series;
from 2021 SEC's dated ticker lists must carry the company's number, and only
its number, under the symbol.

TWO ANSWERS ARE ONE SERIES (`one_series`) when, from the first day to the
last day they both cover, they hold the same days with the same close and
the same volume. (research.lab0.past_prices.same_series compares two answers
to the SAME question by their first bar, last bar and count; here the second
answer is asked over a longer window, so the bars are compared day by day.)

A GAP TOO BIG TO TAKE ON TRUST. "a 5.5% gap is too big to take on trust"
(of PKY, whose engine's factor times the listed factor is 1.0546). THE LEAD'S
READING: a row whose gap, read to one decimal place of a percent as his
figure was, is 5.5% or more is not moved to the engine's factor: it stays as
it is and is brought to him.

CHANGED BY THE OWNER THAT NIGHT (8 Dec 2026; registry phase-1.yaml,
decisions_added_8_dec_2026_night). Nothing above is edited.
  - "Bars with no volume never count (the padded-bar rule). The limit for
    bars with volume is 20 trading days. Dow and Brighthouse use the listed
    day's close." So `a_new_listing` counts only bars with volume above
    zero, and the limit is 20 trading days, not 10.
  - "My '5.5%' was a reason to check PKY's terms and close, not a threshold;
    they are checked. Wherever terms and a close are cited and checked, the
    engine's factor is used, whatever the gap." THE LEAD'S READING ABOVE IS
    WITHDRAWN: `taken_on_trust` decides nothing from that night. It is kept
    only because the script that ran with it on 8 Dec reads it.
  - "Yes, the 13 calls for the opens ... to confirm that the series' factor
    uses the new company's open." `implied_price`, `step_rounding` and
    `reads_as_the_open` are that comparison; its rule is in
    research/workstreams/phase-1/spin_off_opens.py.
"""
from __future__ import annotations

from bisect import bisect_left
from datetime import date

EARLY_TRADING_DAYS = 20         # for bars with volume (the owner, 8 Dec 2026, that night; 10 until then)
NOT_ON_TRUST_PCT = 5.5          # WITHDRAWN that night; it was PKY's 5.46% read to one decimal place of a percent
HALF_A_CENT = 0.005
OPEN_WITHIN = 0.01              # the series' factor reads as made from the open when the price it implies is within 1% of it


def _day(value) -> date:
    return value if isinstance(value, date) else date.fromisoformat(str(value)[:10])


def early_bars(bar_days: list, listed_day, market_days: list, *, most: int = EARLY_TRADING_DAYS) -> dict:
    """The bars of an answer dated before the listed day, counted in the market's own trading days:
    {"bars_before_the_listed_day", "first_bar", "trading_days_before_the_listed_day" (of the earliest bar; 0
    with none), "within" (no bar more than `most` trading days before), "most"}. A bar on a day the market
    did not trade is an error."""
    listed = _day(listed_day)
    market = sorted(market_days)
    at = bisect_left(market, listed)
    if at >= len(market) or market[at] != listed:
        raise ValueError(f"the listed day {listed} is not one of the market's trading days")
    days = sorted({_day(day) for day in bar_days})            # a day given twice (two answers) is one day
    before = [day for day in days if day < listed]
    furthest = 0
    for day in before:
        where = bisect_left(market, day)
        if where >= len(market) or market[where] != day:
            raise ValueError(f"a bar is dated {day}, which is not one of the market's trading days")
        furthest = max(furthest, at - where)
    return {"bars_before_the_listed_day": len(before), "first_bar": days[0] if days else None,
            "trading_days_before_the_listed_day": furthest, "within": furthest <= most, "most": most}


def one_series(first: list, second: list) -> dict:
    """Whether two answers are one series on the days they both cover: from the later of their first days to
    the earlier of their last days, the same days with the same close and the same volume.
    {"one_series", "days_compared", "from", "to", "differ": the days that are not the same in both}."""
    a = {str(row[0])[:10]: (float(row[1]), float(row[2])) for row in first}
    b = {str(row[0])[:10]: (float(row[1]), float(row[2])) for row in second}
    if not a or not b:
        return {"one_series": False, "days_compared": 0, "from": None, "to": None, "differ": []}
    lo, hi = max(min(a), min(b)), min(max(a), max(b))
    days = sorted(day for day in set(a) | set(b) if lo <= day <= hi)
    if not days:
        return {"one_series": False, "days_compared": 0, "from": None, "to": None, "differ": []}
    differ = [day for day in days if a.get(day) != b.get(day)]
    return {"one_series": not differ, "days_compared": len(days), "from": lo, "to": hi, "differ": differ}


def bar_on(rows: list, day) -> dict | None:
    """The bar of an answer on one day: {"close", "volume", "open" (None where the saved answer holds none),
    "traded": volume above zero}; None where the answer has no bar that day."""
    wanted = _day(day).isoformat()
    for row in rows:
        if str(row[0])[:10] == wanted:
            return {"close": float(row[1]), "volume": float(row[2]), "open": float(row[3]) if len(row) > 3 and row[3] is not None else None,
                    "traded": float(row[2]) > 0}
    return None


def gap(engines_factor: float, list_factor: float) -> float:
    """How far the engine's factor is from the series' own (one over the listed factor): the distance of
    their product from one."""
    return abs(engines_factor * list_factor - 1.0)


def taken_on_trust(the_gap: float | None) -> bool:
    """WITHDRAWN (the owner, 8 Dec 2026, that night: "not a threshold"). It decides nothing. False for a gap that
    reads 5.5% or more to one decimal place of a percent, and where there is no gap to read."""
    return the_gap is not None and round(100.0 * the_gap, 1) < NOT_ON_TRUST_PCT


def implied_price(parents_close_the_day_before: float, series_factor: float, rate: float) -> float:
    """The price of ONE new share that the series' own factor implies, if that factor was worked out from the
    parent's close the day before: the series multiplies the closes before the day by `series_factor` (one
    over the listed factor), so it takes parent's close x (1 - series_factor) off a parent share, and a
    parent share received `rate` new shares."""
    if not 0.0 < series_factor < 1.0 or rate <= 0 or parents_close_the_day_before <= 0:
        raise ValueError("an implied price needs a parent's close and a rate above zero and a series' factor between zero and one")
    return parents_close_the_day_before * (1.0 - series_factor) / rate


def step_rounding(*closes: float) -> float:
    """How far, as a share of itself, a step made from these closes may be off when each close read from a
    file is off by up to half a cent (the allowance of the price door's level check)."""
    return HALF_A_CENT * sum(1.0 / close for close in closes)


def reads_as_the_open(implied: float, *, open_, close, rounding: float = 0.0) -> dict:
    """Whether the price the series' factor implies is the new company's OPEN on the day:
    {"reads", "off_the_open", "off_the_close", "line"}.

    line                 1% plus `rounding`, what rounding alone may move the implied price by (as a share)
    "too small to tell"  rounding alone is over 1%: the factor is too near one for the price it implies to
                         be read
    "too close to tell"  the day's open and close are less than twice the line apart
    "the open"           the implied price is within the line of the open and nearer the open than the close
    "not the open"       anything else
    "no open"            the answer holds no open, or no close, for the day"""
    line = OPEN_WITHIN + rounding
    if open_ is None or close is None or not open_ or not close:
        return {"reads": "no open", "off_the_open": None, "off_the_close": None, "line": line}
    off_open, off_close = abs(open_ / implied - 1.0), abs(close / implied - 1.0)
    if rounding > OPEN_WITHIN:
        reads = "too small to tell"
    elif abs(open_ / close - 1.0) < 2.0 * line:
        reads = "too close to tell"
    elif off_open <= line and off_open < off_close:
        reads = "the open"
    else:
        reads = "not the open"
    return {"reads": reads, "off_the_open": off_open, "off_the_close": off_close, "line": line}


def a_new_listing(first: list, second: list | None, listed_day, market_days: list, *, sec_lists: dict | None = None,
                  number: str | None = None) -> dict:
    """A NEW COMPANY with bars before its listed day: {"passes", "close_on_the_day", "why_not", "early",
    "two_answers", "bar"}. The listed day's close is used when no bar WITH VOLUME of either answer is more
    than 20 trading days before the day, the day's bar traded (volume above zero) in both, and the two
    answers are one series. A bar with no volume never counts (the owner, 8 Dec 2026, that night): it is counted
    under "bars_with_no_volume_before_the_listed_day" and decides nothing.

    FROM 2021 (`second` None, `sec_lists` given: research.lab0.identity.cik_at): SEC's dated ticker lists stand
    in the second answer's place, as for a company that already trades: they must carry `number`, and only
    it, under the symbol. "two_answers" is then None and "identity" says what was found."""
    rows = list(first) + list(second or [])
    traded = [row[0] for row in rows if float(row[2]) > 0]
    early = early_bars(traded, listed_day, market_days)
    listed = _day(listed_day)
    early["bars_with_no_volume_before_the_listed_day"] = len({_day(row[0]) for row in rows if _day(row[0]) < listed}
                                                             - {_day(day) for day in traded})
    both = one_series(first, second) if second is not None else None
    bar = bar_on(first, listed_day)
    other = bar_on(second, listed_day) if second is not None else bar
    why, identity = [], None
    if not early["within"]:
        why.append(f"a bar with volume more than {early['most']} trading days before the listed day")
    if bar is None or other is None or not bar["traded"] or not other["traded"]:
        why.append("no traded bar on the listed day")
    if second is not None:
        if not both["one_series"]:
            why.append("the two answers are not one series")
        else:
            identity = "two answers, one series"
    elif sec_lists is not None:
        ciks = sec_lists.get("ciks") or {}
        if number is not None and set(ciks) == {number}:
            identity = f"SEC's dated lists carry {number} under the symbol ({ciks[number]} of {sec_lists.get('copies_in_span')} copies)"
        else:
            why.append("SEC's dated lists do not carry its number, and only its number, under the symbol")
    else:
        why.append("no second answer, and no dated SEC list for the day")
    shown = dict(bar or {})
    if shown and shown.get("open") is None and other is not None:
        shown["open"] = other["open"]                       # the first answers of 7 and 8 Dec hold no open; the second does
    return {"passes": not why, "close_on_the_day": bar["close"] if not why else None, "why_not": why, "early": early, "two_answers": both,
            "identity": identity, "bar": shown or None}


def already_trades(first: list, second: list | None, day, *, sec_lists: dict | None = None, number: str | None = None) -> dict:
    """A COMPANY THAT ALREADY TRADES, handed out on `day`: {"passes", "close_on_the_day", "why_not",
    "identity", "bar"}. Its close on the day is used when its bar that day traded and it is the company's
    own: by two answers that are one series, or, where SEC's dated ticker lists reach the day (from 2021),
    by those lists carrying `number`, and only it, under the symbol (`sec_lists`:
    research.lab0.identity.cik_at)."""
    bar = bar_on(first, day)
    why, identity = [], None
    if bar is None or not bar["traded"]:
        why.append("no traded bar on the day")
    if sec_lists is not None:
        ciks = sec_lists.get("ciks") or {}
        if number is not None and set(ciks) == {number}:
            identity = f"SEC's dated lists carry {number} under the symbol ({ciks[number]} of {sec_lists.get('copies_in_span')} copies)"
        else:
            why.append("SEC's dated lists do not carry its number, and only its number, under the symbol")
    elif second is None:
        why.append("no second answer, and no dated SEC list for the day")
    else:
        both = one_series(first, second)
        if both["one_series"]:
            identity = "two answers, one series"
        else:
            why.append("the two answers are not one series")
    return {"passes": not why, "close_on_the_day": bar["close"] if bar is not None and not why else None, "why_not": why, "identity": identity,
            "bar": bar}
