"""
Share counts from a company's SEC filings, as they stood on a day (plan task
2.10; registry phase_1_plan_items, market_cap_share_count).

The engine's market cap uses the newest count under one tag,
CommonStockSharesOutstanding, however old it is. Phase 0 measured what that
costs (report, Section 4.5): no count at all for 19% of names, and one over 400
days old on 13% to 15% of name-dates. Walmart's last fact under the tag
describes 31 January 2012.

These are the neutral building blocks for measuring what else the filings
hold. NO RULE IS CHOSEN HERE: which tags, in what order and with what maximum
age is the owner's decision, made on the measurement
(research/workstreams/phase-1/share_counts_cover.py). The market cap built on
his rule is task 2.11.

A count is {"on", "filed", "value"}: the day it describes, the day the report
holding it was filed, and the number of shares. Like the engine, only annual
and quarterly reports are read (10-K, 10-Q, 20-F, 40-F and their amendments),
and where a day's count was filed more than once the FIRST filed value is
kept: a later report may restate it for a split, and the first is what was
public then.
"""
from __future__ import annotations

from datetime import date

ACCEPTED_FORMS = frozenset({"10-K", "10-Q", "20-F", "40-F"})      # the engine's own list (edgar_fundamentals)


def _rows(companyfacts: dict, taxonomy: str, tag: str) -> list[dict]:
    """The tag's facts counted in shares, from annual and quarterly reports, with a day, a filing day
    and a value."""
    node = ((companyfacts.get("facts") or {}).get(taxonomy) or {}).get(tag) or {}
    return [fact for fact in (node.get("units") or {}).get("shares", [])
            if (fact.get("form") or "").split("/")[0] in ACCEPTED_FORMS
            and fact.get("end") is not None and fact.get("filed") is not None and fact.get("val") is not None]


def point_series(companyfacts: dict, taxonomy: str, tag: str) -> list[dict]:
    """A tag's counts on a day (a balance-sheet or cover-page count), first filed value kept, in date
    order: [{"on", "filed", "value"}]. Empty where the company never used the tag."""
    first: dict[date, dict] = {}
    for fact in _rows(companyfacts, taxonomy, tag):
        on, filed = date.fromisoformat(fact["end"]), date.fromisoformat(fact["filed"])
        if on not in first or filed < first[on]["filed"]:
            first[on] = {"on": on, "filed": filed, "value": float(fact["val"])}
    return [first[on] for on in sorted(first)]


def average_series(companyfacts: dict, taxonomy: str, tag: str) -> list[dict]:
    """A tag's AVERAGES over a period (the count earnings per share is worked on), each dated at its
    period's end: [{"on", "filed", "value", "days"}]. Where several periods end on one day (a quarter,
    the half year, the year) the shortest is kept: it is the nearest to a count on the day. Most annual
    reports give only the year's average, and then that stands. First filed value of a period kept."""
    first: dict[tuple[date, date], dict] = {}
    for fact in _rows(companyfacts, taxonomy, tag):
        if fact.get("start") is None:
            continue
        start, on, filed = date.fromisoformat(fact["start"]), date.fromisoformat(fact["end"]), date.fromisoformat(fact["filed"])
        if (start, on) not in first or filed < first[(start, on)]["filed"]:
            first[(start, on)] = {"on": on, "filed": filed, "value": float(fact["val"]), "days": (on - start).days + 1}
    shortest: dict[date, dict] = {}
    for fact in first.values():
        if fact["on"] not in shortest or fact["days"] < shortest[fact["on"]]["days"]:
            shortest[fact["on"]] = fact
    return [shortest[on] for on in sorted(shortest)]


def as_of(series: list[dict], day: date, max_age: int | None = None) -> dict | None:
    """The count public on `day`: of those filed on or before it, the one describing the LATEST day
    (not the one filed last: a late amendment restates an old quarter). With "age_days", how long before
    `day` it describes. None where nothing was filed yet, or where that count is older than `max_age`
    days. An old count is never passed over for an older one."""
    visible = [count for count in series if count["filed"] <= day]
    if not visible:
        return None
    newest = max(visible, key=lambda count: count["on"])
    age = (day - newest["on"]).days
    if max_age is not None and age > max_age:
        return None
    return {**newest, "age_days": age}


def first_of(order: list[tuple[str, list[dict]]], day: date, max_age: int | None = None) -> dict | None:
    """The count from the first source in `order` that has one in age on `day`, with its "source".
    order   [(a source's name, its series)], most trusted first."""
    for source, series in order:
        count = as_of(series, day, max_age)
        if count is not None:
            return {**count, "source": source}
    return None


def newest_of(order: list[tuple[str, list[dict]]], day: date, max_age: int | None = None) -> dict | None:
    """The count describing the latest day among the sources' counts public on `day`, with its
    "source"; on a tie the earlier source in `order`. None where no source has one, or where that
    count is older than `max_age` days."""
    best = None
    for source, series in order:
        count = as_of(series, day)
        if count is not None and (best is None or count["on"] > best["on"]):
            best = {**count, "source": source}
    if best is None or (max_age is not None and best["age_days"] > max_age):
        return None
    return best
