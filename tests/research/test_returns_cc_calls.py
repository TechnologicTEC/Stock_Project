"""The last six calls of the returns (rulings CC and GG): what is asked for, no more than three at each place, and every try counted."""
from __future__ import annotations

import json
from datetime import date

import pytest

from research.workstreams.phase_2 import returns_cc_calls as calls


def test_the_calls_are_the_three_and_the_three_ruling_cc_names():
    assert calls.MOST == 3
    assert [(event.split()[0], accession) for event, _, accession in calls.FILINGS] == [("PFE", "0001193125-20-294847"), ("HOT", "0001104659-16-120268"), ("OXY", "0001140361-20-016673")]
    assert [(ask["symbol"], ask["which"]) for ask in calls.closes_asked()] == [("ONL", "second"), ("KLG", "first"), ("NLOP", "first")]


def test_a_close_is_asked_as_the_earlier_pulls_asked_it():
    asked = {ask["symbol"]: ask for ask in calls.closes_asked()}
    assert (asked["ONL"]["first"], asked["ONL"]["last"], asked["ONL"]["asof"]) == (date(2021, 10, 16), date(2021, 11, 29), date(2021, 11, 29))
    assert (asked["KLG"]["first"], asked["KLG"]["last"], asked["KLG"]["asof"]) == (date(2023, 9, 2), date(2023, 10, 9), date(2023, 10, 9))


def test_every_try_is_counted_and_none_is_made_over_three(tmp_path):
    names = ["a", "b", "c"]
    assert calls.left(names, tmp_path) == names
    calls.note(tmp_path, "a")                                       # a try that failed: the file was never saved, and it is spent all the same
    assert calls.left(names, tmp_path) == ["b", "c"]
    calls.note(tmp_path, "b"), calls.note(tmp_path, "c")
    assert calls.left(names, tmp_path) == [] and len(json.loads((tmp_path / calls.TRIES).read_text(encoding="utf-8"))) == 3
    with pytest.raises(SystemExit, match="None was made"):
        calls.left(["d"], tmp_path)
    with pytest.raises(SystemExit, match="once"):
        calls.note(tmp_path, "a")


def test_the_two_records_of_tries_are_not_the_reviews_nor_part_bs():
    assert calls.SEC_FOLDER == "returns_cc" and calls.ALPACA_FOLDER == "phase2_returns_cc"


def test_every_event_the_filings_were_read_for_is_decided_and_one_that_goes_in_has_its_terms_and_its_day():
    from research.workstreams.phase_2 import returns_b_said as part_b
    from research.workstreams.phase_2 import returns_cc_said as said

    rows, decided = part_b.rows_of(said.SAID), part_b.rows_of(said.DECIDED)
    assert part_b.undecided(rows, decided) == []
    assert {row["key"] for row in decided if row["goes_in"] == "yes"} == {"PFE", "HOT", "O"} and {row["key"] for row in decided if row["goes_in"] == "no"} == {"OXY", "K", "WPC"}


def test_what_the_three_answers_decide_is_what_the_judge_found_and_ruling_v_holds():
    from research.workstreams.phase_2 import returns_cc_said as said

    judged = {one["key"]: one for one in json.loads((said.HERE / "results" / "returns_cc_closes.json").read_text(encoding="utf-8"))["each"]}
    decided = {row["key"]: row["goes_in"] for row in said.rows_of(said.DECIDED)}
    assert set(judged) == {"O", "K", "WPC"}
    for key, one in judged.items():
        assert decided[key] == ("yes" if one["the_check"]["passes"] and one["measured"]["over_one_point"] else "no"), key


def test_the_count_right_for_a_day_is_the_nearest_on_its_own_side_of_the_offer():
    from research.workstreams.phase_2 import returns_dupont as dupont

    counts = [(date(2020, 12, 31), 734.0), (date(2021, 2, 10), 538.0), (date(2021, 4, 30), 532.0)]
    assert dupont.right_for(date(2021, 1, 29), counts) == counts[0]                                  # 12 days from the later count, and before the offer
    assert dupont.right_for(date(2021, 2, 26), counts) == counts[1] and dupont.right_for(date(2021, 4, 1), counts) == counts[2]


def test_only_the_days_named_may_differ_and_each_only_in_the_figures_its_ruling_changes():
    from research.workstreams.phase_2 import returns_cc_compare as compare

    def row(key, day, returns=(1.0, 1.0), momentum=(1.0, 1.0), count=(1.0, 1.0)):
        return {"key": key, "day": day, **{f"{name}_{side}": pair[at] for name, pair in (("returns", returns), ("momentum", momentum), ("count", count)) for at, side in enumerate(("before", "after"))}}

    named = {("AA", 1): {"returns", "momentum"}, ("BB", 1): {"momentum", "count"}}
    right = [row("AA", 1, (0.9, 1.0), (0.9, 1.0)), row("BB", 1, momentum=(0.97, 1.0), count=(0.97, 1.0))]
    assert compare.wrong(right, named) == []
    assert compare.wrong(right[:1], named) == ["BB 1: named by a ruling, and nothing changed"]
    assert compare.wrong(right + [row("CC", 1, (0.9, 1.0))], named) == ["CC 1: changed in returns, and no ruling of this session names it"]
    assert compare.wrong([right[0], row("BB", 1, (1.0, 1.1), (0.97, 1.0), (0.97, 1.0))], named) == ["BB 1: changed in count, momentum, returns, where its ruling changes count, momentum"]


def test_the_days_named_are_aimcos_by_ff_and_the_events_that_went_in_by_cc_and_gg():
    from research.workstreams.phase_2 import returns_cc_compare as compare

    named = compare.named()
    assert named["AIV", date(2019, 2, 21)] == {"momentum", "count"} and named["PFE", date(2020, 11, 17)] == named["HOT", date(2016, 5, 13)] == named["O", date(2021, 11, 15)] == {"returns", "momentum"}
    assert len(named) == 4


# --- what the answers are judged by ------------------------------------------------------------------

BARS = [["2021-11-15", 21.3, 100.0, 22.0], ["2021-11-16", 21.0, 90.0, 21.0]]
MARKET = [date(2021, 11, 12), date(2021, 11, 15), date(2021, 11, 16)]
ORION, OTHER = ("0001873923", "Orion Office REIT Inc."), ("0001768206", "Oxford Northeast Ltd.")


def _judged(second, *copies):
    return calls.realty_income(BARS, second, MARKET, [(day, {"ONL": who} if who else {}) for day, who in copies])


def test_realty_income_passes_on_one_series_and_later_copies_that_all_give_orion_whatever_an_older_copy_says():
    good = _judged(BARS, (date(2021, 10, 1), OTHER), (date(2021, 11, 1), ORION), (date(2021, 12, 1), ORION))
    assert good["passes"] and good["close_on_the_day"] == 21.3 and good["later_copies"] == {"2021-12-01": "0001873923"}


def test_realty_income_fails_on_another_series_a_later_copy_that_says_otherwise_or_no_later_copy():
    assert not _judged([["2021-11-15", 25.0, 100.0, 22.0]], (date(2021, 12, 1), ORION))["passes"]
    assert not _judged(BARS, (date(2021, 12, 1), ORION), (date(2021, 12, 20), OTHER))["passes"]
    assert not _judged(BARS, (date(2021, 11, 1), ORION))["passes"]
    assert not _judged(BARS, (date(2021, 12, 1), None))["passes"]


def test_ruling_v_puts_right_only_what_is_over_one_point_off():
    assert calls.over_one_point(100.0, 80.0, 1.25, 0.25, 88.0) == {"the_labs_day": 0.0, "a_holders_day": 0.02, "gap": -0.02, "over_one_point": True}
    assert calls.over_one_point(100.0, 80.0, 1.25, 0.25, 82.0)["over_one_point"] is False
