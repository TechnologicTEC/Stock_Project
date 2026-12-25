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
holding it was filed, and the number of shares. Only annual and quarterly
reports are read (10-K, 10-Q, 20-F, 40-F and their amendments, as the engine
does, and since 25 Dec 2026 the transition reports 10-KT and 10-QT), and where
a day's count was filed more than once the FIRST filed value is kept: a later
report may restate it for a split, and the first is what was public then.

THREE RULINGS OF 25 DEC 2026 (the owner, on the review of the market caps),
each on unless it is left out by name (RULINGS): a transition report is read,
for share counts only; an amendment's value (a form ending "/A") replaces the
first one from the day it is filed; and a count that describes a day after the
day it was filed is not read.
"""
from __future__ import annotations

from datetime import date

ACCEPTED_FORMS = frozenset({"10-K", "10-Q", "20-F", "40-F"})      # the engine's own list (edgar_fundamentals)
TRANSITION_FORMS = frozenset({"10-KT", "10-QT"})                  # the owner, 25 Dec 2026: read for share counts only
AMENDED = "issue 3: an amendment filed by the day replaces the first value"
TRANSITION = "issue 4: transition reports are read"
AHEAD = "issue 5: a count dated after its filing day is not read"
RULINGS = frozenset({AMENDED, TRANSITION, AHEAD})                 # the owner, 25 Dec 2026, on the review of the market caps


def _rows(companyfacts: dict, taxonomy: str, tag: str, rulings: frozenset = RULINGS) -> list[dict]:
    """The tag's facts counted in shares, from annual and quarterly reports, with a day, a filing day
    and a value."""
    node = ((companyfacts.get("facts") or {}).get(taxonomy) or {}).get(tag) or {}
    forms = ACCEPTED_FORMS | (TRANSITION_FORMS if TRANSITION in rulings else frozenset())
    return [fact for fact in (node.get("units") or {}).get("shares", [])
            if (fact.get("form") or "").split("/")[0] in forms
            and fact.get("end") is not None and fact.get("filed") is not None and fact.get("val") is not None
            and (AHEAD not in rulings or fact["end"] <= fact["filed"])]


def _as_filed(facts: list[dict], rulings: frozenset) -> list[dict]:
    """The facts of one day (or one period) that ever stood, oldest first: the first filed, then each amendment (a form ending "/A") that gives another
    value. A later report that is no amendment changes nothing: it may restate the count for a split. An amendment filed on the first one's own day takes
    its place."""
    ordered = sorted(facts, key=lambda fact: fact["filed"])
    stood = ordered[:1]
    for fact in ordered[1:] if AMENDED in rulings else ():
        if (fact.get("form") or "").endswith("/A") and fact["val"] != stood[-1]["val"]:
            if fact["filed"] == stood[-1]["filed"]:
                stood.pop()
            stood.append(fact)
    return stood


def _count(fact: dict) -> dict:
    return {"on": date.fromisoformat(fact["end"]), "filed": date.fromisoformat(fact["filed"]), "value": float(fact["val"])}


def _by(facts: list[dict], *words: str) -> dict[tuple, list[dict]]:
    out: dict[tuple, list[dict]] = {}
    for fact in facts:
        out.setdefault(tuple(fact[word] for word in words), []).append(fact)
    return out


def point_series(companyfacts: dict, taxonomy: str, tag: str, *, rulings: frozenset = RULINGS) -> list[dict]:
    """A tag's counts on a day (a balance-sheet or cover-page count), in date order: [{"on", "filed", "value"}]. The first filed value of a day, and after
    it an amendment's from the day it was filed. Empty where the company never used the tag."""
    by_day = _by(_rows(companyfacts, taxonomy, tag, rulings), "end")
    return [_count(fact) for day in sorted(by_day) for fact in _as_filed(by_day[day], rulings)]


def engine_series(companyfacts: dict, *, rulings: frozenset = RULINGS) -> list[dict]:
    """The balance sheet's counts as the engine reads them, by its own function and its own tags: [{"on", "filed", "value"}]. The rulings of 25 Dec 2026
    are put to what it is handed, and an amendment's value is added from the same tag, since the engine keeps the first one alone. The engine is not
    changed, and its own figures still leave transition reports out."""
    from engine.data_sources import edgar_fundamentals as engine

    tags, handed = engine.METRIC_SPEC["shares"][0], companyfacts
    if rulings:
        facts = {}
        for taxonomy in ("ifrs-full", "us-gaap"):
            for tag in tags:
                node = ((companyfacts.get("facts") or {}).get(taxonomy) or {}).get(tag)
                if node:
                    units = {unit: [{**fact, "form": fact["form"].replace("KT", "K").replace("QT", "Q")} if TRANSITION in rulings and (fact.get("form") or "").split("/")[0]
                                    in TRANSITION_FORMS else fact for fact in rows if AHEAD not in rulings or not fact.get("end") or not fact.get("filed") or fact["end"] <= fact["filed"]]
                             for unit, rows in (node.get("units") or {}).items()}
                    facts.setdefault(taxonomy, {})[tag] = {**node, "units": units}
        handed = {"facts": facts}
    out = [_count({**fact, "val": fact["value"]}) for fact in engine.pit_series_from_facts(handed).get("shares", [])]
    if AMENDED not in rulings:
        return out
    of_a_day = [_by(_rows(companyfacts, taxonomy, tag, rulings), "end") for tag in tags for taxonomy in ("us-gaap", "ifrs-full")]
    with_amendments = []
    for count in out:
        stood = next((found for found in (_as_filed(days.get((count["on"].isoformat(),), []), rulings) for days in of_a_day)
                      if found and found[0]["filed"] == count["filed"].isoformat()), None)
        with_amendments += [_count(fact) for fact in stood] if stood else [count]
    return with_amendments


def average_series(companyfacts: dict, taxonomy: str, tag: str, *, rulings: frozenset = RULINGS) -> list[dict]:
    """A tag's AVERAGES over a period (the count earnings per share is worked on), each dated at its
    period's end: [{"on", "filed", "value", "days"}]. Where several periods end on one day (a quarter,
    the half year, the year) the shortest is kept: it is the nearest to a count on the day. Most annual
    reports give only the year's average, and then that stands. First filed value of a period kept, and after it an amendment's."""
    periods = _by([fact for fact in _rows(companyfacts, taxonomy, tag, rulings) if fact.get("start") is not None], "end", "start")
    shortest: dict[str, str] = {}                      # {a period's end: the latest start among the periods that end there}
    for end, start in periods:
        shortest[end] = max(start, shortest.get(end, start))
    return [{**_count(fact), "days": (date.fromisoformat(end) - date.fromisoformat(shortest[end])).days + 1}
            for end in sorted(shortest) for fact in _as_filed(periods[(end, shortest[end])], rulings)]


def as_of(series: list[dict], day: date, max_age: int | None = None) -> dict | None:
    """The count public on `day`: of those filed on or before it, the one describing the LATEST day
    (not the one filed last: a late amendment restates an old quarter). With "age_days", how long before
    `day` it describes. None where nothing was filed yet, or where that count is older than `max_age`
    days. An old count is never passed over for an older one."""
    visible = [count for count in series if count["filed"] <= day]
    if not visible:
        return None
    newest = max(visible, key=lambda count: (count["on"], count["filed"]))       # of one day's, an amendment's value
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
