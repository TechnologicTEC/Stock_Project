"""
The lab's one door for a forward return (plan task 2.13).

For a name that trades throughout it is Phase 0's number
(research.lab0.returns.forward_return_td). What is new:

- THE LOCKS come first. Nothing is read or computed for an entry day the locks
  refuse (research.lab.locks).
- A name's bars are STRETCHES (research.lab.series.own_stretches). A return is
  measured inside one stretch. The bankruptcy-gap rule (the owner, 4 Dec 2026): a
  name is gone at its last bar before a gap, and the bars after the gap are
  never joined on; they price only a later entry.
- A join between two price files is crossed only where it has been shown to be
  the same shares, and then by chaining RETURNS, never adjusted price levels.
  A join nobody has ruled on gives no return.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import pytest
import yaml

from research.lab import locks, returns
from research.lab0 import returns as phase0_returns

DAYS = list(pd.bdate_range("2023-01-02", "2023-12-29").date)
ENTRY = date(2023, 2, 1)
HOLD = 21
END = DAYS[DAYS.index(ENTRY) + HOLD]                 # 2 March 2023


def _registry(tmp_path: Path, result: str = "not run") -> Path:
    path = tmp_path / "ws-00.yaml"
    path.write_text(yaml.safe_dump({"pre_registered_for_phase_1": [{"id": "WS00-H2016", "result": result}]}),
                    encoding="utf-8")
    return path


def _closes(days, start=100.0, step=0.5):
    return pd.Series([start + step * i for i in range(len(days))], index=days)


def _stretch(days, *, ends="end of the bars", link=None, start=100.0, step=0.5):
    return {"closes": _closes(days, start, step), "ends": ends, "link": link}


def _ask(name, tmp_path, entry=ENTRY, hold=HOLD, purpose="existing_score"):
    return returns.forward_return(name, entry, hold, DAYS, universe="sp500", purpose=purpose,
                                  registry=_registry(tmp_path))


def test_a_name_that_trades_throughout_gets_phase_0s_number(tmp_path):
    name = [_stretch(DAYS)]

    got = _ask(name, tmp_path)

    old = phase0_returns.forward_return_td(pd.DataFrame({"close": name[0]["closes"]}), ENTRY, HOLD, DAYS)
    assert got["return_pct"] == pytest.approx(old["return_pct"])
    assert (got["gone"], got["last_trade"]) == (old["gone"], old["last_trade"])


def test_a_name_taken_over_inside_the_hold_returns_to_its_last_close_as_in_phase_0(tmp_path):
    last = date(2023, 2, 15)
    name = [_stretch([d for d in DAYS if d <= last])]

    got = _ask(name, tmp_path)

    old = phase0_returns.forward_return_td(pd.DataFrame({"close": name[0]["closes"]}), ENTRY, HOLD, DAYS)
    assert got["return_pct"] == pytest.approx(old["return_pct"])
    assert (got["gone"], got["last_trade"]) == (True, last)


def test_a_name_gone_at_a_gap_returns_to_its_last_bar_before_it_and_never_to_a_later_one(tmp_path):
    # Shares stop on 15 February and trade again from 3 April at a tenth of the price: a bankruptcy.
    # The hold is made long enough to end after trading resumes.
    before = [d for d in DAYS if d <= date(2023, 2, 15)]
    after = [d for d in DAYS if d >= date(2023, 4, 3)]
    name = [_stretch(before, ends="gone"), _stretch(after, start=10.0)]

    got = _ask(name, tmp_path, hold=63)

    closes = name[0]["closes"]
    assert got["return_pct"] == pytest.approx((closes[date(2023, 2, 15)] / closes[ENTRY] - 1) * 100)
    assert (got["gone"], got["last_trade"]) == (True, date(2023, 2, 15))


def test_a_stretch_ruled_gone_with_no_day_missing_ends_the_hold_at_its_last_close(tmp_path):
    # The owner, 8 Dec 2026 (CIVI): a reorganisation in bankruptcy where the new shares trade the next day.
    # The table of fixes ends the old shares' stretch "gone" on 15 February; the bars from 16 February
    # are the new shares', at a tenth of the price, and are never joined on.
    before = [d for d in DAYS if d <= date(2023, 2, 15)]
    after = [d for d in DAYS if d > date(2023, 2, 15)]
    name = [_stretch(before, ends="gone"), _stretch(after, start=10.0)]

    got = _ask(name, tmp_path)

    closes = name[0]["closes"]
    assert got["return_pct"] == pytest.approx((closes[date(2023, 2, 15)] / closes[ENTRY] - 1) * 100)
    assert (got["gone"], got["last_trade"]) == (True, date(2023, 2, 15))


def test_an_entry_day_inside_the_gap_has_no_return_and_the_name_is_gone(tmp_path):
    before = [d for d in DAYS if d <= date(2023, 1, 13)]
    after = [d for d in DAYS if d >= date(2023, 4, 3)]
    name = [_stretch(before, ends="gone"), _stretch(after, start=10.0)]

    got = _ask(name, tmp_path)

    assert (got["return_pct"], got["gone"], got["last_trade"]) == (None, True, date(2023, 1, 13))


def test_the_bars_after_a_gap_price_a_later_entry(tmp_path):
    before = [d for d in DAYS if d <= date(2023, 1, 13)]
    after = [d for d in DAYS if d >= date(2023, 4, 3)]
    name = [_stretch(before, ends="gone"), _stretch(after, start=10.0)]
    entry = date(2023, 5, 1)

    got = _ask(name, tmp_path, entry=entry)

    closes = name[1]["closes"]
    exit_day = DAYS[DAYS.index(entry) + HOLD]
    assert got["return_pct"] == pytest.approx((closes[exit_day] / closes[entry] - 1) * 100)
    assert got["gone"] is False


def test_a_join_shown_to_be_the_same_shares_is_crossed_by_chaining_returns_not_levels(tmp_path):
    # The two files sit on different adjusted bases (100 and 40): a level across them would be -60%.
    join = date(2023, 2, 15)
    earlier = _stretch([d for d in DAYS if d <= join], ends="joins the next", link=1.01)     # +1% across the join
    later = _stretch([d for d in DAYS if d > join], start=40.0, step=0.2)
    name = [earlier, later]

    got = _ask(name, tmp_path)

    a, b = earlier["closes"], later["closes"]
    expected = (a[join] / a[ENTRY]) * 1.01 * (b[END] / b[b.index[0]])
    assert got["return_pct"] == pytest.approx((expected - 1) * 100)
    assert (got["gone"], got["last_trade"]) == (False, DAYS[-1])


def test_a_join_nobody_has_ruled_on_gives_no_return(tmp_path):
    join = date(2023, 2, 15)
    name = [_stretch([d for d in DAYS if d <= join], ends="not ruled"), _stretch([d for d in DAYS if d > join], start=40.0)]

    got = _ask(name, tmp_path)

    assert (got["return_pct"], got["gone"]) == (None, False)
    assert "not ruled" in got["why"]


def test_a_join_ruled_not_one_share_for_one_gives_no_return_and_says_why(tmp_path):
    join = date(2023, 2, 15)
    earlier = _stretch([d for d in DAYS if d <= join], ends="no return across")
    earlier["why"] = "the company's filing shows the join is not one share for one, or that something was handed out"
    name = [earlier, _stretch([d for d in DAYS if d > join], start=40.0)]

    got = _ask(name, tmp_path)

    assert (got["return_pct"], got["gone"]) == (None, False)
    assert "not one share for one" in got["why"]


def test_a_join_not_ruled_that_comes_after_the_hold_does_not_matter(tmp_path):
    join = date(2023, 6, 30)
    name = [_stretch([d for d in DAYS if d <= join], ends="not ruled"), _stretch([d for d in DAYS if d > join], start=40.0)]

    got = _ask(name, tmp_path)

    closes = name[0]["closes"]
    assert got["return_pct"] == pytest.approx((closes[END] / closes[ENTRY] - 1) * 100)


def test_a_hold_that_is_not_finished_has_no_return_and_the_name_is_not_called_gone(tmp_path):
    got = _ask([_stretch(DAYS)], tmp_path, entry=date(2023, 12, 15))

    assert (got["return_pct"], got["gone"]) == (None, False)


def test_an_entry_day_that_is_not_a_trading_day_is_an_error(tmp_path):
    with pytest.raises(ValueError, match="not a trading day"):
        _ask([_stretch(DAYS)], tmp_path, entry=date(2023, 2, 4))          # a Saturday


def test_a_name_with_no_bars_has_no_return(tmp_path):
    got = _ask([], tmp_path)

    assert got == {"return_pct": None, "gone": False, "last_trade": None, "why": "no price series"}


# --- the locks come first -----------------------------------------------------------------

LONG = list(pd.bdate_range("2021-01-04", "2024-12-31").date)


def test_a_return_starting_before_september_2021_is_refused_until_the_test_has_a_result(tmp_path):
    with pytest.raises(locks.Locked, match="WS00-H2016"):
        returns.forward_return([_stretch(LONG)], date(2021, 8, 2), 21, LONG, universe="sp500",
                               purpose="existing_score", registry=_registry(tmp_path))


def test_the_same_return_is_allowed_once_the_result_is_recorded(tmp_path):
    got = returns.forward_return([_stretch(LONG)], date(2021, 8, 2), 21, LONG, universe="sp500",
                                 purpose="existing_score", registry=_registry(tmp_path, "recorded 2026-12-10"))

    assert got["return_pct"] is not None


def test_the_tests_own_run_is_let_through_before_its_result_is_recorded(tmp_path):
    got = returns.forward_return([_stretch(LONG)], date(2021, 8, 2), 21, LONG, universe="sp500",
                                 purpose="h2016", registry=_registry(tmp_path))

    assert got["return_pct"] is not None


def test_a_new_feature_gets_no_return_in_the_lockbox(tmp_path):
    with pytest.raises(locks.Locked, match="lockbox"):
        returns.forward_return([_stretch(LONG)], date(2024, 6, 3), 21, LONG, universe="sp500",
                               purpose="new_feature", registry=_registry(tmp_path, "recorded 2026-12-10"))


@pytest.mark.parametrize("entry", [date(2024, 7, 1), date(2023, 2, 1)])
def test_a_new_feature_that_passes_a_freeze_gets_no_return_at_the_door(tmp_path, entry):
    # The owner, 14 Dec 2026 (4.1, 6.7): under "new_feature" any freeze is refused at the returns door until Phase 3 records
    # one (research.lab.locks.FREEZE_RECORD, which holds none today). Before then a freeze of "2024-06" made July 2024
    # "live" and the door handed its return out.
    with pytest.raises(locks.Locked, match="freeze"):
        returns.forward_return([_stretch(LONG)], entry, 21, LONG, universe="sp500", purpose="new_feature",
                               registry=_registry(tmp_path, "recorded 2026-12-10"), freeze="2024-06")
    with pytest.raises(locks.Locked, match="freeze"):
        returns.for_members(pd.DataFrame({"month": [entry.strftime("%Y-%m")], "entry": [entry], "universe": ["sp500"], "key": ["A"]}),
                            lambda key: [_stretch(LONG)], LONG, 21, purpose="new_feature",
                            registry=_registry(tmp_path, "recorded 2026-12-10"), freeze="2024-06")


# THE BOUNDARY RULE AT THE DOOR (the owner, 14 Dec 2026, his ruling 6.3 on report 01a): "The boundary rule sits at the
# returns door for "new_feature": a return whose hold crosses into the next split is refused, with the reason." Before,
# the door asked the locks about the entry day only, and handed a new feature the audit's case below.
LONGER = list(pd.bdate_range("2021-01-04", "2025-12-31").date)


def _door(entry, hold, purpose, tmp_path, days=LONGER):
    return returns.forward_return([_stretch(days)], entry, hold, days, universe="sp500", purpose=purpose,
                                  registry=_registry(tmp_path, "recorded 2026-12-10"))


def test_a_new_features_hold_that_crosses_into_the_lockbox_is_refused_at_the_door_with_its_reason(tmp_path):
    # The audit's case: entered 1 May 2024, 252 trading days. On this made-up calendar of weekdays the hold ends on
    # 18 April 2025 (measured), past the lockbox's first entry close (3 June 2024).
    with pytest.raises(locks.Locked, match="crosses into lockbox"):
        _door(date(2024, 5, 1), 252, "new_feature", tmp_path)


def test_a_new_features_hold_that_crosses_into_validation_is_refused_too(tmp_path):
    with pytest.raises(locks.Locked, match="crosses into validation"):
        _door(date(2021, 10, 1), 63, "new_feature", tmp_path)


def test_a_new_features_hold_that_ends_on_the_next_splits_first_entry_close_still_counts(tmp_path):
    # calendar.place's reading: a hold whose last close is no later than the next split's first entry close counts. On
    # this calendar 1 May 2024 plus 23 trading days is 3 June 2024, the lockbox's first entry close; one more day crosses.
    assert LONGER[LONGER.index(date(2024, 5, 1)) + 23] == date(2024, 6, 3)
    assert _door(date(2024, 5, 1), 23, "new_feature", tmp_path)["return_pct"] is not None
    with pytest.raises(locks.Locked, match="crosses into lockbox"):
        _door(date(2024, 5, 1), 24, "new_feature", tmp_path)


def test_the_door_and_the_calendar_drop_the_same_holds(tmp_path):
    from research.lab import calendar

    for month in calendar.month_grid(LONGER, first="2021-09")[:40]:
        for hold in returns.HORIZONS:
            placed = calendar.place(month, hold, LONGER)
            if placed["split"] is None and placed["dropped"].startswith("crosses into"):
                with pytest.raises(locks.Locked, match=placed["dropped"]):
                    _door(month.entry, hold, "new_feature", tmp_path)
            elif placed["split"] in ("discovery", "validation"):
                assert _door(month.entry, hold, "new_feature", tmp_path)["return_pct"] is not None


def test_the_existing_scores_returns_are_not_held_to_the_boundary_at_the_door(tmp_path):
    # The rule is for "new_feature"; the existing score's own runs are left as they are.
    assert _door(date(2024, 5, 1), 252, "existing_score", tmp_path)["return_pct"] is not None


def test_a_month_of_members_whose_hold_crosses_is_refused_whole(tmp_path):
    members = pd.DataFrame({"month": ["2024-05"] * 2, "entry": [date(2024, 5, 1)] * 2, "universe": ["sp500"] * 2, "key": ["A", "B"]})
    with pytest.raises(locks.Locked, match="crosses into lockbox"):
        returns.for_members(members, lambda key: [_stretch(LONGER)], LONGER, 252, purpose="new_feature",
                            registry=_registry(tmp_path, "recorded 2026-12-10"))


def test_a_refused_return_reads_no_price(tmp_path):
    class Untouchable:
        def __iter__(self):
            raise AssertionError("the price series was read before the lock was checked")

        def __len__(self):
            raise AssertionError("the price series was read before the lock was checked")

    with pytest.raises(locks.Locked):
        returns.forward_return(Untouchable(), date(2021, 8, 2), 21, LONG, universe="sp500",
                               purpose="new_feature", registry=_registry(tmp_path))


# --- a hold below 1 is refused (the owner, 20 Dec 2026, his ruling 2e on report 01c, finding 2.2) -------------------------

TEN_YEARS = list(pd.bdate_range("2015-01-02", "2025-12-31").date)
BACK_TO_2015 = TEN_YEARS.index(date(2015, 6, 1)) - TEN_YEARS.index(date(2023, 6, 1))


class _Unread:
    """A name's stretches that nobody may read."""

    def __iter__(self):
        raise AssertionError("the price series was read for a hold the door refuses")


@pytest.mark.parametrize("purpose", ["new_feature", "existing_score"])
def test_a_hold_that_runs_back_to_before_the_names_first_bar_is_refused(tmp_path, purpose):
    # The probe of report 01c that got a number: the bars start on 4 January 2016, the entry is 1 June 2023, and the
    # hold runs back to 1 June 2015. The door gave the move from the entry to the LAST bar, years ahead.
    assert BACK_TO_2015 == -2088
    name = [_stretch([day for day in TEN_YEARS if day >= date(2016, 1, 4)])]

    with pytest.raises(ValueError, match="a hold of -2088 trading days"):
        returns.forward_return(name, date(2023, 6, 1), BACK_TO_2015, TEN_YEARS, universe="sp500", purpose=purpose,
                               registry=_registry(tmp_path))


@pytest.mark.parametrize("hold", [0, -1, -21])
def test_a_hold_below_1_is_refused_and_no_price_is_read(tmp_path, hold):
    with pytest.raises(ValueError, match=f"a hold of {hold} trading days"):
        _ask(_Unread(), tmp_path, hold=hold)


def test_a_hold_of_1_is_the_shortest_the_door_takes(tmp_path):
    name = [_stretch(DAYS)]

    got = _ask(name, tmp_path, hold=1)

    closes = name[0]["closes"]
    assert got["return_pct"] == pytest.approx((closes[DAYS[DAYS.index(ENTRY) + 1]] / closes[ENTRY] - 1) * 100)


@pytest.mark.parametrize("no_return", [frozenset(), {("AA", "sp500", "2023-02")}], ids=["a name-month as any other", "one ruled no return"])
def test_a_month_of_members_with_a_hold_below_1_is_refused_whole_and_no_name_is_loaded(tmp_path, no_return):
    loaded = []

    with pytest.raises(ValueError, match="a hold of -21 trading days"):
        returns.for_members(_members(["AA"]), lambda key: loaded.append(key) or [_stretch(DAYS)], DAYS, -21, purpose="existing_score",
                            registry=_registry(tmp_path), no_return=no_return)

    assert loaded == []


# --- a month of members, and the excess over the index and the sector ----------------------

def _members(keys, month="2023-02", entry=ENTRY, universe="sp500"):
    return pd.DataFrame({"month": month, "entry": entry, "universe": universe, "key": list(keys)})


def test_every_member_of_a_month_gets_a_row_through_the_one_door(tmp_path):
    names = {"UP": [_stretch(DAYS, step=0.5)], "FLAT": [_stretch(DAYS, step=0.0)]}

    got = returns.for_members(_members(["UP", "FLAT", "NOFILE"]), lambda key: names.get(key, []), DAYS, HOLD,
                              purpose="existing_score", registry=_registry(tmp_path))

    assert list(got["key"]) == ["UP", "FLAT", "NOFILE"]
    assert got["return_pct"][0] == pytest.approx(_ask(names["UP"], tmp_path)["return_pct"])
    assert got["return_pct"][1] == pytest.approx(0.0)
    assert pd.isna(got["return_pct"][2]) and got["why"][2] == "no price series"
    assert list(got.columns) == ["month", "entry", "universe", "key", "return_pct", "gone", "last_trade", "why"]


def test_a_name_month_ruled_to_have_no_return_gets_none_and_says_why(tmp_path):
    names = {"AA": [_stretch(DAYS)]}

    got = returns.for_members(_members(["AA"]), names.get, DAYS, HOLD, purpose="existing_score",
                              registry=_registry(tmp_path), no_return={("AA", "sp500", "2023-02")})

    assert pd.isna(got["return_pct"][0]) and "ruled" in got["why"][0]


def test_a_ruling_for_another_index_or_month_does_not_touch_the_name(tmp_path):
    names = {"AA": [_stretch(DAYS)]}

    got = returns.for_members(_members(["AA"]), names.get, DAYS, HOLD, purpose="existing_score",
                              registry=_registry(tmp_path), no_return={("AA", "sp400", "2023-02"), ("AA", "sp500", "2023-03")})

    assert got["return_pct"][0] is not None and not pd.isna(got["return_pct"][0])


def test_a_locked_month_is_refused_whole(tmp_path):
    members = _members(["X"], month="2021-08", entry=date(2021, 8, 2))

    with pytest.raises(locks.Locked):
        returns.for_members(members, lambda key: [_stretch(LONG)], LONG, 21, purpose="new_feature",
                            registry=_registry(tmp_path))


def _month(returns_by_key, sectors, month="2023-02", universe="sp500"):
    return pd.DataFrame({"month": month, "universe": universe, "key": list(returns_by_key),
                         "return_pct": list(returns_by_key.values()), "sector": sectors})


def test_the_excess_over_the_index_is_over_the_equal_weighted_mean_of_names_with_a_return():
    frame = _month({"A": 4.0, "B": 2.0, "C": 0.0, "D": None}, ["x"] * 4)

    got = returns.with_excess(frame)

    assert list(got["excess_index"][:3]) == pytest.approx([2.0, 0.0, -2.0])       # the mean of A, B and C is 2
    assert pd.isna(got["excess_index"][3])


def test_the_excess_over_the_sector_needs_five_names_with_a_return():
    tech = {f"T{i}": float(i) for i in range(5)}                # 0, 1, 2, 3, 4: mean 2
    banks = {f"B{i}": 10.0 + i for i in range(4)}               # four names: too few
    frame = _month({**tech, **banks}, ["tech"] * 5 + ["banks"] * 4)

    got = returns.with_excess(frame)

    assert list(got["excess_sector"][:5]) == pytest.approx([-2.0, -1.0, 0.0, 1.0, 2.0])
    assert got["excess_sector"][5:].isna().all()


def test_a_name_with_no_sector_has_no_excess_over_one():
    frame = _month({f"T{i}": float(i) for i in range(6)}, ["tech"] * 5 + [None])

    got = returns.with_excess(frame)

    assert pd.isna(got["excess_sector"][5]) and not pd.isna(got["excess_index"][5])


def test_months_and_indexes_are_never_averaged_together():
    one = _month({"A": 4.0, "B": 2.0}, ["x", "x"])
    other = _month({"C": 10.0, "D": 20.0}, ["x", "x"], universe="sp400")
    later = _month({"E": 100.0, "F": 300.0}, ["x", "x"], month="2023-03")

    got = returns.with_excess(pd.concat([one, other, later], ignore_index=True))

    assert list(got["excess_index"]) == pytest.approx([1.0, -1.0, -5.0, 5.0, -100.0, 100.0])


# --- the link across a join ---------------------------------------------------------------

def test_a_join_of_two_files_with_the_same_bars_is_linked_inside_the_earlier_file():
    # The earlier file also holds the later piece's first day (the same shares, the same bars), so the
    # move across the join is read inside one file, on one adjusted base.
    earlier_file = pd.Series({date(2017, 11, 16): 50.0, date(2017, 11, 17): 51.0})

    got = returns.link_across("exact", last_day=date(2017, 11, 16), first_day=date(2017, 11, 17),
                              earlier_file_adjusted=earlier_file, earlier_raw=None, later_raw=None)

    assert got == pytest.approx(51.0 / 50.0)


def test_an_exact_join_whose_earlier_file_lacks_the_later_day_is_an_error():
    with pytest.raises(ValueError, match="2017-11-17"):
        returns.link_across("exact", last_day=date(2017, 11, 16), first_day=date(2017, 11, 17),
                            earlier_file_adjusted=pd.Series({date(2017, 11, 16): 50.0}), earlier_raw=None, later_raw=None)


def test_a_join_checked_on_price_is_linked_by_the_raw_closes_on_its_two_sides():
    got = returns.link_across("checked on price", last_day=date(2019, 5, 14), first_day=date(2019, 5, 15),
                              earlier_file_adjusted=None, earlier_raw=pd.Series({date(2019, 5, 14): 58.14}),
                              later_raw=pd.Series({date(2019, 5, 15): 57.89}))

    assert got == pytest.approx(57.89 / 58.14)


def test_a_join_shown_by_a_filing_is_linked_by_the_raw_closes_on_its_two_sides():
    # One share became one share and nothing was handed out, so the raw close carries across.
    got = returns.link_across("shown by a filing", last_day=date(2018, 10, 30), first_day=date(2018, 10, 31),
                              earlier_file_adjusted=None, earlier_raw=pd.Series({date(2018, 10, 30): 160.0}),
                              later_raw=pd.Series({date(2018, 10, 31): 164.0}))

    assert got == pytest.approx(164.0 / 160.0)


@pytest.mark.parametrize("link", ["not ruled", "never", "", "not one for one"])
def test_any_other_join_has_no_link(link):
    assert returns.link_across(link, last_day=date(2020, 11, 16), first_day=date(2020, 11, 17),
                               earlier_file_adjusted=None, earlier_raw=None, later_raw=None) is None


# --- the stored validation's own return, for gate check P1-G1 only -------------------------------------
#
# The monthly job pairs a score with the price-only change over 91 calendar days, read from the same stored
# bars (engine.screener_validation.forward_return_pct). Reproducing it needs that number and no other. It
# comes through this module so that the lock is asked first, and only for the purpose "reproduce_stored".

def _bars(pairs) -> pd.DataFrame:
    return pd.DataFrame({"close": [close for _, close in pairs]}, index=[date.fromisoformat(day) for day, _ in pairs])


BARS = _bars([("2023-01-31", 100.0), ("2023-02-01", 102.0), ("2023-05-02", 110.0), ("2023-05-03", 125.0)])


def test_the_stored_validations_return_is_the_engines_own_price_change_over_91_calendar_days(tmp_path):
    from engine import screener_validation as validation

    got = returns.stored_validation_return(BARS, date(2023, 2, 1), 91, universe="sp500", registry=_registry(tmp_path))

    # 1 February + 91 days is 3 May 2023: 125 over 102
    assert got == pytest.approx((125.0 / 102.0 - 1.0) * 100.0)
    assert got == validation.forward_return_pct("XYZ", date(2023, 2, 1), 91, BARS)


def test_it_uses_the_last_close_on_or_before_each_end_as_the_job_does(tmp_path):
    # a Saturday: the entry is Friday's close; and 91 days on, the last close by then
    got = returns.stored_validation_return(BARS, date(2023, 2, 4), 87, universe="sp500", registry=_registry(tmp_path))

    assert got == pytest.approx((110.0 / 102.0 - 1.0) * 100.0)          # 4 February + 87 days is 2 May


def test_no_bar_by_the_day_is_no_return_and_nothing_is_fetched_for_it(tmp_path, monkeypatch):
    from engine import price_history

    def fetch(*args, **kwargs):
        raise AssertionError("the return asked the engine to fetch")

    monkeypatch.setattr(price_history, "get_history_df", fetch)
    monkeypatch.setattr(price_history, "ensure_cached", fetch)
    empty = pd.DataFrame(columns=["open", "high", "low", "close", "volume"])

    assert returns.stored_validation_return(BARS, date(2023, 1, 30), 91, universe="sp500", registry=_registry(tmp_path)) is None
    assert returns.stored_validation_return(empty, date(2023, 2, 1), 91, universe="sp500", registry=_registry(tmp_path)) is None
    assert returns.stored_validation_return(None, date(2023, 2, 1), 91, universe="sp500", registry=_registry(tmp_path)) is None


def test_the_lock_is_asked_first_and_only_the_stored_s_and_p_400_window_reaches_before_september_2021(tmp_path):
    early = _bars([("2021-07-27", 50.0), ("2021-07-28", 51.0), ("2021-08-31", 52.0), ("2021-12-01", 60.0)])
    registry = _registry(tmp_path)

    assert returns.stored_validation_return(early, date(2021, 7, 28), 91, universe="sp400", registry=registry) is not None
    with pytest.raises(locks.Locked):
        returns.stored_validation_return(early, date(2021, 7, 27), 91, universe="sp400", registry=registry)      # a day before its window
    with pytest.raises(locks.Locked):
        returns.stored_validation_return(early, date(2021, 8, 31), 91, universe="sp500", registry=registry)      # the S&P 500 has no exception
    assert returns.stored_validation_return(early, date(2021, 9, 1), 91, universe="sp500", registry=registry) is not None
