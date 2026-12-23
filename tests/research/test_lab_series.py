"""
Rulings on a price series (the owner, 4 Dec 2026: "resolve, with reasons, not
defaults"). A series that came back for a ticker is not always one company's:
a ticker can pass to another company, and a company's history can come back
in two pieces. Each ruling says, for one name, which bars are its own and why.
These functions only apply a ruling. They read dates, never prices.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.lab import series

DAYS = [date(2018, 8, 15), date(2018, 8, 16), date(2018, 8, 17), date(2021, 5, 26), date(2021, 5, 27)]


def test_a_series_is_cut_at_the_companys_last_day():
    assert series.own_days(DAYS, not_after=date(2018, 8, 17)) == DAYS[:3]


def test_a_series_is_cut_before_the_companys_first_day_under_the_ticker():
    assert series.own_days(DAYS, not_before=date(2021, 5, 26)) == DAYS[3:]


def test_with_no_ruling_every_day_is_kept():
    assert series.own_days(DAYS) == DAYS


def test_two_pieces_that_meet_without_overlapping_are_joined_in_date_order():
    later = [["2019-05-15", 1.0, 10.0], ["2019-05-16", 1.0, 10.0]]
    earlier = [["2019-05-13", 1.0, 10.0], ["2019-05-14", 1.0, 10.0]]

    assert [row[0] for row in series.joined(later, earlier)] == ["2019-05-13", "2019-05-14", "2019-05-15", "2019-05-16"]


def test_two_pieces_that_share_a_day_are_not_joined():
    with pytest.raises(ValueError, match="2019-05-14"):
        series.joined([["2019-05-14", 1.0, 1.0]], [["2019-05-13", 1.0, 1.0], ["2019-05-14", 2.0, 1.0]])


def test_gaps_in_a_series_are_listed_longest_first():
    got = series.gaps(DAYS, longer_than_days=30)

    assert got == [{"days": 1013, "last_bar_before": "2018-08-17", "first_bar_after": "2021-05-26"}]
    assert series.gaps(DAYS[:3], longer_than_days=30) == []


def test_only_gaps_inside_the_dates_asked_about_are_listed():
    days = [date(2016, 1, 4), date(2017, 5, 31), date(2019, 7, 31), date(2020, 8, 14), date(2021, 5, 3), date(2026, 1, 5)]

    got = series.gaps(days, longer_than_days=30, starting_before=date(2021, 1, 1))

    # Longest first: 791 days, 513, 380, 262. The gap that starts on 3 May 2021 is after the date asked about.
    assert [g["last_bar_before"] for g in got] == ["2017-05-31", "2016-01-04", "2019-07-31", "2020-08-14"]


# --- comparing two files' bars (added 4 Dec 2026, after the earlier-ticker pull) ---
# A bar is (close, volume) on a day. Two files that hold the same bars on the days they
# share hold one instrument's history on those days; files that differ hold two.

def _bars(*rows):
    return {day: (close, volume) for day, close, volume in rows}


def test_two_files_with_the_same_bars_on_every_shared_day_are_reported_as_the_same():
    one = _bars(("2017-11-17", 10.0, 500.0), ("2017-11-20", 11.0, 600.0))
    other = _bars(("2017-11-16", 9.0, 400.0), ("2017-11-17", 10.0, 500.0), ("2017-11-20", 11.0, 600.0))

    got = series.compared(one, other)

    assert got == {"shared_days": 2, "same": 2, "first_same": "2017-11-17", "last_same": "2017-11-20",
                   "differ": 0, "first_differ": None, "last_differ": None}


def test_a_shared_day_with_another_close_or_another_volume_counts_as_differing():
    one = _bars(("2020-11-12", 10.0, 500.0), ("2020-11-13", 11.0, 600.0), ("2020-11-16", 12.0, 700.0))
    other = _bars(("2020-11-12", 10.0, 500.0), ("2020-11-13", 11.5, 600.0), ("2020-11-16", 12.0, 701.0))

    got = series.compared(one, other)

    assert (got["shared_days"], got["same"], got["differ"]) == (3, 1, 2)
    assert (got["first_differ"], got["last_differ"]) == ("2020-11-13", "2020-11-16")


def test_files_that_share_no_day_are_neither_the_same_nor_different():
    got = series.compared(_bars(("2018-10-30", 1.0, 1.0)), _bars(("2018-10-31", 1.0, 1.0)))

    assert got == {"shared_days": 0, "same": 0, "first_same": None, "last_same": None,
                   "differ": 0, "first_differ": None, "last_differ": None}


def test_pairs_of_files_holding_the_same_bars_are_found_among_many():
    dow = _bars(*[(f"2016-01-{d:02d}", 50.0 + d, 1000.0 + d) for d in range(4, 9)])
    files = {
        "DOW": dow,
        "DD": {**dow, "2019-06-03": (70.0, 5.0)},                      # the first five days are Dow's bars
        "XOM": _bars(*[(f"2016-01-{d:02d}", 80.0 + d, 2000.0 + d) for d in range(4, 9)]),
    }

    got = series.files_sharing_bars(files, at_least=5)

    assert got == [{"one": "DD", "other": "DOW", "same": 5, "first_same": "2016-01-04", "last_same": "2016-01-08"}]


# --- the bankruptcy-gap rule and one series from pieces (the owner, 4 Dec 2026) ---
# "No return across a gap over 30 days, and the name is gone at its last bar before the
# gap; post-gap bars are never joined on." A name's bars are therefore a list of
# STRETCHES. A return is only ever measured inside one stretch, or across a join that
# has been shown to be the same shares.

def _days(*texts):
    return [date.fromisoformat(text) for text in texts]


def test_a_gap_of_more_than_30_days_ends_a_stretch_and_the_later_bars_start_another():
    days = _days("2020-08-13", "2020-08-14", "2021-05-03", "2021-05-04")

    got = series.stretches(days, longer_than_days=30)

    assert got == [_days("2020-08-13", "2020-08-14"), _days("2021-05-03", "2021-05-04")]


def test_a_gap_of_exactly_30_days_does_not_end_a_stretch():
    days = _days("2020-01-01", "2020-01-31", "2020-03-02")           # 30 days, then 31

    got = series.stretches(days, longer_than_days=30)

    assert got == [_days("2020-01-01", "2020-01-31"), _days("2020-03-02")]


def test_a_series_with_no_bar_has_no_stretch():
    assert series.stretches([], longer_than_days=30) == []


def _piece(name, days, *, not_before=None, not_after=None, link=""):
    return {"piece": name, "days": _days(*days), "not_before": not_before, "not_after": not_after, "link": link}


def test_a_name_gone_at_a_bankruptcy_gap_is_marked_gone_and_the_later_bars_stand_alone():
    one = _piece("first", ["2020-08-13", "2020-08-14", "2021-05-03", "2021-05-04"])

    got = series.own_stretches([one], gap_days=30)

    assert [(s["first"], s["last"], s["ends"]) for s in got] == [
        (date(2020, 8, 13), date(2020, 8, 14), "gone"), (date(2021, 5, 3), date(2021, 5, 4), "end of the bars")]
    assert "262 days" in got[0]["why"]


def test_two_pieces_shown_to_be_the_same_shares_are_joined():
    earlier = _piece("earlier", ["2017-11-15", "2017-11-16", "2017-12-05"], not_after=date(2017, 11, 16), link="exact")
    first = _piece("first", ["2017-11-17", "2017-11-20"])

    got = series.own_stretches([first, earlier], gap_days=30)

    assert [(s["piece"], s["days"], s["ends"]) for s in got] == [
        ("earlier", _days("2017-11-15", "2017-11-16"), "joins the next"),
        ("first", _days("2017-11-17", "2017-11-20"), "end of the bars")]


def test_a_stretch_that_joins_the_next_says_what_kind_of_link_it_is():
    earlier = _piece("earlier", ["2017-11-15", "2017-11-16"], link="exact")
    first = _piece("first", ["2017-11-17"])

    got = series.own_stretches([earlier, first], gap_days=30)

    assert [s["link"] for s in got] == ["exact", ""]


def test_a_join_checked_on_price_counts_as_joined():
    earlier = _piece("earlier", ["2019-05-13", "2019-05-14"], link="checked on price")
    first = _piece("first", ["2019-05-15"])

    assert series.own_stretches([earlier, first], gap_days=30)[0]["ends"] == "joins the next"


def test_a_join_the_companys_own_filing_shows_to_be_one_share_for_one_counts_as_joined():
    # The owner, 4 Dec 2026: a return crosses a join where the company's filing shows one share became one
    # share with nothing handed out (Praxair into Linde plc).
    earlier = _piece("earlier", ["2018-10-29", "2018-10-30"], link="shown by a filing")
    first = _piece("first", ["2018-10-31"])

    got = series.own_stretches([earlier, first], gap_days=30)

    assert (got[0]["ends"], got[0]["link"]) == ("joins the next", "shown by a filing")


def test_a_join_a_filing_shows_is_not_one_for_one_gives_no_return_across_and_says_so():
    # Janus into Janus Henderson at 0.4719 of a share; a spin-off handed out on the join day.
    earlier = _piece("earlier", ["2017-05-25", "2017-05-26"], link="not one for one")
    first = _piece("first", ["2017-05-30"])

    got = series.own_stretches([earlier, first], gap_days=30)

    assert got[0]["ends"] == "no return across"
    assert "not one share for one" in got[0]["why"]


def test_another_companys_bars_under_the_same_name_are_never_joined_on():
    earlier = _piece("earlier", ["2016-10-28", "2016-10-31", "2016-11-01"], not_after=date(2016, 10, 31), link="never")
    first = _piece("first", ["2016-10-31", "2016-11-01", "2016-11-02"], not_before=date(2016, 11, 1))

    got = series.own_stretches([earlier, first], gap_days=30)

    assert [(s["last"], s["ends"]) for s in got] == [(date(2016, 10, 31), "gone"), (date(2016, 11, 2), "end of the bars")]


def test_a_ticker_passed_to_a_company_the_member_handed_out_gives_no_return_across_and_the_member_is_not_gone():
    # The owner, 7 Dec 2026: "a hold that contains a pass gets no return, at every horizon, as for AA's and
    # Arconic's months". Alcoa Inc. traded under AA to 31 October 2016. From 1 November the bars under AA are
    # the new Alcoa Corporation's, and the member traded on as ARNC: it did not stop trading, so its stretch
    # must not end "gone" (a hold would then be cut short at the last bar, the rule for a delisted name).
    earlier = _piece("earlier", ["2016-10-28", "2016-10-31", "2016-11-01"], not_after=date(2016, 10, 31), link=series.PASSED_ON)
    first = _piece("first", ["2016-10-31", "2016-11-01", "2016-11-02"], not_before=date(2016, 11, 1))

    got = series.own_stretches([earlier, first], gap_days=30)

    assert [(s["last"], s["ends"]) for s in got] == [(date(2016, 10, 31), "no return across"),
                                                    (date(2016, 11, 2), "end of the bars")]
    assert "handed out" in got[0]["why"] and "another key" in got[0]["why"]
    assert got[0]["link"] == ""


def test_the_labs_own_pieces_rule_alcoas_pass_the_way_the_other_passes_are_ruled():
    # The four passes (Alcoa to Arconic, Arconic to Howmet, Aaron's to PROG, Crane to Crane NXT) get one
    # rule. Three already end "no return across"; Alcoa's link was "never" until 7 Dec 2026.
    import csv

    from research.lab import prices

    with open(prices.default_files().pieces, encoding="utf-8", newline="") as handle:
        links = {(row["key"], row["piece"]): row["link"] for row in csv.DictReader(handle)}

    assert links[("AA", "earlier")] == series.PASSED_ON
    assert links[("PRG", "earlier")] == links[("CXT", "earlier")] == series.NOT_ONE_FOR_ONE


def test_a_join_nobody_has_ruled_on_is_said_to_be_not_ruled():
    earlier = _piece("earlier", ["2017-05-25", "2017-05-26"], link="not ruled")
    first = _piece("first", ["2017-05-30"])

    assert series.own_stretches([earlier, first], gap_days=30)[0]["ends"] == "not ruled"


def test_a_long_gap_between_two_pieces_is_a_gap_whatever_the_link_says():
    earlier = _piece("earlier", ["2016-12-02", "2016-12-05"], link="exact")
    first = _piece("first", ["2024-07-10"])

    got = series.own_stretches([earlier, first], gap_days=30)

    assert got[0]["ends"] == "gone"


def test_pieces_whose_own_days_overlap_are_refused():
    earlier = _piece("earlier", ["2020-11-13", "2020-11-16"], link="not ruled")
    first = _piece("first", ["2020-11-16", "2020-11-17"])

    with pytest.raises(ValueError, match="2020-11-16"):
        series.own_stretches([earlier, first], gap_days=30)


def test_a_piece_with_no_own_bar_is_refused():
    with pytest.raises(ValueError, match="no bar of its own"):
        series.own_stretches([_piece("earlier", ["2020-11-16"], not_after=date(2020, 1, 1))], gap_days=30)


# --- one series on two bases (registry phase-1.yaml, P1-C1; the owner, 4 Dec 2026) ---
# A fully adjusted close depends on the day it is asked for: once a dividend has gone ex,
# every earlier close is scaled by one factor and rounded to cents again. Two pulls of one
# name are the same series when (a) the constant between them is the factor the confirmed
# dividend implies, within 0.0005, and (b) on every shared day the later pull's close is
# that constant times the earlier pull's, within 1.5 cents.

def _scaled(closes: dict, factor: float) -> dict:
    return {day: round(close * factor, 2) for day, close in closes.items()}


EARLIER_PULL = {f"2026-11-{d:02d}": 40.0 + 0.37 * d for d in range(2, 28)}


def test_a_series_scaled_by_its_dividends_factor_and_rounded_to_cents_is_the_same_series():
    got = series.on_another_base(_scaled(EARLIER_PULL, 0.99), EARLIER_PULL, expected_factor=0.99)

    assert got["passes"] is True
    assert got["constant"] == pytest.approx(0.99, abs=0.0002)
    assert (got["constant_matches"], got["days_over"], got["shared_days"]) == (True, 0, 26)


def test_the_constant_is_the_ratio_of_the_two_sums_over_the_shared_days():
    later = {"2026-11-02": 9.0, "2026-11-03": 18.0, "2026-11-30": 500.0}
    earlier = {"2026-11-02": 10.0, "2026-11-03": 20.0, "2026-10-30": 1.0}

    got = series.on_another_base(later, earlier, expected_factor=0.9)

    assert got["constant"] == pytest.approx(27.0 / 30.0)          # only the two shared days
    assert got["shared_days"] == 2


def test_a_constant_that_is_not_the_dividends_factor_fails():
    got = series.on_another_base(_scaled(EARLIER_PULL, 0.99), EARLIER_PULL, expected_factor=0.9906)

    assert (got["constant_matches"], got["days_over"], got["passes"]) == (False, 0, False)


def test_a_constant_within_0_0005_of_the_dividends_factor_matches():
    got = series.on_another_base(_scaled(EARLIER_PULL, 0.99), EARLIER_PULL, expected_factor=0.9904)

    assert got["constant_matches"] is True


def test_one_day_more_than_a_cent_and_a_half_out_fails_and_is_named():
    later = _scaled(EARLIER_PULL, 0.99)
    later["2026-11-13"] = round(later["2026-11-13"] + 0.03, 2)

    got = series.on_another_base(later, EARLIER_PULL, expected_factor=0.99)

    assert (got["days_over"], got["passes"]) == (1, False)
    assert got["day_of_largest_gap"] == "2026-11-13"
    assert got["largest_gap"] == pytest.approx(0.03, abs=0.011)


def test_a_day_a_cent_out_is_inside_the_cent_and_a_half():
    later = _scaled(EARLIER_PULL, 0.99)
    later["2026-11-13"] = round(later["2026-11-13"] + 0.01, 2)

    got = series.on_another_base(later, EARLIER_PULL, expected_factor=0.99)

    assert (got["days_over"], got["passes"]) == (0, True)


def test_two_pulls_that_share_no_day_cannot_be_compared():
    with pytest.raises(ValueError, match="no day"):
        series.on_another_base({"2026-11-02": 1.0}, {"2026-11-03": 1.0}, expected_factor=1.0)


# --- which files and which days make up a name's pieces ---
# The saved files, as the pulls wrote them: {"rows": [[day, close, volume], ...]}, and
# for a name whose two as-of answers were not one series, the second answer under
# "other_rows". `load(piece, key)` gives the raw file of a pull ("first" or "earlier").

def _file(*days, other=None):
    payload = {"rows": [[day, 10.0, volume] for day, volume in days]}
    if other is not None:
        payload["other_rows"] = [[day, 10.0, volume] for day, volume in other]
    return payload


def _loader(files):
    return lambda piece, key: files.get((piece, key))


def test_a_name_with_no_ruling_is_one_piece_of_every_traded_day():
    load = _loader({("first", "AAPL"): _file(("2016-01-04", 5.0), ("2016-01-05", 0.0), ("2016-01-06", 7.0))})

    got = series.pieces_for("AAPL", piece_rows=[], ruling=None, load=load)

    assert got == [{"piece": "first", "days": _days("2016-01-04", "2016-01-06"), "not_before": None,
                    "not_after": None, "link": ""}]             # the day with no volume is not a traded day


def test_a_ruling_that_ends_a_series_bounds_its_one_piece():
    load = _loader({("first", "PAY"): _file(("2018-08-17", 5.0), ("2021-05-26", 5.0))})
    ruling = {"key": "PAY", "ruling": "end", "not_before": "", "not_after": "2018-08-17"}

    got = series.pieces_for("PAY", piece_rows=[], ruling=ruling, load=load)

    assert (got[0]["not_before"], got[0]["not_after"]) == (None, date(2018, 8, 17))


def test_a_name_with_piece_rows_is_built_from_each_pulls_file():
    load = _loader({("earlier", "LIN"): _file(("2018-10-29", 5.0), ("2018-10-30", 5.0)),
                    ("first", "LIN"): _file(("2018-10-31", 5.0))})
    rows = [{"key": "LIN", "piece": "earlier", "not_before": "", "not_after": "2018-10-30", "link": "not ruled"},
            {"key": "LIN", "piece": "first", "not_before": "2018-10-31", "not_after": "", "link": ""}]

    got = series.pieces_for("LIN", piece_rows=rows, ruling=None, load=load)

    assert [(p["piece"], p["days"], p["not_before"], p["not_after"], p["link"]) for p in got] == [
        ("earlier", _days("2018-10-29", "2018-10-30"), None, date(2018, 10, 30), "not ruled"),
        ("first", _days("2018-10-31"), date(2018, 10, 31), None, "")]


def test_piece_rows_replace_a_ruling_on_the_first_file():
    # VAL: the earlier-ticker answer replaces the first pull's file, which held another company's bars.
    load = _loader({("earlier", "VAL"): _file(("2016-04-01", 5.0)), ("first", "VAL"): _file(("2016-04-01", 9.0))})
    rows = [{"key": "VAL", "piece": "earlier", "not_before": "", "not_after": "", "link": ""}]
    ruling = {"key": "VAL", "ruling": "cut before", "not_before": "2019-07-31", "not_after": ""}

    got = series.pieces_for("VAL", piece_rows=rows, ruling=ruling, load=load)

    assert [(p["piece"], p["not_before"]) for p in got] == [("earlier", None)]


def test_an_earlier_piece_saved_as_the_first_files_second_answer_is_found_there():
    # BMS: the first pull saved the later answer as "rows" and the earlier answer as "other_rows".
    load = _loader({("first", "BMS"): _file(("2019-05-15", 5.0), other=[("2019-05-13", 5.0), ("2019-05-14", 5.0)])})
    rows = [{"key": "BMS", "piece": "earlier", "not_before": "", "not_after": "2019-05-14", "link": "checked on price"},
            {"key": "BMS", "piece": "first", "not_before": "2019-05-15", "not_after": "", "link": ""}]

    got = series.pieces_for("BMS", piece_rows=rows, ruling=None, load=load)

    assert [(p["piece"], p["days"]) for p in got] == [("earlier", _days("2019-05-13", "2019-05-14")),
                                                      ("first", _days("2019-05-15"))]


def test_a_name_with_no_price_file_has_no_piece():
    assert series.pieces_for("ACE", piece_rows=[], ruling=None, load=_loader({})) == []


def test_a_piece_row_whose_file_is_missing_is_an_error_not_a_shorter_series():
    rows = [{"key": "LIN", "piece": "earlier", "not_before": "", "not_after": "2018-10-30", "link": "not ruled"},
            {"key": "LIN", "piece": "first", "not_before": "2018-10-31", "not_after": "", "link": ""}]

    with pytest.raises(FileNotFoundError, match="LIN"):
        series.pieces_for("LIN", piece_rows=rows, ruling=None, load=_loader({("first", "LIN"): _file(("2018-10-31", 5.0))}))


def test_a_few_bars_alike_by_chance_are_not_a_pair():
    one = _bars(("2016-01-04", 10.0, 100.0), ("2016-01-05", 11.0, 100.0))
    other = _bars(("2016-01-04", 10.0, 100.0), ("2016-01-05", 12.0, 100.0))

    assert series.files_sharing_bars({"A": one, "B": other}, at_least=2) == []
