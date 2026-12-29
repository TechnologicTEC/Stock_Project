"""The comparison of the checking session's own values with the features' own (research/reviews/ws_18/compare_values.py),
on made-up tables. The rule it applies is the one committed in own_values.py before any value of the features was read."""
from datetime import date

from research.lab.features import interface
from research.reviews.ws_18 import compare_values as compare
from research.reviews.ws_18 import own_values as own
from tests.research.ws_18.test_review_own_values import DAY, MONTH, RD2, cf, rd, tables

NAMES = [f"N{i:02d}" for i in range(22)]


def given():
    """A month of 22 names: research spending for 21 of them (one under the second tag), a cash flow for all, two of them equal."""
    figures = [rd(key, float(3 + i)) for i, key in enumerate(NAMES[:20])] + [rd("N20", 7.0, tag=RD2)]
    figures += [cf(key, float(40 - 3 * i)) for i, key in enumerate(NAMES)] + [cf("N21", 40.0, end=date(2019, 9, 30), public=date(2019, 11, 5), kind="twelve months")]
    return tables(figures, sics=[{"date": DAY, "key": key, "sic": "6021" if key == "N05" else "3674"} for key in NAMES])


def made():
    lab_tables = given()
    mine = own.every_month([MONTH], {"2020-03": NAMES}, lab_tables)
    panel = interface.Panel(None, [MONTH], {"2020-03": NAMES}, universe="sp500", tables=lab_tables)
    theirs, behind = compare.of_the_features(panel, [MONTH])
    return mine, theirs, behind


def test_the_features_own_values_are_the_own_versions_on_a_made_up_month():
    mine, theirs, behind = made()
    got = compare.compared(mine, theirs, behind)
    assert got["the_same"] is True
    for entry in own.ENTRIES:
        one = got["each"][entry]
        assert one["member_months"] == 22 and one["differences"] == []
        assert one["with_a_value_in_both"] == one["the_same_to_the_last_digit"] == len(theirs[entry]["2020-03"]) > 0
    assert len(theirs["WS18-RDM"]["2020-03"]) == 21 and len(theirs["WS18-OCFP"]["2020-03"]) == 21         # the bank has no cash flow value
    assert got["the_combination_of_the_features_two"]["differences"] == []
    assert got["figures_behind"]["research_and_development"] == {"with_a_figure_in_both": 21, "the_same_tag_period_and_day": 21, "differences": []}


def test_a_value_changed_on_either_side_is_named():
    mine, theirs, behind = made()
    theirs["WS18-RDM"]["2020-03"]["N03"] *= 1.001
    del theirs["WS18-OCFP"]["2020-03"]["N07"]
    got = compare.compared(mine, theirs, behind)
    assert got["the_same"] is False
    rdm, ocfp = got["each"]["WS18-RDM"], got["each"]["WS18-OCFP"]
    assert (rdm["values apart"], rdm["the_same_to_the_last_digit"], rdm["months_the_same"]) == (1, 20, 0)
    assert [(one["month"], one["key"], one["kind"]) for one in rdm["differences"]] == [("2020-03", "N03", "values apart")]
    assert (ocfp["a value here only"], ocfp["a value in the features only"]) == (1, 0)
    assert got["each"]["WS18-ALL"]["differences"] == []                               # the features' own combination was not touched


def test_the_combination_of_the_features_two_isolates_its_arithmetic():
    mine, theirs, behind = made()
    theirs["WS18-ALL"]["2020-03"]["N02"] += 1e-6
    got = compare.compared(mine, theirs, behind)
    assert [one["key"] for one in got["the_combination_of_the_features_two"]["differences"] if one["kind"] == "values apart"] == ["N02"]
    assert got["each"]["WS18-RDM"]["differences"] == [] and got["each"]["WS18-OCFP"]["differences"] == []


def test_a_figure_from_another_tag_period_or_day_is_named():
    mine, theirs, behind = made()
    behind["research_and_development"]["2020-03"]["N20"] = (own.TAGS["research_and_development"][0], date(2019, 12, 31), date(2020, 2, 20))
    behind["operating_cash_flow"]["2020-03"]["N01"] = (own.TAGS["operating_cash_flow"][0], date(2019, 12, 31), date(2020, 2, 21))
    got = compare.compared(mine, theirs, behind)
    assert got["the_same"] is False
    assert got["figures_behind"]["research_and_development"]["the_same_tag_period_and_day"] == 20
    assert [one["key"] for one in got["figures_behind"]["operating_cash_flow"]["differences"]] == ["N01"]


def test_the_own_versions_file_is_held_to_its_hash(tmp_path):
    mine, _, _ = made()
    path = tmp_path / "own_values_sp500.parquet"
    mine.to_parquet(path, index=False)
    import hashlib

    right = hashlib.sha256(path.read_bytes()).hexdigest()
    assert len(compare.own_values_held(path, {"values_file": {"sha256": right}, "sha256_of_every_value": own.hash_of(mine)})) == 22
    try:
        compare.own_values_held(path, {"values_file": {"sha256": "0" * 64}, "sha256_of_every_value": own.hash_of(mine)})
    except compare.NotTheValuesCommitted as error:
        assert "is not the file" in str(error)
    else:
        raise AssertionError("a file with another hash was read")
