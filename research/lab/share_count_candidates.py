"""
THREE CANDIDATE RULES for accepting a new share-count level, written to be
MEASURED (the owner, 5 Dec 2026, about 4:50pm NZ; registry phase_1_decisions,
share_count_acceptance).

SINCE THE EVENING OF 5 DEC 2026: THE OWNER CHOSE RULE C, with his change (after a
shell company's count the first real count is accepted at once: shell_under)
and with a zero count being no count (without_zero_counts). That is what the
lab's market cap, version 1, uses (research.lab.market_cap.accepted_counts
and v1_on_day). Rules A and B stay here only as what was measured against
it. What follows is the note as it was written before the measurement.

NONE IS ADOPTED (as written before the measurement). Nothing in the lab uses
this module: research.lab.market_cap is as it was, and the universe table is
not touched. The rule the owner chooses goes into the lab's market cap test
first; the others stay here only as what was measured.

Why they are needed. The share-count rule takes a count as filed, and a few
are wrong by a factor of a thousand or more (Garmin's cover gives 208 billion
shares in 2016). A check against the count before cannot tell a real lasting
change from an error that lasts, and a check against the last unflagged count
never recovers from a real change. What both lack is a way for a new level to
be ACCEPTED.

THE THREE RULES, in the owner's words:
  A  a jump is accepted once the other source agrees with it
  B  a jump is accepted once the company's next count confirms it
  C  a count that jumps beyond 2x or 0.5x of the last accepted count is
     pending; until accepted, the last accepted count is used (still within
     200 days). Accepted at once if a known split explains it, or the other
     source agrees on that date. Otherwise accepted when the next filing
     repeats it, unless the other source contradicts it.
His condition on all three: NO RULE MAY USE INFORMATION FROM AFTER THE AS-OF
DATE. So a company's counts are walked by the day each was FILED (walk), and
what a rule says on a day is read from the walk up to that day (state_on,
count_on). tests/research/test_lab_share_count_candidates.py checks that the
answer on a day does not change when later filings are added.

WHAT HIS WORDS LEAVE TO BE MADE EXACT. The lead's reading, the same for all
three rules so that they differ only in how a jump gets accepted. Each is
listed for the owner with the numbers:
  the counts      the counts the share-count rule would use, in the order
                  each became the rule's count: on every day a count is
                  filed, the newer of the cover-page count and the engine's
                  tag public that day (candidates). No age limit in the walk.
  the first       a company's first count is taken as it is: there is nothing
                  to check it against.
  a jump          a count more than 2 times, or less than half of, the last
                  ACCEPTED count, with both put on one share basis by the
                  lab's own split scaling (research.lab.market_cap
                  .split_scaling: every KNOWN split up to the day, and a
                  split a count already stands on is not applied again). So
                  "a known split explains it" is part of the comparison for
                  all three rules: such a count is accepted the day it is
                  filed and the log says a split explained it. A count of
                  zero is far from every other count.
  the other       the other of the two sources (the engine's tag for a
  source          cover-page count, and the other way): its newest count
                  public on the day, and only if it describes a day within
                  200 days of the day the count describes. It AGREES when it
                  is within 2x of the count, CONTRADICTS when it is not, and
                  says nothing when there is none.
  the next count  the next count that becomes the rule's count. It CONFIRMS
  / next filing   or REPEATS a pending count when it is within 2x of it. It
                  takes effect on the day it is filed, never earlier.
  while pending   under all three rules the last accepted count is used
                  while it describes a day no more than 200 days before the
                  as-of day; after that there is no count (count_on).
  rule A          the other source is looked at on the day the jump is filed
                  and again on every later filing day while that count is
                  still the newest.
  rule C          "on that date" is the day the count is filed. A repeat that
                  the other source contradicts stays pending, and the filing
                  after it is judged in the same way.
  no way back     a pending count that is neither accepted nor repeated is
                  dropped when the next count arrives; that count is then
                  judged against the last accepted one.

THE LABELS (labels) are for SCORING a rule and are never used by one: they
read a count's later neighbours, which a rule may not.
"""
from __future__ import annotations

from datetime import date

from research.lab import market_cap, share_counts

RULES = ("A", "B", "C")
TIMES = 2.0
MAX_AGE_DAYS = market_cap.MAX_AGE_DAYS
OTHER = {"cover page": "engine tag", "engine tag": "cover page"}

AS_THE_RULE_STANDS = "the newest count, accepted"
THE_LAST_ACCEPTED = "the last accepted count: the newest is pending"

FIRST = "the first count"
NEAR = "near the last accepted count"
SPLIT = "a known split explains the jump"
FAR = "far from the last accepted count"
CONTRADICTED = "the next filing repeats it, but the other source contradicts it"
AFTER_A_SHELL = "the last accepted count was a shell company's"

L_FIRST = "the first count"
L_NEAR = "near the count before"
L_SPIKE = "a spike: one count that comes back"
L_LASTING_ERROR = "a lasting error: several counts that come back"
L_BACK = "back at the earlier level"
L_NEW_LEVEL = "a new level that lasts"
L_FAR_BOTH = "far from both its neighbours, which are far from each other"
L_LAST = "far from the count before, and the last count"
WRONG = (L_SPIKE, L_LASTING_ERROR)


def far(ratio: float) -> bool:
    """Beyond 2 times or under a half."""
    return ratio > TIMES or ratio < 1 / TIMES


def same(a: dict | None, b: dict | None) -> bool:
    """The same count: one source, one day described, one value."""
    return a is not None and b is not None and (a["source"], a["on"], a["value"]) == (b["source"], b["on"], b["value"])


def _order(sources: dict) -> list[tuple[str, list[dict]]]:
    return [(name, sources[name]) for name in market_cap.SOURCES]


def _plain(count: dict) -> dict:
    return {key: count[key] for key in ("source", "on", "filed", "value")}


def _over(top: float, bottom: float) -> float:
    if bottom == 0:
        return 1.0 if top == 0 else float("inf")
    return top / bottom


def without_zero_counts(sources: dict) -> dict:
    """The sources with every count of zero left out, as if it had not been filed (the owner, 5 Dec 2026,
    about 7:25pm NZ: "A zero count is no count: never accepted, never the reference for the next
    count"). With them gone a zero is never the newest count, never accepted and never compared
    against; the count before it stays in use while it is in age. What is handed in is not changed."""
    return {name: [count for count in series if count["value"] > 0] for name, series in sources.items()}


def candidates(sources: dict) -> list[dict]:
    """The counts the share-count rule would use, in the order each became the rule's count:
    [{"source", "on", "filed", "value"}]. No age limit."""
    order, out = _order(sources), []
    for day in sorted({count["filed"] for _, series in order for count in series}):
        now = share_counts.newest_of(order, day)
        if now is not None and not (out and same(now, out[-1])):
            out.append(_plain(now))
    return out


def on_basis(count: dict, sources: dict, splits: list[tuple[date, float]], day: date) -> float:
    """The count on the share basis of `day`, by the lab's own split scaling. Only splits that took
    effect on or before `day` are read."""
    before = market_cap.count_before(count, sources[count["source"]])
    return count["value"] * market_cap.split_scaling(count, before, splits, day)["factor"]


def ratio(a: dict, b: dict, sources: dict, splits: list[tuple[date, float]], day: date) -> float:
    """`a` over `b`, both on the share basis of `day`. Infinite where `b` is zero and `a` is not."""
    return _over(on_basis(a, sources, splits, day), on_basis(b, sources, splits, day))


def other_source(count: dict, sources: dict, day: date) -> dict | None:
    """The other source's newest count public on `day`, or None where it has none or that count
    describes a day more than 200 days from the day `count` describes."""
    name = OTHER[count["source"]]
    other = share_counts.as_of(sources[name], day)
    if other is None or abs((count["on"] - other["on"]).days) > MAX_AGE_DAYS:
        return None
    return _plain({**other, "source": name})


def walk(sources: dict, splits: list[tuple[date, float]], rule: str, *, shell_under: float | None = None) -> list[dict]:
    """One company's counts under one rule, by the day each was filed. The log, oldest first:
    [{"day", "count", "what": "accepted" | "pending", "why", "raw", "ratio"}], one entry each time
    a count is accepted or starts to wait. "raw" is the count over the last accepted one as filed,
    "ratio" the same on one share basis.

    sources       {"cover page", "engine tag"} (research.lab.market_cap.counts_from) of ONE SEC company
                  number. So the last accepted count is always the same company's, and the first count
                  after a change of number is that walk's first count, taken as it is.
    splits        the name's splits, [(first day on the new basis, factor)]
    shell_under   the owner's change to rule C (5 Dec 2026, about 6:10pm NZ): "after ... a shell company's
                  first real count, accept the first count at once". Where the last accepted count is
                  under this many shares it is a shell company's (a new holding company before it
                  holds anything files 100 or 1,000), and the next count that is far from it is
                  accepted the day it is filed. None: no such step."""
    if rule not in RULES:
        raise ValueError(f"no rule {rule!r}: the candidates are {RULES}")
    order = _order(sources)
    log: list[dict] = []
    accepted = pending = candidate = None

    def witness(count: dict, day: date) -> bool | None:
        """True where the other source agrees, False where it contradicts, None where it says nothing."""
        other = other_source(count, sources, day)
        return None if other is None else not far(ratio(other, count, sources, splits, day))

    for day in sorted({count["filed"] for _, series in order for count in series}):
        now = share_counts.newest_of(order, day)
        if candidate is not None and same(now, candidate):
            if rule == "A" and pending is not None and witness(pending, day):
                accepted, pending = pending, None
                log.append({"day": day, "count": accepted, "what": "accepted", "why": "the other source agrees"})
            continue
        candidate = _plain(now)
        if accepted is None:
            accepted = candidate
            log.append({"day": day, "count": candidate, "what": "accepted", "why": FIRST})
            continue
        raw = _over(candidate["value"], accepted["value"])
        on_one_basis = ratio(candidate, accepted, sources, splits, day)
        if not far(on_one_basis):
            why = SPLIT if far(raw) else NEAR
        elif shell_under is not None and accepted["value"] < shell_under and candidate["value"] > accepted["value"]:
            why = AFTER_A_SHELL
        else:
            repeats = pending is not None and not far(ratio(candidate, pending, sources, splits, day))
            why, waiting = None, FAR
            if rule == "A" and witness(candidate, day):
                why = "the other source agrees"
            elif rule == "B" and repeats:
                why = "it repeats the pending count"
            elif rule == "C":
                says = witness(candidate, day)
                if says:
                    why = "the other source agrees on that date"
                elif repeats and says is None:
                    why = "the next filing repeats it and the other source does not contradict it"
                elif repeats:
                    waiting = CONTRADICTED
        if why is None:
            pending = candidate
            log.append({"day": day, "count": candidate, "what": "pending", "why": waiting, "raw": raw, "ratio": on_one_basis})
        else:
            accepted, pending = candidate, None
            log.append({"day": day, "count": candidate, "what": "accepted", "why": why, "raw": raw, "ratio": on_one_basis})
    return log


def state_on(log: list[dict], day: date) -> dict:
    """What a walk knew on `day`: {"accepted": the last accepted count, "pending": the count waiting,
    if one is}. Only log entries dated on or before the day are read."""
    accepted = pending = None
    for entry in log:
        if entry["day"] > day:
            break
        if entry["what"] == "accepted":
            accepted, pending = entry["count"], None
        else:
            pending = entry["count"]
    return {"accepted": accepted, "pending": pending}


def count_on(log: list[dict], sources: dict, day: date) -> dict:
    """The share count a rule gives on `day`: {"count", "how", "pending", "why"}.

    The newest count public on the day, where the walk has accepted it and it is no more than 200
    days old (how: AS_THE_RULE_STANDS). Where the newest is pending, the last accepted count while
    that is no more than 200 days old (how: THE_LAST_ACCEPTED). Otherwise no count, with why."""
    newest = share_counts.newest_of(_order(sources), day)
    if newest is None:
        return {"count": None, "how": None, "pending": None, "why": "no count filed by the day under either source"}
    state = state_on(log, day)
    if same(state["accepted"], newest):
        if newest["age_days"] > MAX_AGE_DAYS:
            return {"count": None, "how": None, "pending": None, "why": f"the newest count is over {MAX_AGE_DAYS} days old"}
        return {"count": newest, "how": AS_THE_RULE_STANDS, "pending": None, "why": None}
    if not same(state["pending"], newest):
        raise AssertionError(f"the newest count on {day} is neither accepted nor pending in the walk")
    last = state["accepted"]
    age = (day - last["on"]).days
    if age > MAX_AGE_DAYS:
        return {"count": None, "how": None, "pending": state["pending"],
                "why": f"the newest count is pending and the last accepted count is over {MAX_AGE_DAYS} days old"}
    return {"count": {**last, "age_days": age}, "how": THE_LAST_ACCEPTED, "pending": state["pending"], "why": None}


def jumps(sources: dict, splits: list[tuple[date, float]]) -> list[int]:
    """Where in candidates(sources) a count is far from the count BEFORE it, on one share basis.
    For scoring: a rule compares with the last accepted count, not the count before."""
    counts = candidates(sources)
    return [i for i in range(1, len(counts))
            if far(ratio(counts[i], counts[i - 1], sources, splits, max(counts[i]["filed"], counts[i - 1]["filed"])))]


def labels(sources: dict, splits: list[tuple[date, float]]) -> list[str]:
    """One label for each of candidates(sources), FOR SCORING ONLY: it reads later counts.

    A JUMP is a count far from the count before it (on one share basis; jumps). Jumps are read in pairs:
      a jump whose NEXT jump brings the count back within 2x of the count before the first
            -> the counts between are an excursion that came back. One count: L_SPIKE. Several:
               L_LASTING_ERROR, each of them. The count that came back: L_BACK.
      a jump with no such way back
            -> L_NEW_LEVEL where the count after it is near it; L_FAR_BOTH where the count after
               it is a jump too; L_LAST where it is the company's last count."""
    counts = candidates(sources)
    if not counts:
        return []

    def between(i: int, j: int) -> float:
        return ratio(counts[i], counts[j], sources, splits, max(counts[i]["filed"], counts[j]["filed"]))

    out = [L_FIRST] + [L_NEAR] * (len(counts) - 1)
    at = jumps(sources, splits)
    k = 0
    while k < len(at):
        i = at[k]
        following = at[k + 1] if k + 1 < len(at) else None
        if following is not None and not far(between(following, i - 1)):
            for inside in range(i, following):
                out[inside] = L_SPIKE if following - i == 1 else L_LASTING_ERROR
            out[following] = L_BACK
            k += 2
            continue
        out[i] = L_LAST if i + 1 == len(counts) else L_FAR_BOTH if following == i + 1 else L_NEW_LEVEL
        k += 1
    return out
