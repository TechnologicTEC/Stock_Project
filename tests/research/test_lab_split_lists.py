"""
Does the share count follow a factor in a split list? (registry phase-1.yaml,
P1-C2; the owner, 7 Dec 2026.)

The lab reads a split from the price series. Two events found on 5 Dec 2026
are not splits of the company's shares: the share count is the same before
and after. These are the rules that sort every event, fixed in the registry
before any count was read, and the rules for the opposite fault: a share
count that jumps by a split-like ratio with no event in the list.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.lab import split_lists


def _count(on, value, filed, **more):
    return {"on": date.fromisoformat(on), "filed": date.fromisoformat(filed), "value": float(value), **more}


E = date(2016, 5, 2)
# Community Health's cover-page counts as the changelog of 5 Dec 2026 gives them.
CYH = [_count("2016-02-12", 112762293, "2016-02-17"), _count("2016-04-28", 113754186, "2016-05-03"),
       _count("2016-07-27", 113636956, "2016-08-02")]


# --- BEFORE and AFTER ---------------------------------------------------------------------------------

def test_before_is_the_latest_count_filed_before_the_day_and_after_the_earliest_on_or_after_it():
    # The count for 28 April describes a day before the event but was FILED the day after it: it may
    # already stand on the new basis, so it is passed over for the count of February.
    before, after = split_lists.before_and_after(CYH, E)

    assert (before["on"], after["on"]) == (date(2016, 2, 12), date(2016, 7, 27))


def test_a_count_that_describes_the_day_itself_is_after():
    series = [_count("2016-03-31", 100, "2016-04-20"), _count("2016-05-02", 200, "2016-05-10")]

    before, after = split_lists.before_and_after(series, E)

    assert (before["value"], after["value"]) == (100, 200)


def test_a_count_more_than_200_days_from_the_day_is_no_count():
    old = [_count("2015-10-14", 100, "2015-10-20"), _count("2016-11-19", 200, "2016-11-25")]   # 201 days each side
    near = [_count("2015-10-15", 100, "2015-10-20"), _count("2016-11-18", 200, "2016-11-25")]  # 200 days each side

    assert split_lists.before_and_after(old, E) == (None, None)
    before, after = split_lists.before_and_after(near, E)
    assert (before["value"], after["value"]) == (100, 200)


def test_no_count_on_one_side():
    before, after = split_lists.before_and_after([_count("2016-07-27", 113636956, "2016-08-02")], E)

    assert before is None and after["value"] == 113636956


def test_an_average_is_before_when_its_quarter_ended_and_after_only_when_its_quarter_began_on_or_after_the_day():
    # The second quarter (1 April to 30 June, 91 days) holds the event inside it: it is neither. The
    # third quarter began on 1 July, after the event.
    averages = [_count("2016-03-31", 110, "2016-04-25", days=91), _count("2016-06-30", 70, "2016-07-25", days=91),
                _count("2016-09-30", 28, "2016-10-25", days=92)]

    before, after = split_lists.before_and_after(averages, E, averages=True)

    assert (before["on"], after["on"]) == (date(2016, 3, 31), date(2016, 9, 30))


# --- one source's verdict ------------------------------------------------------------------------------

def test_a_two_for_one_the_count_follows():
    got = split_lists.verdict(_count("2024-01-31", 100, "2024-02-10"), _count("2024-04-30", 201, "2024-05-10"), 2.0)

    assert got["verdict"] == split_lists.FOLLOWS and got["ratio"] == pytest.approx(2.01)


def test_community_health_the_count_does_not_follow_a_factor_of_a_quarter():
    before, after = split_lists.before_and_after(CYH, E)

    got = split_lists.verdict(before, after, 0.25)

    assert got["verdict"] == split_lists.DOES_NOT_FOLLOW and got["ratio"] == pytest.approx(113636956 / 112762293)


def test_a_count_that_moved_by_something_else_is_neither():
    got = split_lists.verdict(_count("2024-01-31", 100, "2024-02-10"), _count("2024-04-30", 150, "2024-05-10"), 2.0)

    assert got["verdict"] == split_lists.NEITHER


def test_a_factor_strictly_between_0_8_and_1_25_is_too_close_whatever_the_counts_say():
    before, after = _count("2024-01-31", 100, "2024-02-10"), _count("2024-04-30", 97, "2024-05-10")

    assert split_lists.verdict(before, after, 0.97)["verdict"] == split_lists.TOO_CLOSE
    assert split_lists.verdict(None, None, 1.2)["verdict"] == split_lists.TOO_CLOSE
    # the two edges themselves are judged
    assert split_lists.verdict(before, _count("2024-04-30", 80, "2024-05-10"), 0.8)["verdict"] == split_lists.FOLLOWS
    assert split_lists.verdict(before, _count("2024-04-30", 125, "2024-05-10"), 1.25)["verdict"] == split_lists.FOLLOWS


def test_no_counts_on_either_side_is_no_counts():
    after = _count("2024-04-30", 200, "2024-05-10")

    assert split_lists.verdict(None, after, 2.0) == {"verdict": split_lists.NO_COUNTS, "ratio": None}
    assert split_lists.verdict(after, None, 2.0)["verdict"] == split_lists.NO_COUNTS


def test_within_20_percent_of_both_the_nearer_on_a_ratio_scale_decides():
    before = _count("2024-01-31", 100, "2024-02-10")

    assert split_lists.verdict(before, _count("2024-04-30", 110, "2024-05-10"), 1.3)["verdict"] == split_lists.DOES_NOT_FOLLOW
    assert split_lists.verdict(before, _count("2024-04-30", 120, "2024-05-10"), 1.3)["verdict"] == split_lists.FOLLOWS


def test_the_20_percent_is_of_the_factor_and_of_one():
    before = _count("2024-01-31", 100, "2024-02-10")

    assert split_lists.verdict(before, _count("2024-04-30", 240, "2024-05-10"), 2.0)["verdict"] == split_lists.FOLLOWS
    assert split_lists.verdict(before, _count("2024-04-30", 241, "2024-05-10"), 2.0)["verdict"] == split_lists.NEITHER
    assert split_lists.verdict(before, _count("2024-04-30", 120, "2024-05-10"), 4.0)["verdict"] == split_lists.DOES_NOT_FOLLOW
    assert split_lists.verdict(before, _count("2024-04-30", 121, "2024-05-10"), 4.0)["verdict"] == split_lists.NEITHER


def test_another_listed_event_between_the_two_counts_is_divided_out():
    # Two events between the counts, a two-for-one and a three-for-one: the count went up sixfold.
    before, after = _count("2024-01-31", 100, "2024-02-10"), _count("2024-10-31", 600, "2024-11-10")

    assert split_lists.verdict(before, after, 2.0)["verdict"] == split_lists.NEITHER
    got = split_lists.verdict(before, after, 2.0, others=3.0)
    assert got["verdict"] == split_lists.FOLLOWS and got["ratio"] == pytest.approx(2.0)


def test_the_other_events_between_two_counts():
    events = [(date(2024, 1, 31), 5.0), (date(2024, 3, 1), 2.0), (date(2024, 6, 3), 3.0), (date(2024, 10, 31), 4.0),
              (date(2024, 11, 1), 7.0)]
    before, after = _count("2024-01-31", 100, "2024-02-10"), _count("2024-10-31", 2400, "2024-11-10")

    # after the day BEFORE describes and on or before the day AFTER describes, less the event itself
    assert split_lists.others_between(events, date(2024, 3, 1), before, after) == pytest.approx(12.0)
    assert split_lists.others_between(events, date(2024, 3, 1), None, after) == 1.0


# --- the event's verdict -------------------------------------------------------------------------------

def test_the_events_verdict_is_the_sources_verdict_where_those_with_counts_agree():
    F, D, N, T = split_lists.FOLLOWS, split_lists.DOES_NOT_FOLLOW, split_lists.NO_COUNTS, split_lists.TOO_CLOSE

    assert split_lists.of_event({"cover page": F, "engine tag": F}) == F
    assert split_lists.of_event({"cover page": D, "engine tag": N}) == D
    assert split_lists.of_event({"cover page": N, "engine tag": N}) == N
    assert split_lists.of_event({}) == N
    assert split_lists.of_event({"cover page": F, "engine tag": D}) == split_lists.DISAGREE
    assert split_lists.of_event({"cover page": T, "engine tag": T}) == T


def test_what_goes_on_to_the_filings():
    assert not split_lists.goes_to_the_filings(split_lists.FOLLOWS, 2.0)
    assert split_lists.goes_to_the_filings(split_lists.FOLLOWS, 0.25)          # every fewer-shares event is read
    for other in (split_lists.DOES_NOT_FOLLOW, split_lists.NEITHER, split_lists.TOO_CLOSE, split_lists.NO_COUNTS,
                  split_lists.DISAGREE):
        assert split_lists.goes_to_the_filings(other, 2.0)


# --- the opposite fault: a split-like jump with no listed event ---------------------------------------------

def test_split_like_gives_the_nearest_of_his_ratios_and_how_far_off():
    assert split_lists.split_like(2.04) == {"nearest": 2.0, "off": pytest.approx(0.02), "band": "within 5%"}
    assert split_lists.split_like(0.26) == {"nearest": 0.25, "off": pytest.approx(0.04), "band": "within 5%"}
    assert split_lists.split_like(1.85)["band"] == "5 to 10%"
    assert split_lists.split_like(2.3) == {"nearest": 2.0, "off": pytest.approx(0.15), "band": "10 to 20%"}
    assert split_lists.split_like(0.1)["nearest"] == 0.1
    assert split_lists.split_like(1.0 / 3.0)["nearest"] == pytest.approx(1 / 3)


def test_a_ratio_more_than_20_percent_from_every_one_of_them_is_not_split_like():
    for ratio in (1.0, 1.5, 0.7, 7.0, 13.0, 0.07):
        assert split_lists.split_like(ratio) is None


FIRST_BAR, LAST_BAR = date(2016, 1, 4), date(2026, 11, 30)
DOUBLED = [_count("2017-12-31", 100, "2018-02-10"), _count("2018-03-31", 101, "2018-04-25"),
           _count("2018-06-30", 204, "2018-07-25"), _count("2018-09-30", 205, "2018-10-25")]


def test_a_count_that_doubles_with_no_event_in_the_list_is_an_unexplained_jump():
    got = split_lists.unexplained_jumps(DOUBLED, [], first_bar=FIRST_BAR, last_bar=LAST_BAR)

    assert len(got) == 1
    assert (got[0]["before"]["on"], got[0]["after"]["on"]) == (date(2018, 3, 31), date(2018, 6, 30))
    assert got[0]["ratio"] == pytest.approx(204 / 101) and got[0]["nearest"] == 2.0 and got[0]["band"] == "within 5%"


def test_a_listed_event_within_200_days_of_the_jump_explains_it_whatever_its_factor():
    inside = [(date(2018, 5, 15), 2.0)]
    just_inside = [(date(2017, 9, 12), 1.5)]          # 200 days before the earlier count's day
    just_outside = [(date(2017, 9, 11), 2.0)]         # 201 days before it
    after_it = [(date(2019, 1, 16), 2.0)]             # 200 days after the later count's day

    for events in (inside, just_inside, after_it):
        assert split_lists.unexplained_jumps(DOUBLED, events, first_bar=FIRST_BAR, last_bar=LAST_BAR) == []
    assert len(split_lists.unexplained_jumps(DOUBLED, just_outside, first_bar=FIRST_BAR, last_bar=LAST_BAR)) == 1


def test_a_jump_outside_the_keys_own_bars_is_not_listed_the_list_could_not_show_it():
    early = [_count("2014-03-31", 100, "2014-04-25"), _count("2014-06-30", 200, "2014-07-25")]

    assert split_lists.unexplained_jumps(early, [], first_bar=FIRST_BAR, last_bar=LAST_BAR) == []
    assert split_lists.unexplained_jumps(DOUBLED, [], first_bar=FIRST_BAR, last_bar=date(2018, 6, 29)) == []
    assert len(split_lists.unexplained_jumps(DOUBLED, [], first_bar=FIRST_BAR, last_bar=date(2018, 6, 30))) == 1


def test_a_jump_that_is_not_split_like_is_not_listed():
    grew = [_count("2018-03-31", 100, "2018-04-25"), _count("2018-06-30", 150, "2018-07-25"),
            _count("2018-09-30", 1050, "2018-10-25")]                     # 1.5 times, then 7 times

    assert split_lists.unexplained_jumps(grew, [], first_bar=FIRST_BAR, last_bar=LAST_BAR) == []


# --- the fix: what scales a share count (the owner's ruling of 7 Dec 2026) --------------------------------------

def _fix(day, count_scaling, price_series="as is"):
    return {"day": date.fromisoformat(day), "count_scaling": count_scaling, "price_series": price_series, "why": "a test"}


LISTED = [(date(2016, 5, 2), 0.25), (date(2018, 3, 1), 2.0), (date(2019, 6, 3), 0.4725)]


def test_a_spin_offs_factor_no_longer_scales_a_share_count_and_the_real_splits_stay():
    got = split_lists.for_share_counts(LISTED, [_fix("2016-05-02", None, "spin-off factor")])

    assert got == [(date(2018, 3, 1), 2.0), (date(2019, 6, 3), 0.4725)]


def test_a_split_with_spin_offs_scales_by_the_splits_own_ratio():
    got = split_lists.for_share_counts(LISTED, [_fix("2019-06-03", 1 / 3, "split 1/3 and spin-off factor")])

    assert got == [(date(2016, 5, 2), 0.25), (date(2018, 3, 1), 2.0), (date(2019, 6, 3), pytest.approx(1 / 3))]


def test_a_split_missing_from_the_list_is_added_in_date_order():
    got = split_lists.for_share_counts(LISTED, [_fix("2017-05-30", 2.0, "split 2")])

    assert got == [(date(2016, 5, 2), 0.25), (date(2017, 5, 30), 2.0), (date(2018, 3, 1), 2.0), (date(2019, 6, 3), 0.4725)]


def test_a_key_with_no_fix_keeps_its_list_and_the_list_handed_in_is_not_changed():
    before = list(LISTED)

    assert split_lists.for_share_counts(LISTED, []) == before
    split_lists.for_share_counts(LISTED, [_fix("2016-05-02", None)])
    assert LISTED == before


def test_a_ruling_for_an_event_the_list_no_longer_holds_is_an_error_not_a_silence():
    with pytest.raises(ValueError, match="2016-05-03"):
        split_lists.for_share_counts(LISTED, [_fix("2016-05-03", None)])


def test_a_ruling_dated_before_a_shorter_list_begins_is_passed_over():
    # Phase 0's lists begin in November 2020: a ruling on an event of 2016 has nothing there to take out.
    short = [(date(2021, 11, 2), 1.9729)]

    got = split_lists.for_share_counts(short, [_fix("2016-05-02", None), _fix("2021-11-02", None)], list_begins=date(2020, 11, 10))

    assert got == []
    with pytest.raises(ValueError):
        split_lists.for_share_counts(short, [_fix("2021-06-01", None)], list_begins=date(2020, 11, 10))


def test_the_spin_off_factor_is_the_engines_own_for_one_company_handed_out():
    from engine import spinoffs

    # the engine's own example: Corteva, 1 October 2026, one share of the new company for each share
    assert split_lists.spin_off_factor(12.57, [(1.0, 67.21)]) == pytest.approx(spinoffs.factor(12.57, 1.0, 67.21))


def test_two_companies_handed_out_on_one_day_are_added_up():
    assert split_lists.spin_off_factor(50.0, [(1.0, 30.0), (0.5, 40.0)]) == pytest.approx(50.0 / (50.0 + 30.0 + 20.0))


# The three events where a one-for-three reverse split took effect with the distribution, with the closes
# as traded on the listed day (results/spin_off_first_closes.json, pulled 7 Dec 2026) and the rates the
# parents' filings give, which are per OLD share: (the parent's close, [(rate per old share, the new
# company's close)], the factor the pull recorded).
MIXED = {
    "RRD 2016-10-03": (23.81, [(1 / 8, 22.97), (1 / 8, 28.61)], 0.5518),
    "HLT 2017-01-04": (58.0, [(1 / 5, 29.9), (1 / 10, 25.85)], 0.6930),
    "DD 2019-06-03": (76.1, [(1 / 3, 24.81)], 0.7541),
}


@pytest.mark.parametrize("event", sorted(MIXED))
def test_both_orders_give_one_factor_where_a_reverse_split_came_with_the_distribution(event):
    # The owner, 7 Dec 2026: "old-share rate against the unsplit close, then the split; new-share rate against
    # the split-adjusted close". One new share stands for three old ones, so a close per old share is a
    # third of the close on the day, and a rate per new share is three times the filing's.
    close_on_the_day, per_old_share, recorded = MIXED[event]

    on_the_old_basis = split_lists.spin_off_factor(close_on_the_day / 3, per_old_share)
    on_the_new_basis = split_lists.spin_off_factor(close_on_the_day, [(3 * rate, close) for rate, close in per_old_share])

    assert on_the_old_basis == pytest.approx(on_the_new_basis, rel=1e-12)
    assert on_the_new_basis == pytest.approx(recorded, abs=5e-5)


def test_a_spin_off_factor_needs_closes_above_zero():
    with pytest.raises(ValueError):
        split_lists.spin_off_factor(0.0, [(1.0, 30.0)])
    with pytest.raises(ValueError):
        split_lists.spin_off_factor(50.0, [])


def test_the_fixes_table_is_read_with_its_ratios(tmp_path):
    path = tmp_path / "fixes.csv"
    path.write_text("key,day,list_factor,count_scaling,price_series,why\n"
                    "CYH,2016-05-02,0.25,none,spin-off factor,spin-off\n"
                    "RRD,2016-10-03,0.125,1/3,split 1/3 and spin-off factor,both\n"
                    "SLGN,2017-05-30,,2,split 2,missing\n", encoding="utf-8")

    got = split_lists.read_fixes(path)

    assert got["CYH"] == [{"day": date(2016, 5, 2), "count_scaling": None, "price_series": "spin-off factor",
                           "list_factor": 0.25, "why": "spin-off"}]
    assert got["RRD"][0]["count_scaling"] == pytest.approx(1 / 3) and got["SLGN"][0]["count_scaling"] == 2.0


def test_a_count_scaling_the_reader_does_not_know_is_an_error(tmp_path):
    path = tmp_path / "fixes.csv"
    path.write_text("key,day,list_factor,count_scaling,price_series,why\nCYH,2016-05-02,0.25,maybe,as is,x\n", encoding="utf-8")

    with pytest.raises(ValueError, match="CYH"):
        split_lists.read_fixes(path)


def test_the_labs_own_fixes_table_reads_and_names_each_event_once():
    from research.lab import prices

    fixes = split_lists.read_fixes(prices.default_fixes())

    rows = [(key, fix["day"]) for key, found in fixes.items() for fix in found]
    # the 45 of the owner's ruling on the lists, three splits of 2015 (below), and 18 of 26 Dec 2026 (rulings Q and AA): 15 stock dividends, Charter's exchange, and the
    # reverse splits of DWDP and Enovis with a hand-out the same day; and Aimco's of 2019, which comes out of momentum and the share count (ruling FF, 27 Dec 2026)
    assert len(rows) == len(set(rows)) == 67
    assert [(key, fix["day"], fix["count_scaling"]) for key, found in fixes.items() for fix in found if fix["price_series"] == split_lists.MOMENTUM_ALONE] == [("AIV", date(2019, 2, 21), None)]
    assert fixes["CYH"][0]["count_scaling"] is None and fixes["SLGN"][0]["count_scaling"] == 2.0


def test_a_stock_dividend_and_an_exchange_of_shares_scale_the_closes_and_the_share_count_alike():
    from research.lab import prices

    fixes = split_lists.read_fixes(prices.default_fixes())

    ratios = {"CBSH": (1.05, 10), "TR": (1.03, 4), "MDC": (1.05, 1), "CHTR": (0.9042, 1)}
    for key, (ratio, count) in ratios.items():
        assert len(fixes[key]) == count and all(fix["count_scaling"] == ratio and fix["list_factor"] is None for fix in fixes[key])
        day = fixes[key][0]["day"]
        assert split_lists.for_price_series(fixes[key][:1], [], {})[0]["multiplier"] == pytest.approx(1 / ratio) and split_lists.for_share_counts([], fixes[key][:1]) == [(day, ratio)]
    for key, listed in (("DWDP", []), ("ENOV", [(date(2022, 4, 5), 1 / 3)])):
        fix = [one for one in fixes[key] if one["day"] in (date(2019, 6, 3), date(2022, 4, 5))]
        got = split_lists.for_price_series(fix, listed, {fix[0]["day"]: 0.6})
        assert len(got) == 1 and got[0]["multiplier"] == pytest.approx((3 if key == "DWDP" else 1) * 0.6) and fix[0]["count_scaling"] == pytest.approx(1 / 3)


def test_three_splits_from_before_the_first_price_bar_scale_a_count_and_change_no_close():
    # The owner, 7 Dec 2026: "A split scales the count from its date." Global Payments, Edwards and Ross Stores
    # each split two for one in 2015, before the first bar of any price file (4 January 2016), so no
    # price file's list can hold the event and there is no close before it to change.
    from research.lab import prices

    fixes = split_lists.read_fixes(prices.default_fixes())

    for key, day in (("GPN", date(2015, 11, 2)), ("EW", date(2015, 12, 11)), ("ROST", date(2015, 6, 11))):
        assert [(fix["day"], fix["count_scaling"], fix["price_series"], fix["list_factor"]) for fix in fixes[key]] == [(day, 2.0, "as is", None)]
        assert split_lists.for_share_counts([], fixes[key]) == [(day, 2.0)]
        assert split_lists.for_price_series(fixes[key], [], {}) == []


# --- the fix: what is done to a price series (the owner's ruling of 7 Dec 2026; the price-series door) ----------
#
# A listed factor f on day E means the price file holds every close before E divided by f. So multiplying
# those closes by f takes the listed factor out. What is then put in is the event's own: the engine's
# spin-off factor for a spin-off, 1 / (the share ratio) for a split, nothing for a data error.

def _price_fix(day, price_series, list_factor, count_scaling=None, why="a test"):
    return {"day": date.fromisoformat(day), "count_scaling": count_scaling, "price_series": price_series,
            "list_factor": list_factor, "why": why}


def test_a_spin_off_listed_as_a_split_gets_the_listed_factor_taken_out_and_the_engines_put_in():
    # Community Health, 2 May 2016: listed 0.25, so the closes before the day stand at four times the
    # closes as traded. The engine's factor for the day is 0.8280.
    got = split_lists.for_price_series([_price_fix("2016-05-02", "spin-off factor", 0.25)], [(date(2016, 5, 2), 0.25)],
                                       {date(2016, 5, 2): 0.8280})

    assert got == [{"day": date(2016, 5, 2), "multiplier": pytest.approx(0.25 * 0.8280), "no_return_across": False,
                    "kind": "spin-off factor", "why": "a test"}]


def test_a_reverse_split_with_spin_offs_keeps_the_splits_one_for_three_and_the_engines_factor():
    # RR Donnelley, 3 October 2016: listed 0.125. One new share for three old: a close before the day,
    # per new share, is three times the close as traded. Then the two spin-offs, 0.5518.
    got = split_lists.for_price_series([_price_fix("2016-10-03", "split 1/3 and spin-off factor", 0.125, 1 / 3)],
                                       [(date(2016, 10, 3), 0.125)], {date(2016, 10, 3): 0.5518})

    assert got[0]["multiplier"] == pytest.approx(0.125 * 3 * 0.5518)
    assert got[0]["no_return_across"] is False


def test_a_data_error_has_its_factor_taken_out_and_nothing_put_in():
    got = split_lists.for_price_series([_price_fix("2016-07-25", "remove", 2.9996)], [(date(2016, 7, 25), 2.99955)], {})

    assert got[0]["multiplier"] == pytest.approx(2.99955)        # the step measured in the file, not the table's rounding


def test_a_split_missing_from_the_series_halves_the_closes_before_it():
    # Silgan, two for one, 30 May 2017: nothing is listed on the day, so nothing is taken out.
    got = split_lists.for_price_series([_price_fix("2017-05-30", "split 2", None, 2.0)], [], {})

    assert got == [{"day": date(2017, 5, 30), "multiplier": pytest.approx(0.5), "no_return_across": False,
                    "kind": "split 2", "why": "a test"}]


def test_no_return_across_changes_no_close_and_says_so():
    got = split_lists.for_price_series([_price_fix("2020-03-02", "no return across", 0.8824, why="a merger's ratio")],
                                       [(date(2020, 3, 2), 0.88244)], {})

    assert got == [{"day": date(2020, 3, 2), "multiplier": 1.0, "no_return_across": True, "kind": "no return across",
                    "why": "a merger's ratio"}]


def test_gone_changes_no_close_and_is_not_a_day_with_no_return():
    # The owner, 8 Dec 2026 (CIVI): a failure gets the gap rule's ending. The stretch before the day ends
    # "gone", so a hold that contains the day has a return, to the last traded close. No close changes.
    got = split_lists.for_price_series([_price_fix("2017-05-01", "gone", 0.009, why="a reorganisation in bankruptcy")],
                                       [(date(2017, 5, 1), 0.009)], {})

    assert got == [{"day": date(2017, 5, 1), "multiplier": 1.0, "no_return_across": False, "kind": "gone",
                    "why": "a reorganisation in bankruptcy"}]


def test_the_labs_own_table_gives_civi_the_gap_rules_ending():
    # The owner, 8 Dec 2026: "CIVI: give it the gap rule's ending ("gone"), for the same reason as EXE."
    from research.lab import prices

    fixes = split_lists.read_fixes(prices.default_fixes())

    assert [(fix["day"], fix["price_series"], fix["count_scaling"]) for fix in fixes["CIVI"]] == [(date(2017, 5, 1), "gone", None)]
    # the days still ruled "no return across" are passes and mergers, not failures
    assert sorted(key for key, found in fixes.items() if any(fix["price_series"] == "no return across" for fix in found)) == [
        "ARNC", "IR", "JCI", "SW"]


def test_a_row_left_as_it_is_changes_nothing_and_the_rows_come_oldest_first():
    fixes = [_price_fix("2019-06-03", "split 1/3 and spin-off factor", 0.4725, 1 / 3), _price_fix("2019-04-02", "as is", 1.487)]
    listed = [(date(2019, 4, 2), 1.487), (date(2019, 6, 3), 0.47249)]

    got = split_lists.for_price_series(fixes, listed, {date(2019, 6, 3): 0.7541})

    assert [change["day"] for change in got] == [date(2019, 6, 3)]
    assert split_lists.for_price_series([_price_fix("2019-04-02", "as is", 1.487)], listed, {}) == []


def test_a_factor_the_series_no_longer_holds_on_the_day_is_an_error_not_a_silence():
    with pytest.raises(ValueError, match="2016-05-02"):
        split_lists.for_price_series([_price_fix("2016-05-02", "remove", 0.25)], [], {})
    with pytest.raises(ValueError, match="2016-05-02"):          # there, at another figure than the ruling was made on
        split_lists.for_price_series([_price_fix("2016-05-02", "remove", 0.25)], [(date(2016, 5, 2), 0.5)], {})


def test_a_listed_event_on_the_day_of_a_split_ruled_missing_is_an_error():
    with pytest.raises(ValueError, match="2017-05-30"):
        split_lists.for_price_series([_price_fix("2017-05-30", "split 2", None, 2.0)], [(date(2017, 5, 30), 2.0)], {})


def test_a_spin_off_with_no_factor_for_the_day_is_an_error():
    with pytest.raises(ValueError, match="2016-08-01"):
        split_lists.for_price_series([_price_fix("2016-08-01", "spin-off factor", 0.5)], [(date(2016, 8, 1), 0.5)], {})


def test_the_fixes_table_is_read_with_its_listed_factor(tmp_path):
    path = tmp_path / "fixes.csv"
    path.write_text("key,day,list_factor,count_scaling,price_series,why\n"
                    "CYH,2016-05-02,0.25,none,spin-off factor,spin-off\nSLGN,2017-05-30,,2,split 2,missing\n", encoding="utf-8")

    got = split_lists.read_fixes(path)

    assert got["CYH"][0]["list_factor"] == 0.25 and got["SLGN"][0]["list_factor"] is None


def test_every_spin_off_row_of_the_labs_table_has_the_engines_factor_in_the_pulls_result():
    from research.lab import prices

    fixes = split_lists.read_fixes(prices.default_fixes())
    factors = prices.spin_off_factors(prices.default_spin_off_factors())

    wanted = [(key, fix["day"]) for key, found in fixes.items() for fix in found if "spin-off factor" in fix["price_series"]]
    # 13 on 7 Dec 2026. 28 from 8 Dec (the owner: "wherever a first close is cited and pulled, the engine's factor is
    # used"): 14 rows moved from "as is" and Emergent's from "remove" (Aptevo's bars begin 8 trading days before
    # its listed day, inside his 10). 35 from that night ("Wherever terms and a close are cited and checked, the
    # engine's factor is used, whatever the gap": CUZ, XRX, AIV and DELL; and MET, DD and DWDP by his changed
    # rule for bars before the listed day). 38 from 26 Dec 2026: DWDP and ENOV (ruling Q), and TT (ruling T).
    assert len(wanted) == 38
    assert all(0.0 < factors[key][day] < 1.0 for key, day in wanted)
    assert factors["EBS"][date(2016, 8, 1)] == pytest.approx(0.9554, abs=5e-5)
    assert factors["MET"][date(2017, 8, 7)] == pytest.approx(0.8964, abs=5e-5)
    assert factors["DD"][date(2019, 4, 2)] == factors["DWDP"][date(2019, 4, 2)] == pytest.approx(0.6606, abs=5e-5)


def test_the_one_spin_off_still_left_as_is_is_the_known_limit_the_owner_named():
    """8 Dec 2026, that night. Nine were left that evening; by his answers seven took the engine's factor. Two stayed: HSIC ("an expected rate is not a cited rate. As
    is, listed.") and TT (no rate in any filing read), until ruling T of 26 Dec 2026: Trane's own report gives the whole rate."""
    from research.lab import prices

    fixes = split_lists.read_fixes(prices.default_fixes())

    left = sorted((key, fix["day"].isoformat()) for key, found in fixes.items() for fix in found
                  if fix["price_series"] == "as is" and "spin-off" in fix["why"])
    assert left == [("HSIC", "2019-02-08")]
    assert not any(fix["price_series"] == "remove" and "spin-off" in fix["why"] for found in fixes.values() for fix in found)
