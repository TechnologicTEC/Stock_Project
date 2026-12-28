"""The counts ruled for named months (rulings J, O and L2) and the seventh build's row-by-row rule (ruling L1, 28 Dec 2026), on made-up figures and on the committed table."""
from datetime import date

import pandas as pd
import pytest

from research.lab import market_cap, ruled_counts, universe
from research.workstreams.phase_2 import feature_tables_record as record
from research.workstreams.phase_2 import market_caps_checks as checks
from research.workstreams.phase_2 import market_caps_seventh_changes as seventh

HEAD = "index,key,cik,first_as_of,last_as_of,months,count,count_on,form,filed,accession,ruling\n"
COUNT = "sp500,A,1,2020-01-31,2020-02-28,2,100,2019-12-31,10-K,2020-01-20,acc-1,J\n"
BLANK = "sp400,B,2,2020-01-31,2020-01-31,1,blank,,,,,J\n"
FACTS = {"facts": {"us-gaap": {"CommonStockSharesOutstanding": {"units": {"shares": [{"end": "2019-12-31", "val": 100, "accn": "acc-1", "filed": "2020-01-20", "form": "10-K"}]}}}}}
JAN = date(2020, 1, 31)


def table(tmp_path, body):
    path = tmp_path / "rulings.csv"
    path.write_text(HEAD + body, encoding="utf-8")
    return ruled_counts.read(path)


def asked(rows, **changes):
    return ruled_counts.on(rows, **{"index": "sp500", "key": "A", "as_of": JAN, "cik": "1", "companyfacts": FACTS, **changes})


def test_a_month_in_the_table_is_given_its_count_and_no_other_month_or_index_is(tmp_path):
    rows = table(tmp_path, COUNT + BLANK)
    assert asked(rows) == {"count": 100.0, "on": date(2019, 12, 31), "filed": date(2020, 1, 20), "ruling": "J"}
    assert asked(rows, as_of=date(2020, 3, 31)) is None and asked(rows, index="sp400") is None and asked(rows, key="C") is None
    assert asked(rows, index="sp400", key="B", cik="2") == {"count": None, "on": None, "filed": None, "ruling": "J"}


def test_another_company_and_a_count_the_report_does_not_hold_are_refused(tmp_path):
    rows = table(tmp_path, COUNT)
    with pytest.raises(ruled_counts.NotAsRuled, match="company"):
        asked(rows, cik="9")
    for facts in (None, {"facts": {}}, {"facts": {"us-gaap": {"CommonStockSharesOutstanding": {"units": {"shares": [{"end": "2019-12-31", "val": 101, "accn": "acc-1", "filed": "2020-01-20"}]}}}}}):
        with pytest.raises(ruled_counts.NotAsRuled, match="report"):
            asked(rows, companyfacts=facts)


@pytest.mark.parametrize("body, says", [(COUNT + COUNT, "two rows"), (COUNT.replace(",100,", ",many,"), "count"), (COUNT.replace("2020-01-20", "2020-02-20"), "filed"),
                                        (COUNT.replace(",J\n", ",\n"), "ruling")])
def test_a_table_that_is_not_whole_is_refused(tmp_path, body, says):
    with pytest.raises(ruled_counts.NotAsRuled, match=says):
        table(tmp_path, body)


def test_a_row_must_open_exactly_its_months(tmp_path):
    rows = table(tmp_path, COUNT + BLANK)
    whole = [("sp500", "A", JAN), ("sp500", "A", date(2020, 2, 28)), ("sp400", "B", JAN)]
    assert ruled_counts.not_opened(rows, whole) == []
    assert len(ruled_counts.not_opened(rows, whole[1:])) == 1 and len(ruled_counts.not_opened(rows, [*whole, ("sp500", "A", date(2020, 2, 14))])) == 1


# --- the market cap by a ruled count ----------------------------------------------------------------------------------

def day_of(ruled, **changes):
    counts = market_cap.accepted_counts({"cover page": [{"on": date(2020, 1, 10), "filed": date(2020, 1, 20), "value": 150_000_000}], "engine tag": []}, [])
    return market_cap.v1_on_day(**{"counts": counts, "as_of": JAN, "raw_close": 10.0, "splits": [], "ruled": ruled, **changes})


RULED = {"count": 100_000_000.0, "on": date(2019, 12, 31), "filed": date(2020, 1, 20), "ruling": "J"}


def test_the_ruled_count_takes_the_place_of_the_one_in_use():
    assert day_of(None)["market_cap"] == 1.5e9
    got = day_of(RULED)
    assert got["market_cap"] == 1e9 and got["shares"] == 100_000_000 and got["counted_on"] == date(2019, 12, 31) and got["age_days"] == 31
    assert got["source"] == "engine tag" and got["how"] == market_cap.BY_COUNT_RULING and got["why"] is None


def test_a_split_after_the_ruled_counts_filing_scales_it():
    assert day_of(RULED, splits=[(date(2020, 1, 25), 2.0)])["shares"] == 200_000_000


def test_a_month_ruled_blank_has_no_market_cap_and_says_why():
    got = day_of({"count": None, "on": None, "filed": None, "ruling": "J"})
    assert got["market_cap"] is None and got["why"] == market_cap.RULED_BLANK and got["shares"] == 150_000_000


def test_the_rulings_on_counts_can_be_left_out_by_name_and_two_rulings_on_one_month_are_refused():
    assert day_of(RULED, rulings=market_cap.RULINGS - {market_cap.COUNTS_RULED})["market_cap"] == 1.5e9
    with pytest.raises(ValueError, match="two rulings"):
        day_of(RULED, class_ruling="average")


def test_the_universe_row_hands_the_ruled_count_on():
    given = dict(key="A", universe="sp500", month="2020-02", as_of=JAN, cik="1", sic=None, industry=None, bars=[(JAN, 10.0, 5.0)], splits=[],
                 counts=market_cap.accepted_counts({"cover page": [], "engine tag": []}, []))
    assert universe.row(**given)["market_cap"] is None and universe.row(**given, ruled=RULED)["market_cap"] == 1e9


# --- the committed table, held to the lists it was ruled from -----------------------------------------------------------

def test_the_committed_table_is_the_known_months_and_ruling_os_two_names():
    rows = {(row["index"], row["key"], row["first_as_of"].isoformat(), row["last_as_of"].isoformat(), row["months"]): row for row in ruled_counts.read()}
    known = checks.read_rows(checks.KNOWN_WRONG, checks.KNOWN_FIELDS) + checks.read_rows(checks.KNOWN_BY_O, checks.KNOWN_FIELDS)
    want = {(one["index"], one["key"], one["first_as_of"], one["last_as_of"], int(one["months"])): one for one in known if one["seventh_build"] != checks.AS_IT_IS}
    assert set(rows) == set(want) and {one["key"] for one in known} - {place[1] for place in rows} == {"CZR"}
    for place, row in rows.items():
        assert row["count"] == (None if want[place]["seventh_build"] == checks.BLANK else float(want[place]["seventh_build"])) and row["cik"] == want[place]["cik"], place
    assert sum(row["months"] for row in rows.values()) == 81 and {row["key"] for row in rows.values()} == {"CPAY", "GXO", "JBHT", "PCG", "RGA", "PR", "AA", "GNW", "DLTR"}


# --- ruling L1: every changed row by name ---------------------------------------------------------------------------------

def one(key, how, day=JAN, index="sp500", columns=("market_cap", "shares"), had=1.0, has=2.0):
    return {"index": index, "as_of": day, "key": key, "put_down_to": how, "columns": list(columns), "before": had, "after": has}


MONTHS = {("sp500", "CPAY", JAN): "J"}


def test_a_named_name_by_its_own_cause_passes_and_the_moves_are_counted():
    got = seventh.judge([one("CPAY", seventh.BY_COUNTS), one("AIV", seventh.BY_RETURNS, has=None)], MONTHS)
    assert got["passes"] and got["against_the_rule"] == [] and got["blanked"] == [["sp500", "AIV", "2020-01-31"]] and got["new"] == []


@pytest.mark.parametrize("bad", [one("XYZ", seventh.BY_RETURNS), one("ENOV", seventh.BY_RETURNS), one("XYZ", seventh.BY_COUNTS), one("CPAY", seventh.BY_COUNTS, day=date(2020, 2, 28)),
                                 one("CPAY", seventh.BY_RETURNS, day=date(2020, 2, 28)), one("AIV", None), one("AIV", seventh.BY_RETURNS, columns=("market_cap", "close")),
                                 one("AIV", seventh.BY_RETURNS, columns=("sector",))])
def test_any_other_changed_row_stops_it(bad):
    got = seventh.judge([one("CPAY", seventh.BY_COUNTS), bad], MONTHS)
    assert not got["passes"] and len(got["against_the_rule"]) == 1


def test_a_ruled_month_that_did_not_change_stops_it():
    got = seventh.judge([one("AIV", seventh.BY_RETURNS)], MONTHS)
    assert not got["passes"] and got["ruled_and_not_changed"] == ["sp500 CPAY 2020-01-31"]


def test_the_names_are_the_ones_the_ruling_gives():
    assert set(seventh.RETURNS_NAMES) == {"CBSH", "TR", "MDC", "CHTR", "DWDP", "AIV"}


# --- the record of the hashes -----------------------------------------------------------------------------------------------

def frames():
    before = pd.DataFrame({"date": [JAN] * 4, "ticker": list("ABCD"), "sic": ["1", "2", "3", None], "sector": ["x", "y", "z", None], "market_cap": [1.0, 2.0, None, None]})
    return before, before.assign(market_cap=[1.5, None, 3.0, None])


def test_the_counts_that_move_must_be_the_ones_the_comparison_names():
    before, after = frames()
    moved = record.moves(before, after)
    assert moved["blanked"] == ["B 2020-01-31"] and moved["new"] == ["C 2020-01-31"] and moved["rows_the_same"] and moved["sectors_the_same"]
    named = {"passes": True, "blanked": [["sp500", "B", "2020-01-31"]], "new": [["sp500", "C", "2020-01-31"]]}
    assert record.as_ruled({"sp500": moved}, named)
    assert not record.as_ruled({"sp500": moved}, {**named, "blanked": []}) and not record.as_ruled({"sp500": moved}, {**named, "passes": False})
    assert not record.as_ruled({"sp500": moved}, {**named, "new": [*named["new"], ["sp400", "C", "2020-01-31"]]})
    assert not record.as_ruled({"sp500": {**moved, "sectors_the_same": False}}, named)
