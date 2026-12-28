"""
The lab's market cap on a day, from a share count dated near the day (plan
task 2.11; registry phase_1_plan_items, market_cap_share_count, and
phase_1_decisions, share_count_rule).

THE OWNER'S RULE (5 Dec 2026): the share count is the newer of the cover-page count
and the engine's tag, no more than 200 days old, and its source is recorded on
every row. He allowed the quarter's average count as a marked fallback only if
it was within 2% of a real count on at least 90% of name-dates. Measured:
87.51% (results/average_fallback_check.json). So there is NO fallback, and a
name-date with no count in age has no market cap.

What is kept from Phase 0 (research/lab0/market_cap.py, registry WS00-S1): the
price is the close as traded, and the count is scaled by any split that took
effect after the day the count describes and on or before the as-of day. A
split after the as-of day changes nothing: nobody knew of it.

Phase 0's version stands beside this one, unchanged. The one-time 2016-2021
test (WS00-H2016) is registered on Phase 0's version and does not use this.
"""
from __future__ import annotations

import math
from datetime import date

from research.lab import share_counts
from research.lab0 import splits as split_events

SOURCES = ("cover page", "engine tag")        # the newer of the two; the cover page where they describe one day
MAX_AGE_DAYS = 200

# The rulings of 25 Dec 2026 (the owner). Each is on unless it is left out by name: that is for putting a changed row down to one ruling, and for reading a
# table made before them. The first three are how a count is read (research.lab.share_counts).
WAITING = "issue 2: no market cap while a count waits"
DEAL = "ruling 1: no market cap on a count from before a deal"
COUNTS_RULED = "rulings J, O and L2: the count ruled for named months"            # 26 and 28 Dec 2026 (research.lab.ruled_counts)
RULINGS = share_counts.RULINGS | {WAITING, DEAL, COUNTS_RULED}
A_COUNT_WAITS = "a newer count waits for the next filing to repeat it"
A_DEAL_SINCE = "a deal was completed after the day the count describes, within 24 months of an S-4"


def counts_from(companyfacts: dict, *, rulings: frozenset = RULINGS) -> dict[str, list[dict]]:
    """The two sources' counts from one company's SEC facts: {"cover page", "engine tag"}, each
    [{"on", "filed", "value"}]. The engine's tag is read by the engine's own function
    (CommonStockSharesOutstanding, and two IFRS tags for foreign filers), with the rulings of 25 Dec 2026
    put to what it is handed (share_counts.engine_series)."""
    return {"cover page": share_counts.point_series(companyfacts, "dei", "EntityCommonStockSharesOutstanding", rulings=rulings),
            "engine tag": share_counts.engine_series(companyfacts, rulings=rulings)}


def count_before(count: dict, series: list[dict]) -> dict | None:
    """The count in the same series that describes the latest day before this one's; None for the first. Of a day
    whose count was amended, the value that stood when this one was filed."""
    earlier = [other for other in series if other["on"] < count["on"]]
    return max(earlier, key=lambda other: (other["on"], other["filed"] if other["filed"] <= count["filed"] else date.min)) if earlier else None


def split_scaling(count: dict, previous: dict | None, splits: list[tuple[date, float]], as_of: date) -> dict:
    """What a count is multiplied by to put it on the share basis of `as_of`: {"factor",
    "already_in_the_count"}.

    The registered rule (WS00-S1): every split that took effect after the day the count describes and
    on or before `as_of`. THE FIX (5 Dec 2026): a split that took effect after the day the count
    describes but ON OR BEFORE THE DAY IT WAS FILED may already be in the count, because a company
    restates its share count for a split that happens before it reports (Alphabet's count for 30 June
    2022, filed 26 July, is on the basis after its 20-for-1 split of 18 July). Applying such a split
    again counts it twice.

    Whether the count already stands on the new basis is read from the count BEFORE it in the same
    series (`previous`, count_before): on the new basis the count is about `factor` times that one, on
    the old basis about equal to it. Whichever of the two it is nearer to (on a ratio scale) decides.
    With no count before it there is nothing to read it from, and the registered rule stands."""
    factor, already = 1.0, []
    ratio = None
    if previous is not None and previous["value"] > 0 and count["value"] > 0:
        # what the count would be over the one before it, were it still on the old basis: 1, times any
        # split that had already taken effect between the two days
        ratio = count["value"] / (previous["value"] * split_events.factor_between(splits, previous["on"], count["on"]))
    for day, size in splits:
        if not count["on"] < day <= as_of:
            continue
        if day <= count["filed"] and ratio is not None and abs(math.log(ratio / size)) < abs(math.log(ratio)):
            already.append(day)
            ratio /= size
        else:
            factor *= size
    return {"factor": factor, "already_in_the_count": already}


def phase0_correction_fixed(shares_series: list[dict], as_of: date, events: list[tuple[date, float]], *,
                            raw_close: float | None, engine_close: float | None) -> dict | None:
    """Phase 0's market-cap correction (research.lab0.market_cap.correction, registry WS00-S1) with the
    split scaling FIXED: the same share count, the same closes, the same answer wherever no split fell
    between the day a count describes and the day it was filed; and where one did and the count
    already stands on it, that split is not applied a second time. Adds "split_already_in_the_count".
    lab0 is not edited: its function is the registered one and still rebuilds every Phase 0 number."""
    from engine import screener_history

    visible = screener_history._visible_quarters(shares_series or [], as_of)
    if not visible or not raw_close or not engine_close:
        return None

    def as_count(fact: dict) -> dict:
        return {"on": date.fromisoformat(fact["end"]), "filed": date.fromisoformat(fact["filed"]), "value": fact["value"]}

    fact = visible[-1]
    scaling = split_scaling(as_count(fact), as_count(visible[-2]) if len(visible) > 1 else None, events, as_of)
    return {"k": raw_close * scaling["factor"] / engine_close, "split_after_as_of": split_events.factor_after(events, as_of),
            "split_since_share_date": scaling["factor"], "shares": fact["value"], "share_end": date.fromisoformat(fact["end"]),
            "share_filed": date.fromisoformat(fact["filed"]), "split_already_in_the_count": scaling["already_in_the_count"]}


# --- version 1 (the owner, 5 Dec 2026, evening) ----------------------------------------------------------------------
VERSION = "v1"
ACCEPTANCE_RULE = "C"                         # research.lab.share_count_candidates: measured against A and B, chosen by the owner
SHELL_UNDER = 100_000                         # shares: under this the last accepted count is a shell company's
# Dollars: his plausibility check, each line itself plausible. The upper line was 6 trillion on 5 Dec 2026 and
# is 20 trillion since 7 Dec 2026 (the owner): the largest real market cap was already 5.5 trillion, and at 20
# trillion the check flags exactly the same 53 name-months (results/plausibility_upper_line.json).
PLAUSIBLE = (200_000_000.0, 20_000_000_000_000.0)
IMPLAUSIBLE = "price x count is outside $0.2 billion to $20 trillion"
IMPLAUSIBLE_AS_BUILT_5_DEC = "price x count is outside $0.2 billion to $6 trillion"      # the reason on the rows of the tables built on 5 Dec
BY_CLASS_RULING = "the ruling for names with more than one class of share"
BY_COUNT_RULING = "the same report's balance sheet count, ruled for the month"
RULED_BLANK = "the count in use is ruled wrong for the month, and no right one was known on the day"
NO_CLASS_COUNT = "more than one class of share: its ruling gives no count in age on the day"
NO_FACTS = "no SEC company number or no facts file"


def accepted_counts(sources: dict, splits: list[tuple[date, float]]) -> dict:
    """One company number's counts made ready for v1_on_day, once for all its months: {"sources",
    "log"}. The sources are counts_from's with every count of zero left out ("a zero count is no
    count"), and the log is the walk of rule C with the shell step over them, by the day each count
    was filed (research.lab.share_count_candidates.walk). One company number a walk: nothing is carried
    across a change of number.

    splits   the splits of the KEY whose months these are (a key is walked with its own splits)"""
    from research.lab import share_count_candidates as rules

    kept = rules.without_zero_counts(sources)
    return {"sources": kept, "log": rules.walk(kept, splits, ACCEPTANCE_RULE, shell_under=SHELL_UNDER)}


def v1_on_day(*, counts: dict | None, as_of: date, raw_close: float | None, splits: list[tuple[date, float]],
              class_ruling: str | None = None, class_count: dict | None = None,
              plausible: tuple[float, float] | None = PLAUSIBLE, deals: dict | None = None, rulings: frozenset = RULINGS, ruled: dict | None = None) -> dict:
    """The lab's market cap, version 1, on `as_of`, with where its share count came from.

    counts         accepted_counts of the month's company; None where it has no number or no facts file
    raw_close      the close as traded on the as-of price day
    splits         the name's splits, [(first day on the new basis, factor)]
    class_ruling   the key's ruling where it has more than one class of share
                   (research.lab.share_classes.read_rulings), else None
    class_count    research.lab.share_classes.count_on's answer for the month (already scaled for
                   splits); used only with a class_ruling, and then the ordinary count never is
    plausible      the plausibility check's range in dollars; None leaves the check off (for measuring it)
    deals          the month's company's deals and S-4s (research.lab.deals.on_disk); None where the filing
                   list is not handed over, and then nothing is said of a deal
    rulings        the rulings of 25 Dec 2026 and after that hold (RULINGS: all of them)
    ruled          research.lab.ruled_counts.on's answer for the month: the balance sheet's count takes the place of the one
                   in use, or, where its count is None, the month has no market cap. None: nothing is ruled for the month

    With a market cap: {"market_cap", "market_cap_unchecked", "shares", "source", "how", "counted_on",
    "filed", "age_days", "split_since_the_count", "why": None}. Where the figure is outside the range, a newer
    count waits, or a deal was completed since the count (the owner, 25 Dec 2026), the same, with "market_cap"
    None and the reason in "why". Where there is no count: {"market_cap": None, "why"}."""
    from research.lab import deals as filed_deals
    from research.lab import share_classes
    from research.lab import share_count_candidates as rules

    if not raw_close:
        return {"market_cap": None, "why": "no close on the day"}
    ruled = ruled if COUNTS_RULED in rulings else None
    if ruled is not None and class_ruling is not None:
        raise ValueError(f"two rulings on one month's share count: {class_ruling!r}, and a count ruled for {as_of}")
    if ruled is not None and ruled["count"] is not None:
        given = {"on": ruled["on"], "filed": ruled["filed"], "value": ruled["count"]}
        since = split_scaling(given, None, splits, as_of)["factor"]
        found = {"shares": given["value"] * since, "source": SOURCES[1], "how": BY_COUNT_RULING, "counted_on": given["on"], "filed": given["filed"],
                 "age_days": (as_of - given["on"]).days, "split_since_the_count": since}
    elif class_ruling is not None:
        if class_ruling == "none":
            return {"market_cap": None, "why": share_classes.NO_MARKET_CAP}
        if class_count is None:
            return {"market_cap": None, "why": NO_CLASS_COUNT}
        found = {"shares": class_count["value"], "source": class_count["source"], "how": BY_CLASS_RULING,
                 "counted_on": class_count["on"], "filed": class_count["filed"], "age_days": class_count["age_days"],
                 "split_since_the_count": class_count["split_since_the_count"]}
    else:
        if counts is None:
            return {"market_cap": None, "why": NO_FACTS}
        gives = rules.count_on(counts["log"], counts["sources"], as_of)
        count = gives["count"]
        if count is None:
            return {"market_cap": None, "why": gives["why"]}
        since = split_scaling(count, count_before(count, counts["sources"][count["source"]]), splits, as_of)["factor"]
        found = {"shares": count["value"] * since, "source": count["source"], "how": gives["how"], "counted_on": count["on"],
                 "filed": count["filed"], "age_days": count["age_days"], "split_since_the_count": since}
    unchecked = raw_close * found["shares"]
    why = None
    if ruled is not None and ruled["count"] is None:
        why = RULED_BLANK
    elif plausible is not None and not plausible[0] <= unchecked <= plausible[1]:
        why = IMPLAUSIBLE
    elif WAITING in rulings and found["how"] == rules.THE_LAST_ACCEPTED:
        why = A_COUNT_WAITS
    elif DEAL in rulings and deals is not None and filed_deals.since(deals, found["counted_on"], as_of) is not None:
        why = A_DEAL_SINCE
    return {"market_cap": unchecked if why is None else None, "market_cap_unchecked": unchecked, **found, "why": why}


def on_day(*, cover_page: list[dict], engine_tag: list[dict], as_of: date, raw_close: float | None,
           splits: list[tuple[date, float]]) -> dict:
    """THE RULE BEFORE VERSION 1, kept because the measurements of 5 Dec were made on it: no
    acceptance rule, no class ruling, no plausibility check. The universe table uses v1_on_day.

    The market cap on `as_of`, with where its share count came from.

    cover_page, engine_tag   the two sources' counts (counts_from)
    raw_close                the close as traded on the as-of price day
    splits                   the name's splits, [(first day on the new basis, factor)] (lab0.splits)

    {"market_cap", "shares", "source", "counted_on", "filed", "age_days", "split_since_the_count"},
    where "shares" is the count after any split since it was made. Where there is none:
    {"market_cap": None, "why"}."""
    if not raw_close:
        return {"market_cap": None, "why": "no close on the day"}
    order = [("cover page", cover_page), ("engine tag", engine_tag)]
    count = share_counts.newest_of(order, as_of, MAX_AGE_DAYS)
    if count is None:
        any_age = share_counts.newest_of(order, as_of)
        return {"market_cap": None, "why": ("no count filed by the day under either source" if any_age is None
                                            else f"the newest count is over {MAX_AGE_DAYS} days old")}
    same_source = cover_page if count["source"] == "cover page" else engine_tag
    since = split_scaling(count, count_before(count, same_source), splits, as_of)["factor"]
    shares = count["value"] * since
    return {"market_cap": raw_close * shares, "shares": shares, "source": count["source"], "counted_on": count["on"],
            "filed": count["filed"], "age_days": count["age_days"], "split_since_the_count": since}
