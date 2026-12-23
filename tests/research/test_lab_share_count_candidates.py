"""
Three CANDIDATE rules for accepting a new share-count level (the owner, 5 Dec 2026,
about 4:50pm NZ; registry phase_1_decisions, share_count_acceptance). They are
to be MEASURED. None is adopted, and nothing in the lab uses them.

  A  a jump is accepted once the other source agrees with it
  B  a jump is accepted once the company's next count confirms it
  C  the owner's: a count that jumps beyond 2x or 0.5x of the last accepted count
     is pending; until accepted, the last accepted count is used (still within
     200 days); accepted at once if a known split explains it or the other
     source agrees on that date; otherwise accepted when the next filing
     repeats it, unless the other source contradicts it

His condition on all three: no rule may use information from after the as-of
date. So a rule is walked by the day each count was FILED, and what it says on
a day must not change when later filings are added.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.lab import share_count_candidates as rules


def _count(on, value, filed):
    return {"on": date.fromisoformat(on), "filed": date.fromisoformat(filed), "value": float(value)}


def _sources(cover=(), engine=()):
    return {"cover page": list(cover), "engine tag": list(engine)}


def _is(count, source, on):
    return count is not None and (count["source"], count["on"]) == (source, date.fromisoformat(on))


JAN = _count("2019-01-25", 100_000_000, "2019-01-28")
APR_LEVEL = _count("2019-04-25", 101_000_000, "2019-04-27")
APR_JUMP = _count("2019-04-25", 250_000_000, "2019-04-27")
JUL_JUMP = _count("2019-07-25", 251_000_000, "2019-07-27")
OCT_JUMP = _count("2019-10-25", 252_000_000, "2019-10-27")
APR_WRONG = _count("2019-04-25", 100_000_000_000, "2019-04-27")           # a thousand times the count before
JUL_WRONG = _count("2019-07-25", 101_000_000_000, "2019-07-27")
JUL_BACK = _count("2019-07-25", 101_000_000, "2019-07-27")

ALL = pytest.mark.parametrize("rule", rules.RULES)


# --- far, and the counts in the order they became the rule's count -----------------------------------------

def test_far_is_beyond_two_times_or_under_a_half():
    assert rules.far(2.01) is True and rules.far(0.49) is True
    assert rules.far(2.0) is False and rules.far(0.5) is False and rules.far(1.0) is False


def test_the_candidates_are_the_counts_in_the_order_each_became_the_rules_count():
    # The engine's tag for 31 March is filed with the cover count for 25 April: the cover count is the newer.
    sources = _sources(cover=[JAN, APR_LEVEL], engine=[_count("2019-03-31", 100_500_000, "2019-04-27")])

    got = rules.candidates(sources)

    assert [(c["source"], c["on"], c["filed"], c["value"]) for c in got] == [
        ("cover page", date(2019, 1, 25), date(2019, 1, 28), 100_000_000.0),
        ("cover page", date(2019, 4, 25), date(2019, 4, 27), 101_000_000.0)]


# --- what all three rules share --------------------------------------------------------------------------------

@ALL
def test_the_first_count_is_taken_as_it_is(rule):
    log = rules.walk(_sources(cover=[JAN]), [], rule)

    assert [(e["day"], e["what"], e["why"]) for e in log] == [(date(2019, 1, 28), "accepted", "the first count")]
    assert _is(rules.state_on(log, date(2019, 1, 28))["accepted"], "cover page", "2019-01-25")
    assert rules.state_on(log, date(2019, 1, 27)) == {"accepted": None, "pending": None}


@ALL
def test_a_count_near_the_last_accepted_one_is_accepted_the_day_it_is_filed(rule):
    log = rules.walk(_sources(cover=[JAN, APR_LEVEL]), [], rule)

    assert _is(rules.state_on(log, date(2019, 4, 26))["accepted"], "cover page", "2019-01-25")
    state = rules.state_on(log, date(2019, 4, 27))
    assert _is(state["accepted"], "cover page", "2019-04-25") and state["pending"] is None


@ALL
def test_a_spike_is_never_accepted_and_the_count_after_it_is(rule):
    sources = _sources(cover=[JAN, APR_WRONG, JUL_BACK])
    log = rules.walk(sources, [], rule)

    during = rules.state_on(log, date(2019, 5, 31))
    assert _is(during["accepted"], "cover page", "2019-01-25") and _is(during["pending"], "cover page", "2019-04-25")
    after = rules.state_on(log, date(2019, 7, 27))
    assert _is(after["accepted"], "cover page", "2019-07-25") and after["pending"] is None
    assert not any(e["what"] == "accepted" and e["count"]["value"] == APR_WRONG["value"] for e in log)


@ALL
def test_while_a_count_is_pending_the_last_accepted_count_is_used(rule):
    sources = _sources(cover=[JAN, APR_WRONG, JUL_BACK])
    log = rules.walk(sources, [], rule)

    got = rules.count_on(log, sources, date(2019, 5, 31))

    assert got["how"] == rules.THE_LAST_ACCEPTED
    assert _is(got["count"], "cover page", "2019-01-25") and got["count"]["age_days"] == 126
    assert _is(got["pending"], "cover page", "2019-04-25")


@ALL
def test_the_last_accepted_count_is_not_used_once_it_is_over_200_days_old(rule):
    sources = _sources(cover=[JAN, APR_WRONG])
    log = rules.walk(sources, [], rule)

    assert rules.count_on(log, sources, date(2019, 8, 13))["count"] is not None           # 200 days
    got = rules.count_on(log, sources, date(2019, 8, 14))                                 # 201 days

    assert got["count"] is None and got["how"] is None
    assert got["why"] == "the newest count is pending and the last accepted count is over 200 days old"


@ALL
def test_an_accepted_count_is_used_as_the_rule_stands_today(rule):
    sources = _sources(cover=[JAN, APR_LEVEL])
    log = rules.walk(sources, [], rule)

    got = rules.count_on(log, sources, date(2019, 5, 31))
    assert got["how"] == rules.AS_THE_RULE_STANDS and _is(got["count"], "cover page", "2019-04-25")
    old = rules.count_on(log, sources, date(2019, 12, 31))
    assert old["count"] is None and old["why"] == "the newest count is over 200 days old"
    assert rules.count_on(log, sources, date(2019, 1, 1)) == {"count": None, "how": None, "pending": None,
                                                             "why": "no count filed by the day under either source"}


@ALL
def test_a_jump_that_a_known_split_explains_is_accepted_at_once(rule):
    doubled = _count("2019-04-25", 200_500_000, "2019-04-27")
    log = rules.walk(_sources(cover=[JAN, doubled]), [(date(2019, 3, 1), 2.0)], rule)

    assert (log[-1]["day"], log[-1]["what"], log[-1]["why"]) == (date(2019, 4, 27), "accepted", "a known split explains the jump")


@ALL
def test_the_same_jump_with_no_known_split_is_pending(rule):
    doubled = _count("2019-04-25", 200_500_000, "2019-04-27")
    log = rules.walk(_sources(cover=[JAN, doubled]), [], rule)

    assert (log[-1]["what"], log[-1]["why"]) == ("pending", "far from the last accepted count")
    assert log[-1]["ratio"] == pytest.approx(2.005)


@ALL
def test_a_count_filed_on_the_new_basis_for_a_day_before_the_split_is_not_a_jump(rule):
    # Sherwin-Williams, 31 March 2021: three for one on 1 April, the count for 31 March filed on 28 April.
    tripled = _count("2019-03-31", 300_000_000, "2019-04-28")
    after = _count("2019-06-30", 301_000_000, "2019-07-27")
    log = rules.walk(_sources(cover=[JAN, tripled, after]), [(date(2019, 4, 1), 3.0)], rule)

    assert [e["what"] for e in log] == ["accepted", "accepted", "accepted"]
    assert log[1]["why"] == "a known split explains the jump" and log[2]["why"] == "near the last accepted count"


@ALL
def test_a_count_of_zero_is_far_from_every_other_count(rule):
    zero = _count("2019-04-25", 0, "2019-04-27")
    log = rules.walk(_sources(cover=[JAN, zero, JUL_BACK]), [], rule)

    assert [e["what"] for e in log] == ["accepted", "pending", "accepted"]
    assert rules.ratio({**JAN, "source": "cover page"}, {**zero, "source": "cover page"},
                       _sources(cover=[JAN, zero]), [], date(2019, 4, 27)) == float("inf")


# --- the other source ------------------------------------------------------------------------------------------

def test_the_other_source_is_its_newest_count_public_on_the_day():
    sources = _sources(cover=[JAN, APR_JUMP], engine=[_count("2018-12-31", 100_000_000, "2019-01-28"),
                                                    _count("2019-03-31", 249_000_000, "2019-04-27")])
    count = {**APR_JUMP, "source": "cover page"}

    assert _is(rules.other_source(count, sources, date(2019, 4, 27)), "engine tag", "2019-03-31")
    assert _is(rules.other_source(count, sources, date(2019, 4, 26)), "engine tag", "2018-12-31")


def test_another_source_describing_a_day_over_200_days_from_the_counts_is_no_witness():
    sources = _sources(cover=[JAN, APR_JUMP], engine=[_count("2018-10-06", 250_000_000, "2018-11-01")])   # 201 days before
    in_time = _sources(cover=[JAN, APR_JUMP], engine=[_count("2018-10-07", 250_000_000, "2018-11-01")])   # 200 days before

    assert _is(rules.other_source({**APR_JUMP, "source": "cover page"}, in_time, date(2019, 4, 27)), "engine tag", "2018-10-07")
    assert rules.other_source({**APR_JUMP, "source": "cover page"}, sources, date(2019, 4, 27)) is None
    assert rules.other_source({**APR_JUMP, "source": "cover page"}, _sources(cover=[JAN, APR_JUMP]), date(2019, 4, 27)) is None


# --- rule A: accepted once the other source agrees ---------------------------------------------------------------

def test_rule_a_accepts_a_jump_on_the_day_the_other_source_agrees_and_not_before():
    engine = [_count("2018-12-31", 100_000_000, "2019-01-28"), _count("2019-03-31", 100_000_000, "2019-04-27"),
              _count("2019-06-30", 250_000_000, "2019-07-27")]
    log = rules.walk(_sources(cover=[JAN, APR_JUMP, JUL_JUMP], engine=engine), [], "A")

    waiting = rules.state_on(log, date(2019, 7, 26))
    assert _is(waiting["accepted"], "cover page", "2019-01-25") and _is(waiting["pending"], "cover page", "2019-04-25")
    assert (log[-1]["day"], log[-1]["what"], log[-1]["why"]) == (date(2019, 7, 27), "accepted", "the other source agrees")
    assert _is(log[-1]["count"], "cover page", "2019-07-25")


def test_rule_a_accepts_a_pending_count_when_the_other_source_comes_to_agree_between_two_counts():
    late = _count("2019-04-20", 249_000_000, "2019-05-10")                # the engine's tag, filed after the cover count
    log = rules.walk(_sources(cover=[JAN, APR_JUMP], engine=[late]), [], "A")

    assert [(e["day"], e["what"]) for e in log] == [(date(2019, 1, 28), "accepted"), (date(2019, 4, 27), "pending"),
                                                    (date(2019, 5, 10), "accepted")]
    assert _is(log[-1]["count"], "cover page", "2019-04-25") and log[-1]["why"] == "the other source agrees"


def test_rule_a_never_accepts_a_jump_where_there_is_only_one_source():
    sources = _sources(cover=[JAN, APR_JUMP, JUL_JUMP, OCT_JUMP])
    log = rules.walk(sources, [], "A")

    state = rules.state_on(log, date(2019, 10, 27))
    assert _is(state["accepted"], "cover page", "2019-01-25") and _is(state["pending"], "cover page", "2019-10-25")
    assert rules.count_on(log, sources, date(2019, 10, 31))["count"] is None


# --- rule B: accepted once the company's next count confirms it ---------------------------------------------------

def test_rule_b_accepts_a_jump_the_day_the_next_count_confirms_it_and_not_before():
    log = rules.walk(_sources(cover=[JAN, APR_JUMP, JUL_JUMP]), [], "B")

    waiting = rules.state_on(log, date(2019, 7, 26))
    assert _is(waiting["accepted"], "cover page", "2019-01-25") and _is(waiting["pending"], "cover page", "2019-04-25")
    assert (log[-1]["day"], log[-1]["what"], log[-1]["why"]) == (date(2019, 7, 27), "accepted", "it repeats the pending count")
    assert _is(log[-1]["count"], "cover page", "2019-07-25")


def test_rule_b_accepts_an_error_that_is_repeated_and_then_holds_back_the_right_count():
    # Garmin's shape: a count a thousand times too large, repeated in the next filing.
    right_again = _count("2020-02-17", 100_000_000, "2020-02-19")
    confirmed = _count("2020-04-25", 100_500_000, "2020-04-27")
    engine = [_count("2019-06-30", 101_000_000, "2019-07-27")]
    log = rules.walk(_sources(cover=[JAN, APR_WRONG, JUL_WRONG, right_again, confirmed], engine=engine), [], "B")

    assert [(e["day"], e["what"]) for e in log] == [
        (date(2019, 1, 28), "accepted"), (date(2019, 4, 27), "pending"), (date(2019, 7, 27), "accepted"),
        (date(2020, 2, 19), "pending"), (date(2020, 4, 27), "accepted")]
    assert log[2]["count"]["value"] == JUL_WRONG["value"]


# --- rule C: the owner's ----------------------------------------------------------------------------------------------

def test_rule_c_accepts_a_jump_at_once_when_the_other_source_agrees_on_that_date():
    engine = [_count("2018-12-31", 100_000_000, "2019-01-28"), _count("2019-03-31", 249_000_000, "2019-04-27")]
    log = rules.walk(_sources(cover=[JAN, APR_JUMP], engine=engine), [], "C")

    assert (log[-1]["day"], log[-1]["what"], log[-1]["why"]) == (date(2019, 4, 27), "accepted", "the other source agrees on that date")


def test_rule_c_accepts_a_jump_when_the_next_filing_repeats_it_and_there_is_no_other_source():
    log = rules.walk(_sources(cover=[JAN, APR_JUMP, JUL_JUMP]), [], "C")

    assert [(e["day"], e["what"]) for e in log] == [(date(2019, 1, 28), "accepted"), (date(2019, 4, 27), "pending"),
                                                    (date(2019, 7, 27), "accepted")]
    assert log[-1]["why"] == "the next filing repeats it and the other source does not contradict it"


def test_rule_c_does_not_accept_a_repeated_jump_that_the_other_source_contradicts():
    engine = [_count("2018-12-31", 100_000_000, "2019-01-28"), _count("2019-03-31", 100_000_000, "2019-04-27"),
              _count("2019-06-30", 101_000_000, "2019-07-27")]
    sources = _sources(cover=[JAN, APR_WRONG, JUL_WRONG], engine=engine)
    log = rules.walk(sources, [], "C")

    assert (log[-1]["day"], log[-1]["what"]) == (date(2019, 7, 27), "pending")
    assert log[-1]["why"] == "the next filing repeats it, but the other source contradicts it"
    state = rules.state_on(log, date(2019, 7, 31))
    assert _is(state["accepted"], "cover page", "2019-01-25") and _is(state["pending"], "cover page", "2019-07-25")
    assert _is(rules.count_on(log, sources, date(2019, 7, 31))["count"], "cover page", "2019-01-25")


def test_rule_c_is_not_stopped_by_another_source_that_is_too_old_to_be_a_witness():
    engine = [_count("2012-01-31", 100_000_000, "2012-03-27")]
    log = rules.walk(_sources(cover=[JAN, APR_JUMP, JUL_JUMP], engine=engine), [], "C")

    assert (log[-1]["day"], log[-1]["what"]) == (date(2019, 7, 27), "accepted")


def test_rule_c_does_not_take_a_second_jump_as_a_repeat_of_the_first():
    elsewhere = _count("2019-07-25", 900_000_000, "2019-07-27")           # far from the last accepted AND from the pending
    log = rules.walk(_sources(cover=[JAN, APR_JUMP, elsewhere]), [], "C")

    assert (log[-1]["what"], log[-1]["why"]) == ("pending", "far from the last accepted count")


# --- the owner's change to rule C (5 Dec 2026, about 6:10pm NZ): a shell company's first real count ----------------------
#     "After a company-number change, or a shell company's first real count, accept the first count at once."
#     A walk is one company number's counts, so its first count is the first after a change of number.

SHELL = _count("2019-01-25", 100, "2019-01-28")                         # a new holding company before it holds anything
FIRST_REAL = _count("2019-04-25", 551_000_000, "2019-04-27")


def test_after_a_shell_companys_count_the_first_real_count_is_accepted_at_once():
    log = rules.walk(_sources(cover=[SHELL, FIRST_REAL]), [], "C", shell_under=100_000)

    assert (log[-1]["day"], log[-1]["what"], log[-1]["why"]) == (date(2019, 4, 27), "accepted",
                                                               "the last accepted count was a shell company's")
    assert _is(log[-1]["count"], "cover page", "2019-04-25")


def test_without_the_change_the_first_real_count_after_a_shells_waits():
    log = rules.walk(_sources(cover=[SHELL, FIRST_REAL]), [], "C")

    assert (log[-1]["what"], log[-1]["why"]) == ("pending", "far from the last accepted count")


def test_a_shells_count_is_one_under_the_line_and_not_one_on_it():
    just_under = _count("2019-01-25", 99_999, "2019-01-28")
    on_the_line = _count("2019-01-25", 100_000, "2019-01-28")

    assert rules.walk(_sources(cover=[just_under, FIRST_REAL]), [], "C", shell_under=100_000)[-1]["what"] == "accepted"
    assert rules.walk(_sources(cover=[on_the_line, FIRST_REAL]), [], "C", shell_under=100_000)[-1]["what"] == "pending"


def test_the_change_does_not_let_a_repeated_error_through_where_the_other_source_contradicts_it():
    engine = [_count("2018-12-31", 100_000_000, "2019-01-28"), _count("2019-03-31", 100_000_000, "2019-04-27"),
              _count("2019-06-30", 101_000_000, "2019-07-27")]
    log = rules.walk(_sources(cover=[JAN, APR_WRONG, JUL_WRONG], engine=engine), [], "C", shell_under=100_000)

    assert [e["what"] for e in log] == ["accepted", "pending", "pending"]


def test_a_count_that_falls_to_a_shells_size_still_waits():
    # The other way round is not the change: a real company whose count drops to 100 is a jump like any other.
    log = rules.walk(_sources(cover=[JAN, _count("2019-04-25", 100, "2019-04-27")]), [], "C", shell_under=100_000)

    assert log[-1]["what"] == "pending"


@ALL
def test_with_the_change_a_rule_still_uses_nothing_filed_after_the_day(rule):
    sources = _sources(cover=[SHELL] + TRICKY_COVER[1:], engine=TRICKY_ENGINE)
    full = rules.walk(sources, TRICKY_SPLITS, rule, shell_under=100_000)
    assert "the last accepted count was a shell company's" in {entry["why"] for entry in full}

    for day in sorted({c["filed"] for series in sources.values() for c in series}):
        seen = {source: [c for c in series if c["filed"] <= day] for source, series in sources.items()}
        then = rules.walk(seen, [s for s in TRICKY_SPLITS if s[0] <= day], rule, shell_under=100_000)

        assert rules.state_on(then, day) == rules.state_on(full, day), f"rule {rule} on {day}"


# --- the owner, 5 Dec 2026, about 7:25pm NZ: "A zero count is no count: never accepted, never the reference" ----------

def test_a_zero_count_is_left_out_of_a_companys_counts_and_nothing_else_is():
    zero = _count("2019-04-25", 0, "2019-04-27")
    sources = _sources(cover=[JAN, zero, JUL_BACK], engine=[_count("2019-03-31", 0, "2019-04-27"), _count("2019-06-30", 5, "2019-07-27")])

    got = rules.without_zero_counts(sources)

    assert got == {"cover page": [JAN, JUL_BACK], "engine tag": [_count("2019-06-30", 5, "2019-07-27")]}
    assert len(sources["cover page"]) == 3, "what is handed in is not changed"


def test_with_zero_counts_left_out_the_count_before_stays_in_use_and_is_what_the_next_is_checked_against():
    zero = _count("2019-04-25", 0, "2019-04-27")
    far_from_january = _count("2019-07-25", 250_000_000, "2019-07-27")
    sources = rules.without_zero_counts(_sources(cover=[JAN, zero, far_from_january]))
    log = rules.walk(sources, [], "C", shell_under=100_000)

    assert [(e["day"], e["what"]) for e in log] == [(date(2019, 1, 28), "accepted"), (date(2019, 7, 27), "pending")]
    in_may = rules.count_on(log, sources, date(2019, 5, 31))
    assert in_may["how"] == rules.AS_THE_RULE_STANDS and _is(in_may["count"], "cover page", "2019-01-25")


def test_a_company_whose_first_count_is_zero_starts_at_its_first_real_count():
    sources = rules.without_zero_counts(_sources(cover=[_count("2019-01-25", 0, "2019-01-28"), APR_JUMP]))
    log = rules.walk(sources, [], "C", shell_under=100_000)

    assert [(e["day"], e["what"], e["why"]) for e in log] == [(date(2019, 4, 27), "accepted", "the first count")]


# --- no rule uses anything filed after the day -------------------------------------------------------------------

TRICKY_COVER = [JAN, APR_WRONG, JUL_WRONG, _count("2019-10-25", 100_200_000, "2019-10-27"),
                _count("2020-02-17", 250_000_000, "2020-02-19"), _count("2020-04-25", 251_000_000, "2020-04-27"),
                _count("2020-07-25", 504_000_000, "2020-07-27"), _count("2020-10-25", 505_000_000, "2020-10-27")]
TRICKY_ENGINE = [_count("2018-12-31", 100_000_000, "2019-01-28"), _count("2019-06-30", 101_000_000, "2019-07-27"),
                 _count("2019-12-31", 249_000_000, "2020-02-19"), _count("2020-04-20", 251_000_000, "2020-05-15"),
                 _count("2020-09-30", 505_000_000, "2020-10-27")]
TRICKY_SPLITS = [(date(2020, 7, 1), 2.0)]


@ALL
def test_what_a_rule_says_on_a_day_does_not_change_when_later_filings_are_added(rule):
    sources = _sources(cover=TRICKY_COVER, engine=TRICKY_ENGINE)
    full = rules.walk(sources, TRICKY_SPLITS, rule)
    days = sorted({c["filed"] for series in sources.values() for c in series})
    assert len(days) >= 9
    assert {entry["what"] for entry in full} == {"accepted", "pending"}, "the example must make the rule wait at least once"

    for day in days:
        seen = {source: [c for c in series if c["filed"] <= day] for source, series in sources.items()}
        then = rules.walk(seen, [s for s in TRICKY_SPLITS if s[0] <= day], rule)

        assert rules.state_on(then, day) == rules.state_on(full, day), f"rule {rule} on {day}"
        assert rules.count_on(then, seen, day) == rules.count_on(full, sources, day), f"rule {rule} on {day}"


# --- the labels a rule is scored by: hindsight, never used by a rule ---------------------------------------------

def test_the_labels_tell_a_spike_a_lasting_error_and_a_new_level_apart_by_what_comes_after():
    values = [100, 101, 100_000, 102, 250, 251, 251_000, 252_000, 253, 600]
    cover = [_count(f"20{10 + i}-01-25", v * 1_000_000, f"20{10 + i}-01-28") for i, v in enumerate(values)]

    got = rules.labels(_sources(cover=cover), [])

    assert rules.jumps(_sources(cover=cover), []) == [2, 3, 4, 6, 8, 9]
    assert got == ["the first count", "near the count before", "a spike: one count that comes back",
                   "back at the earlier level", "a new level that lasts", "near the count before",
                   "a lasting error: several counts that come back", "a lasting error: several counts that come back",
                   "back at the earlier level", "far from the count before, and the last count"]


def test_a_count_far_from_both_its_neighbours_which_are_far_from_each_other_is_not_judged():
    cover = [_count(f"20{10 + i}-01-25", v, f"20{10 + i}-01-28") for i, v in enumerate([100, 5e9, 5e6, 5.1e6])]

    assert rules.labels(_sources(cover=cover), []) == [
        "the first count", "far from both its neighbours, which are far from each other", "a new level that lasts",
        "near the count before"]


def test_a_known_split_is_not_a_jump_in_the_labels():
    cover = [JAN, _count("2019-04-25", 200_500_000, "2019-04-27")]

    assert rules.labels(_sources(cover=cover), [(date(2019, 3, 1), 2.0)]) == ["the first count", "near the count before"]
