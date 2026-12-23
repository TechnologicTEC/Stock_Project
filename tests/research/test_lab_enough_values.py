"""
The script that shows, before a workstream's first entry runs, that every member of its combination and the combination itself
give enough values (the owner, 24 Dec 2026: ""Enough values" means at least 20 names with a value in at least half of the
window's months, in both indexes; a script shows it for every member before the first entry runs"). On made-up numbers and
small git repositories of the tests' own. Beside each refusal is a control that gets through.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import pytest

from research.lab import calendar, enough_values
from research.lab.features import combination, interface
from tests.research.test_lab_registry_combination import _good, _put, _ran, _without_three

KEYS = [f"N{i:02d}" for i in range(25)]
MONTHS = [calendar.Month(f"2020-{n:02d}", date(2020, n, 1) - timedelta(days=1), date(2020, n, 1)) for n in range(1, 11)]          # ten months


def _panel():
    return interface.Panel(None, MONTHS, {month.label: KEYS for month in MONTHS}, universe="sp500")


def _member(entry_id: str, names_in: dict | None = None, *, same: bool = False) -> interface.Feature:
    """names_in: {the month's number: how many names have a value}; 25 in any other."""
    def compute(view, as_of):
        n = (names_in or {}).get(int(view.month.label[5:]), 25)
        return pd.Series({key: 1.0 if same else float(i) for i, key in enumerate(KEYS[:n])}, dtype=float)

    return interface.Feature(interface.Label(entry_id, "ws-02", ("made-up numbers",), "none", 1, "none"), compute)


def _combination(*members):
    return combination.of("WS02-ALL", "ws-02", list(members) or [_member(f"WS02-{one}") for one in ("ONE", "TWO", "THREE")])


def test_twenty_names_in_half_of_the_months_are_enough_and_in_one_month_fewer_are_not():
    half = _member("WS02-HALF", {n: 19 for n in range(1, 6)})                             # 20 or more in 5 of the 10
    less = _member("WS02-LESS", {n: 19 for n in range(1, 7)})                             # in 4 of the 10

    got = enough_values.measured(_combination(half, less, _member("WS02-FULL")), _panel(), MONTHS)

    assert [(one, got["entries"][one]["months_with_20_names"], got["entries"][one]["enough"]) for one in ("WS02-HALF", "WS02-LESS", "WS02-FULL")] == [
        ("WS02-HALF", 5, True), ("WS02-LESS", 4, False), ("WS02-FULL", 10, True)]
    assert got["months"] == 10 and got["not_enough"] == ["WS02-LESS"]


def test_the_combination_itself_is_measured_beside_its_members():
    """Two of its three members are blank for six months, so in those a name has one rank of three, and no value."""
    blank = {n: 0 for n in range(1, 7)}
    got = enough_values.measured(_combination(_member("WS02-ONE", blank), _member("WS02-TWO", blank), _member("WS02-THREE")), _panel(), MONTHS)

    assert list(got["entries"]) == ["WS02-ONE", "WS02-TWO", "WS02-THREE", "WS02-ALL"]
    assert got["entries"]["WS02-ALL"]["months_with_20_names"] == 4 and "WS02-ALL" in got["not_enough"]


def test_the_combination_is_measured_on_the_values_its_own_feature_gives():
    feature = _combination(_member("WS02-ONE", {3: 0}), _member("WS02-TWO", {3: 21}), _member("WS02-THREE", {3: 0}))
    view = _panel().at(MONTHS[2].as_of)

    alone = combination.combined({one.label.id: one.values(view) for one in feature.members}, view.keys())

    pd.testing.assert_series_equal(alone, feature.values(view))
    assert alone.notna().sum() == 0 and enough_values.measured(feature, _panel(), MONTHS)["entries"]["WS02-ALL"]["months_with_20_names"] == 9


def test_what_is_shown_of_each_entry():
    got = enough_values.measured(_combination(_member("WS02-ONE", {1: 0, 10: 21}), _member("WS02-TWO")), _panel(), MONTHS)["entries"]["WS02-ONE"]

    assert got == {"months_with_20_names": 9, "enough": True, "first_month": "2020-02", "last_month": "2020-10",
                   "names_in_the_middle_month": 25, "months_with_20_names_and_two_values": 9}


def test_a_month_where_every_name_has_the_same_value_is_said_beside_and_does_not_count_against():
    """The owner's rule counts names. The harness also asks for two different values, and refuses the run without them."""
    got = enough_values.measured(_combination(_member("WS02-ONE", same=True), _member("WS02-TWO")), _panel(), MONTHS)["entries"]["WS02-ONE"]

    assert (got["months_with_20_names"], got["enough"], got["months_with_20_names_and_two_values"]) == (10, True, 0)


# --- when it may be shown ------------------------------------------------------------------------------------------

def test_a_combination_as_registered_and_with_no_run_yet_may_be_shown(tmp_path):
    enough_values.refuse_unless_ready(_combination(), _put(tmp_path, _good()))


def test_a_combination_of_other_members_than_the_registrys_list_is_refused(tmp_path):
    path = _put(tmp_path, _good())
    two = _combination(_member("WS02-ONE"), _member("WS02-TWO"))
    with pytest.raises(enough_values.NotYet, match="WS02-THREE"):
        enough_values.refuse_unless_ready(two, path)

    enough_values.refuse_unless_ready(two, _put(tmp_path, _without_three()))              # taken out by a dated line: the same feature passes


def test_nothing_is_shown_once_an_entry_has_run(tmp_path):
    path = _put(tmp_path, _good())
    _ran(tmp_path)

    with pytest.raises(enough_values.NotYet, match="WS02-ONE_sp500_record1.json"):
        enough_values.refuse_unless_ready(_combination(), path)


def test_a_registration_the_check_would_name_is_refused(tmp_path):
    data = _good()
    data["questions"][3]["tier"] = "A"

    with pytest.raises(enough_values.NotYet, match="tier is 'A'"):
        enough_values.refuse_unless_ready(_combination(), _put(tmp_path, data))


def test_a_file_with_no_combination_is_refused(tmp_path):
    data = _good()
    del data["questions"][3]

    with pytest.raises(enough_values.NotYet, match="no entry WS02-ALL"):
        enough_values.refuse_unless_ready(_combination(), _put(tmp_path, data))


def test_its_result_is_not_taken_for_a_run():
    """The harness counts files named <ENTRY-ID>_<index>.json; this one's name is no entry's."""
    assert (enough_values.file_name("sp500"), enough_values.file_name("sp400")) == ("enough_values_sp500.json", "enough_values_sp400.json")
