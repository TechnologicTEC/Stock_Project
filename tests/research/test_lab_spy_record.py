"""The fund's own record of SPY's distributions, and Alpaca's list held against it (research/lab/spy_record.py;
the owner, 12 Dec 2026, session 4: "Hold ALL of Alpaca's 41 listed dividends against that record, not only the two
quarters, and bring me any other that differs", and: "a total may show a quarter is missing, but each amount comes
from a record that states it"). Made-up workbooks and made-up amounts only."""
from __future__ import annotations

import hashlib
from datetime import date

import openpyxl
import pytest

from research.lab import spy_record

HEAD = ["FUND NAME", "TICKER", "CUSIP", "EX-DATE", "RECORD DATE", "PAYABLE DATE", "DIVIDEND ($)", "SHORT TERM CAPITAL GAIN ($)",
        "LONG TERM CAPITAL GAIN ($)", "FREQUENCY"]


def _book(tmp_path, rows: list[list], *, head=HEAD, name="h.xlsx"):
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.title = "dividend"
    sheet.append(head)
    for row in rows:
        sheet.append(row)
    path = tmp_path / name
    book.save(path)
    return path, hashlib.sha256(path.read_bytes()).hexdigest()


def _spy(ex: str, amount: str, *, short="", long="") -> list:
    return ["SPDR S&P 500 ETF Trust", "SPY", "78462F103", ex, ex, ex, amount, short, long, "Quarterly"]


def test_the_record_is_spys_rows_with_the_day_and_the_amount_as_the_file_prints_them(tmp_path):
    path, sha = _book(tmp_path, [_spy("06/17/2016", "1.078442"), ["SPDR Dow Jones", "DIA", "x", "03/18/2016", "", "", "0.200000", "", "", "Monthly"],
                                 _spy("03/18/2016", "1.049610")])

    got = spy_record.read(path, sha256=sha)

    assert [(row["ex_date"], row["amount"], row["amount_as_printed"], row["decimals"]) for row in got] == [
        (date(2016, 3, 18), 1.04961, "1.049610", 6), (date(2016, 6, 17), 1.078442, "1.078442", 6)]      # oldest first
    assert all(row["capital_gain"] == 0.0 for row in got)


def test_a_day_written_as_a_date_cell_reads_as_the_same_day(tmp_path):
    path, sha = _book(tmp_path, [["SPDR S&P 500 ETF Trust", "SPY", "x", date(2016, 3, 18), "", "", "1.049610", "", "", "Quarterly"]])

    assert spy_record.read(path, sha256=sha)[0]["ex_date"] == date(2016, 3, 18)


def test_the_file_is_held_to_the_hash_its_manifest_names(tmp_path):
    path, _ = _book(tmp_path, [_spy("06/17/2016", "1.078442")])

    with pytest.raises(spy_record.NotTheSavedRecord, match="Nothing was read"):
        spy_record.read(path, sha256="0" * 64)


@pytest.mark.parametrize("rows, says", [
    ([_spy("the third Friday", "1.078442")], "ex-date"),                              # a day that cannot be read
    ([_spy("06/17/2016", "about a dollar")], "amount"),                               # an amount that cannot be read
    ([_spy("06/17/2016", "1.078442"), _spy("06/17/2016", "1.078442")], "twice"),      # one ex-date held twice
    ([], "no row"),                                                                   # no row of SPY at all
])
def test_a_row_of_spy_that_cannot_be_read_is_an_error_never_left_out(tmp_path, rows, says):
    path, sha = _book(tmp_path, rows)

    with pytest.raises(ValueError, match=says):
        spy_record.read(path, sha256=sha)


def test_a_file_without_the_columns_is_refused(tmp_path):
    path, sha = _book(tmp_path, [["SPDR S&P 500 ETF Trust", "SPY", "1.0"]], head=["FUND NAME", "TICKER", "AMOUNT"])

    with pytest.raises(ValueError, match="columns"):
        spy_record.read(path, sha256=sha)


def test_a_capital_gain_beside_a_dividend_is_carried_not_dropped(tmp_path):
    path, sha = _book(tmp_path, [_spy("12/16/2016", "1.328930", short="0.010000", long="0.020000")])

    assert spy_record.read(path, sha256=sha)[0]["capital_gain"] == pytest.approx(0.03)


def _record(*rows) -> list[dict]:
    return [{"ex_date": date.fromisoformat(day), "amount": float(text), "amount_as_printed": text, "decimals": len(text.split(".")[1]),
             "capital_gain": 0.0} for day, text in rows]


def _listed(*rows) -> list[dict]:
    return [{"ex_date": day, "rate": rate} for day, rate in rows]


FIRST, LAST = date(2016, 1, 4), date(2026, 11, 30)


def test_a_listed_dividend_agrees_when_the_record_has_its_day_and_its_amount_to_the_records_last_place():
    got = spy_record.hold(_listed(("2016-06-17", 1.078442), ("2020-06-19", 1.3662419)),
                          _record(("2016-06-17", "1.078442"), ("2020-06-19", "1.366242")), first=FIRST, last=LAST)

    assert [row["reads"] for row in got["listed"]] == [spy_record.AGREES, spy_record.AGREES]
    assert (got["listed_rows"], got["agree"], got["differ"], got["not_listed"]) == (2, 2, [], [])


def test_another_amount_differs_and_says_both_and_the_gap():
    got = spy_record.hold(_listed(("2020-12-18", 1.58)), _record(("2020-12-18", "1.580033")), first=FIRST, last=LAST)

    assert got["agree"] == 0 and len(got["differ"]) == 1
    row = got["differ"][0]
    assert (row["ex_date"], row["reads"], row["listed"], row["record"]) == ("2020-12-18", spy_record.ANOTHER_AMOUNT, 1.58, "1.580033")
    assert row["gap"] == pytest.approx(-0.000033)


def test_a_listed_dividend_with_no_distribution_on_its_day_differs():
    got = spy_record.hold(_listed(("2016-06-16", 1.078442)), _record(("2016-06-17", "1.078442")), first=FIRST, last=LAST)

    assert [row["reads"] for row in got["differ"]] == [spy_record.NO_SUCH_DAY]
    assert [row["ex_date"] for row in got["not_listed"]] == ["2016-06-17"]          # and the record's own day is not listed


def test_a_distribution_inside_the_bars_that_the_list_does_not_hold_is_not_listed():
    got = spy_record.hold(_listed(("2016-06-17", 1.078442)),
                          _record(("2015-12-18", "1.211550"), ("2016-03-18", "1.049610"), ("2016-06-17", "1.078442"), ("2026-12-18", "2.000000")),
                          first=FIRST, last=LAST)

    assert [(row["ex_date"], row["record"]) for row in got["not_listed"]] == [("2016-03-18", "1.049610")]
    assert got["record_rows"] == 4 and got["record_rows_inside_the_bars"] == 2     # 2015 is before the first bar, December 2026 after the last


def test_a_day_the_list_holds_twice_is_an_error():
    with pytest.raises(ValueError, match="twice"):
        spy_record.hold(_listed(("2016-06-17", 1.0), ("2016-06-17", 1.0)), _record(("2016-06-17", "1.000000")), first=FIRST, last=LAST)


def test_a_total_shows_whether_a_quarter_is_missing_and_makes_no_amount():
    """Year ended 30 September 2016: ex-dates from 1 October 2015. A sum within half a cent of the stated total agrees."""
    stated = [{"period_end": date(2016, 9, 30), "months": 12, "a_unit": 4.42, "filing": "0001-16"},
              {"period_end": date(2016, 3, 31), "months": 6, "a_unit": 2.26, "filing": "0001-16h"}]
    whole = [(date(2015, 12, 18), 1.21155), (date(2016, 3, 18), 1.04961), (date(2016, 6, 17), 1.078442), (date(2016, 9, 16), 1.082068)]

    full = spy_record.totals(whole, stated)
    short = spy_record.totals(whole[2:], stated)

    assert [(row["period_end"], row["months"], row["dividends"], row["agrees"]) for row in full] == [
        ("2016-03-31", 6, 2, True), ("2016-09-30", 12, 4, True)]
    assert full[1]["sum"] == pytest.approx(4.42167) and full[1]["first_day"] == "2015-10-01"
    assert [(row["dividends"], row["agrees"]) for row in short] == [(0, False), (2, False)]
    assert short[1]["stated_less_sum"] == pytest.approx(4.42 - 2.16051)
    assert set(short[1]) == {"period_end", "months", "first_day", "filing", "stated", "dividends", "ex_dates", "sum", "stated_less_sum", "agrees"}
