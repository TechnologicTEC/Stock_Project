"""
The lab's market cap on a day (plan task 2.11; registry phase_1_decisions,
share_count_rule: the owner's rule of 5 Dec 2026).

The share count is the newer of the cover-page count and the engine's tag, no
more than 200 days old, with its source on every row. No fallback: the
quarter's average did not meet his condition. The count is scaled by any split
between the day it describes and the as-of day (Phase 0's correction, kept),
and multiplied by the close as traded.

Phase 0's version (research/lab0/market_cap.py) stands beside it, unchanged:
the 2016-2021 test is registered on it.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.lab import market_cap


def _count(on, value, filed):
    return {"on": date.fromisoformat(on), "filed": date.fromisoformat(filed), "value": float(value)}


WALMART_ENGINE_TAG = [_count("2012-01-31", 3418000000, "2012-03-27")]
WALMART_COVER = [_count("2023-11-29", 2692233019, "2023-12-01"), _count("2024-03-13", 8058048674, "2024-03-15")]
WALMART_SPLIT = [(date(2024, 2, 26), 3.0)]                      # three for one


def test_walmart_on_1_june_2024_no_longer_uses_a_2012_count():
    got = market_cap.on_day(cover_page=WALMART_COVER, engine_tag=WALMART_ENGINE_TAG, as_of=date(2024, 5, 31),
                            raw_close=65.76, splits=WALMART_SPLIT)

    assert (got["source"], got["counted_on"], got["age_days"]) == ("cover page", date(2024, 3, 13), 79)
    assert got["shares"] == 8058048674 and got["split_since_the_count"] == 1.0
    assert got["market_cap"] == pytest.approx(65.76 * 8058048674)


def test_a_split_between_the_counts_day_and_the_as_of_day_scales_the_count():
    # 27 February 2024: the newest count describes 29 November 2023, before the three-for-one split of
    # 26 February. The split was public on the day, so the count is scaled by it (Phase 0's rule, kept).
    got = market_cap.on_day(cover_page=WALMART_COVER, engine_tag=WALMART_ENGINE_TAG, as_of=date(2024, 2, 27),
                            raw_close=59.60, splits=WALMART_SPLIT)

    assert (got["counted_on"], got["split_since_the_count"]) == (date(2023, 11, 29), 3.0)
    assert got["shares"] == pytest.approx(3 * 2692233019)
    assert got["market_cap"] == pytest.approx(59.60 * 3 * 2692233019)


def test_a_split_after_the_as_of_day_changes_nothing():
    got = market_cap.on_day(cover_page=WALMART_COVER, engine_tag=WALMART_ENGINE_TAG, as_of=date(2024, 1, 31),
                            raw_close=165.59, splits=WALMART_SPLIT)

    assert got["split_since_the_count"] == 1.0
    assert got["market_cap"] == pytest.approx(165.59 * 2692233019)


def test_the_newer_of_the_two_counts_is_used_and_its_source_recorded():
    cover = [_count("2024-01-26", 101, "2024-02-02")]
    engine = [_count("2024-03-31", 100, "2024-05-02")]

    got = market_cap.on_day(cover_page=cover, engine_tag=engine, as_of=date(2024, 6, 1), raw_close=10.0, splits=[])

    assert (got["source"], got["shares"], got["market_cap"]) == ("engine tag", 100, 1000.0)


def test_a_count_over_200_days_old_gives_no_market_cap_and_says_why():
    got = market_cap.on_day(cover_page=[], engine_tag=WALMART_ENGINE_TAG, as_of=date(2024, 5, 31), raw_close=65.76, splits=[])

    assert got["market_cap"] is None
    assert got["why"] == "the newest count is over 200 days old"


def test_a_count_exactly_200_days_old_is_used():
    count = [_count("2023-11-13", 100, "2023-11-20")]

    assert market_cap.on_day(cover_page=count, engine_tag=[], as_of=date(2024, 5, 31), raw_close=1.0, splits=[])["market_cap"] == 100.0
    assert market_cap.on_day(cover_page=count, engine_tag=[], as_of=date(2024, 6, 1), raw_close=1.0, splits=[])["market_cap"] is None


def test_no_count_under_either_source_gives_no_market_cap_and_says_why():
    got = market_cap.on_day(cover_page=[], engine_tag=[], as_of=date(2024, 5, 31), raw_close=65.76, splits=[])

    assert (got["market_cap"], got["why"]) == (None, "no count filed by the day under either source")


def test_no_close_on_the_day_gives_no_market_cap_and_says_why():
    got = market_cap.on_day(cover_page=WALMART_COVER, engine_tag=[], as_of=date(2024, 5, 31), raw_close=None, splits=[])

    assert (got["market_cap"], got["why"]) == (None, "no close on the day")


def test_there_is_no_fallback_to_an_average():
    # The owner's condition (within 2% of a real count on 90% of name-dates) was not met: 87.51%.
    assert market_cap.SOURCES == ("cover page", "engine tag")
    assert market_cap.MAX_AGE_DAYS == 200


# --- a count filed on the after-split basis for a day before the split (5 Dec 2026) ----------------
#
# Alphabet split 20 for 1 on 18 July 2022. Its report for 30 June 2022, filed 26 July, gives the count
# for 30 June on the basis AFTER the split: 13,078 million, against 655 million three months before.
# Scaling a count by every split after the day it describes then counts that split twice.

ALPHABET_SPLIT = [(date(2022, 7, 18), 20.0)]
BEFORE_IT = _count("2022-03-31", 655_000_000, "2022-04-27")
ON_THE_NEW_BASIS = _count("2022-06-30", 13_078_000_000, "2022-07-26")


def test_a_split_the_count_already_stands_on_is_not_applied_again():
    got = market_cap.split_scaling(ON_THE_NEW_BASIS, BEFORE_IT, ALPHABET_SPLIT, date(2022, 8, 31))

    assert got == {"factor": 1.0, "already_in_the_count": [date(2022, 7, 18)]}


def test_a_count_still_on_the_old_basis_when_filed_after_the_split_is_scaled():
    old_basis = _count("2022-06-30", 654_000_000, "2022-07-26")

    got = market_cap.split_scaling(old_basis, BEFORE_IT, ALPHABET_SPLIT, date(2022, 8, 31))

    assert got == {"factor": 20.0, "already_in_the_count": []}


def test_a_split_after_the_count_was_filed_is_always_applied():
    # Nobody could have restated a count for a split that had not happened when it was filed.
    filed_before_the_split = _count("2022-06-30", 13_078_000_000, "2022-07-15")

    got = market_cap.split_scaling(filed_before_the_split, BEFORE_IT, ALPHABET_SPLIT, date(2022, 8, 31))

    assert got == {"factor": 20.0, "already_in_the_count": []}


def test_with_no_count_before_it_the_registered_scaling_stands():
    got = market_cap.split_scaling(ON_THE_NEW_BASIS, None, ALPHABET_SPLIT, date(2022, 8, 31))

    assert got == {"factor": 20.0, "already_in_the_count": []}


def test_a_split_after_the_as_of_day_is_never_applied():
    got = market_cap.split_scaling(BEFORE_IT, None, ALPHABET_SPLIT, date(2022, 5, 31))

    assert got == {"factor": 1.0, "already_in_the_count": []}


def test_the_count_before_a_count_is_the_one_describing_the_day_before_it_in_the_same_series():
    series = [ON_THE_NEW_BASIS, _count("2021-12-31", 662_000_000, "2022-02-02"), BEFORE_IT]

    assert market_cap.count_before(ON_THE_NEW_BASIS, series) == BEFORE_IT
    assert market_cap.count_before(_count("2021-12-31", 662_000_000, "2022-02-02"), series) is None


def test_the_market_cap_does_not_count_alphabets_split_twice():
    got = market_cap.on_day(cover_page=[], engine_tag=[BEFORE_IT, ON_THE_NEW_BASIS], as_of=date(2022, 8, 31),
                            raw_close=109.15, splits=ALPHABET_SPLIT)

    assert got["split_since_the_count"] == 1.0
    assert got["market_cap"] == pytest.approx(109.15 * 13_078_000_000)


def test_phase_0s_correction_with_the_fixed_scaling_gives_one_for_alphabet_where_the_registered_one_gave_twenty():
    from research.lab0 import market_cap as phase0

    shares = [{"end": "2022-03-31", "filed": "2022-04-27", "value": 655_000_000.0},
              {"end": "2022-06-30", "filed": "2022-07-26", "value": 13_078_000_000.0}]
    given = dict(raw_close=109.15, engine_close=109.15)

    registered = phase0.correction(shares, date(2022, 8, 31), ALPHABET_SPLIT, **given)
    fixed = market_cap.phase0_correction_fixed(shares, date(2022, 8, 31), ALPHABET_SPLIT, **given)

    assert registered["k"] == pytest.approx(20.0) and fixed["k"] == pytest.approx(1.0)
    assert fixed["split_already_in_the_count"] == [date(2022, 7, 18)]
    assert {k: v for k, v in fixed.items() if k not in ("k", "split_since_share_date", "split_already_in_the_count")} == \
           {k: v for k, v in registered.items() if k not in ("k", "split_since_share_date")}


def test_where_no_split_falls_between_a_counts_day_and_its_filing_the_fixed_correction_is_the_registered_one():
    from research.lab0 import market_cap as phase0

    shares = [{"end": "2022-03-31", "filed": "2022-04-27", "value": 655_000_000.0}]
    given = dict(raw_close=109.15, engine_close=5.4575)

    registered = phase0.correction(shares, date(2022, 8, 31), ALPHABET_SPLIT, **given)
    fixed = market_cap.phase0_correction_fixed(shares, date(2022, 8, 31), ALPHABET_SPLIT, **given)

    assert fixed["k"] == registered["k"] == pytest.approx(400.0)


def test_the_two_sources_are_read_from_a_companys_facts_the_engine_tag_by_the_engines_own_function():
    facts = {"facts": {
        "dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [
            {"end": "2024-03-13", "val": 8058048674, "filed": "2024-03-15", "form": "10-K"}]}}},
        "us-gaap": {"CommonStockSharesOutstanding": {"units": {"shares": [
            {"end": "2012-01-31", "val": 3418000000, "filed": "2012-03-27", "form": "10-K"}]}}}}}

    got = market_cap.counts_from(facts)

    assert got == {"cover page": [_count("2024-03-13", 8058048674, "2024-03-15")],
                   "engine tag": [_count("2012-01-31", 3418000000, "2012-03-27")]}
