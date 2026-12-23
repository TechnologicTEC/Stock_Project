"""A dividend Alpaca lists at an amount different from the filing takes the FILED amount (the owner, 12 Dec 2026:
"where Alpaca lists a dividend at an amount different from the filing, and the filing is cited, the filed amount
is used. MAC's 21 April 2020: $0.50."). The table and its arithmetic. Made-up numbers only."""
from datetime import date

import pytest

from research.lab import filed_dividends as filed

HEAD = "key,symbol,ex_day,listed_rate,filed_rate,the_series_step,accession,says,why\n"
ROW = "MAC,MAC,2020-04-21,1.9,0.5,1.39957,0000912242-20-000007,a dividend/distribution of $ 0.50 per share,the filed amount\n"


def test_the_table_is_read_by_key_with_its_days_in_order(tmp_path):
    table = tmp_path / "dividends_at_the_filed_amount.csv"
    table.write_text(HEAD + "F,F,2016-07-27,0.15,0.4,1.0118,0000037996-16-000092,a dividend of $0.40,x\n"
                            "F,F,2016-01-27,0.15,0.4,1.0122,0000037996-16-000015,a dividend of $0.40,x\n" + ROW, encoding="utf-8")

    got = filed.read_table(table)

    assert sorted(got) == ["F", "MAC"]
    assert [row["day"] for row in got["F"]] == [date(2016, 1, 27), date(2016, 7, 27)]
    assert got["MAC"] == [{"symbol": "MAC", "day": date(2020, 4, 21), "listed_rate": 1.9, "filed_rate": 0.5, "the_series_step": 1.39957,
                           "accession": "0000912242-20-000007", "says": "a dividend/distribution of $ 0.50 per share", "why": "the filed amount"}]


def test_a_day_in_the_table_twice_is_an_error(tmp_path):
    table = tmp_path / "dividends_at_the_filed_amount.csv"
    table.write_text(HEAD + ROW + ROW, encoding="utf-8")

    with pytest.raises(ValueError, match="MAC 2020-04-21"):
        filed.read_table(table)


@pytest.mark.parametrize("row", [
    "MAC,MAC,2020-04-21,1.9,0.5,1.39957,,a dividend/distribution of $ 0.50 per share,x\n",        # no accession
    "MAC,MAC,2020-04-21,1.9,0.5,1.39957,0000912242-20-000007,,x\n",                                # no sentence
])
def test_a_row_whose_filing_is_not_cited_is_an_error(tmp_path, row):
    """ "and the filing is cited": a row with no accession or no sentence is no row."""
    table = tmp_path / "dividends_at_the_filed_amount.csv"
    table.write_text(HEAD + row, encoding="utf-8")

    with pytest.raises(ValueError, match="MAC 2020-04-21.*cited"):
        filed.read_table(table)


@pytest.mark.parametrize("row", [
    "MAC,MAC,2020-04-21,0.5,0.5,1.39957,0000912242-20-000007,says,x\n",        # the list and the filing agree: nothing to use in its place
    "MAC,MAC,2020-04-21,1.9,0,1.39957,0000912242-20-000007,says,x\n",          # a filed amount of nothing
    "MAC,MAC,2020-04-21,1.9,0.5,,0000912242-20-000007,says,x\n",               # no step the series carries
    "MAC,MAC,2020-04-21,1.9,0.5,0,0000912242-20-000007,says,x\n",
])
def test_a_row_that_does_not_say_what_is_put_in_the_place_of_what_is_an_error(tmp_path, row):
    table = tmp_path / "dividends_at_the_filed_amount.csv"
    table.write_text(HEAD + row, encoding="utf-8")

    with pytest.raises(ValueError, match="MAC 2020-04-21"):
        filed.read_table(table)


def test_the_multiplier_puts_back_what_was_taken_out_and_takes_out_one_dividend_of_the_filed_amount():
    """100 as traded the day before. The file took out a step of 100/95 (5 a share); the filing says 2: the closes
    before the day should stand at 98, so they are multiplied by 98/95."""
    assert filed.multiplier(100.0, 2.0, the_step=100.0 / 95.0) == pytest.approx(98.0 / 95.0)
    assert filed.multiplier(6.26, 0.5, the_step=1.39957) == pytest.approx(1.39957 / (6.26 / 5.76))


def test_a_filed_amount_at_or_above_the_close_is_an_error():
    with pytest.raises(ValueError):
        filed.multiplier(6.26, 6.26, the_step=1.4)
