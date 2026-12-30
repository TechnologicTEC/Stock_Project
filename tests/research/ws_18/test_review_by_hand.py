"""The checking session's twenty values followed by hand (research/reviews/ws_18/by_hand.py): the draw's rule and the
check of what was followed, on made-up rows. No file of the data folder is opened and no return is read."""
from datetime import date

import pandas as pd

from research.reviews.ws_18 import by_hand

CF = "NetCashProvidedByUsedInOperatingActivities"


def frame(names=12):
    rows = []
    for n in range(names):
        for month, as_of in (("2020-03", date(2020, 2, 28)), ("2020-04", date(2020, 3, 31))):
            rows.append({"month": month, "as_of": as_of, "key": f"N{n:02d}", "filings": f"{n:010d}", "market_cap": 1000.0, "WS18-RDM": 0.01 * n if n % 2 else float("nan"),
                         "WS18-OCFP": 0.02 * n, "WS18-ALL": 0.0})
    return pd.DataFrame(rows)


def test_the_draw_is_five_of_each_entry_one_for_each_company_and_the_same_every_time():
    drawn = by_hand.draw(frame(), "sp500")
    assert [(entry, len(found)) for entry, found in drawn.items()] == [("WS18-RDM", 5), ("WS18-OCFP", 5)]
    for entry, found in drawn.items():
        assert len({one["key"] for one in found}) == 5 and all(one["value"] == one["value"] for one in found)
    assert by_hand.draw(frame(), "sp500") == drawn
    assert by_hand.draw(frame(), "sp400") != drawn                                    # the index is in what is hashed


def test_the_draw_does_not_depend_on_the_order_of_the_rows_and_takes_no_blank():
    mixed = frame().sample(frac=1.0, random_state=3)
    assert by_hand.draw(mixed, "sp500") == by_hand.draw(frame(), "sp500")
    assert all(int(one["key"][1:]) % 2 for one in by_hand.draw(frame(), "sp500")["WS18-RDM"])          # only the names with a value


def test_too_few_companies_is_an_error_and_not_a_shorter_draw():
    try:
        by_hand.draw(frame(4), "sp500")
    except ValueError as error:
        assert "fewer than 5" in str(error)
    else:
        raise AssertionError("a draw of fewer than five was made")


def test_the_facts_of_a_figure_are_every_piece_it_could_be_made_of():
    facts = {"facts": {"us-gaap": {CF: {"units": {"USD": [
        {"start": "2018-10-01", "end": "2019-09-30", "val": 100.0, "filed": "2019-11-20", "form": "10-K", "accn": "y"},
        {"start": "2019-10-01", "end": "2020-03-31", "val": 60.0, "filed": "2020-05-01", "form": "10-Q", "accn": "p"},
        {"start": "2018-10-01", "end": "2019-03-31", "val": 40.0, "filed": "2019-05-01", "form": "10-Q", "accn": "q"},
        {"start": "2020-01-01", "end": "2020-03-31", "val": 35.0, "filed": "2020-05-01", "form": "10-Q", "accn": "p"},
        {"start": "2016-10-01", "end": "2017-09-30", "val": 80.0, "filed": "2017-11-20", "form": "10-K", "accn": "old"}]}}}}}
    got = by_hand.facts_for([(facts, None)], CF, date(2020, 3, 31), "twelve months")
    assert [(one["piece"], one["val"]) for one in got] == [("ends on the day", 60.0), ("ends on the day", 35.0), ("the year before it", 100.0), ("the same part a year before", 40.0)]
    year = by_hand.facts_for([(facts, None)], CF, date(2019, 9, 30), "full year")
    assert [(one["piece"], one["val"], one["accn"]) for one in year] == [("ends on the day", 100.0, "y")]


def followed(**more):
    return {"index": "sp500", "entry": "WS18-OCFP", "month": "2020-03", "key": "N03", "figure_by_hand": 120.0, "filed": "2020-02-20", "market_cap": 1000.0, **more}


def test_what_was_followed_is_held_to_the_drawn_value():
    drawn = {"index": "sp500", "entry": "WS18-OCFP", "month": "2020-03", "key": "N03", "value": 0.12, "figure": 120.0, "market_cap": 1000.0, "public": "2020-02-20", "as_of": "2020-02-28"}
    assert by_hand.held(drawn, followed()) == []
    assert by_hand.held(drawn, followed(figure_by_hand=121.0)) == ["the figure followed by hand is 121.0 and the table's is 120.0", "the value by hand is 0.121 and the drawn value is 0.12"]
    assert by_hand.held(drawn, followed(filed="2020-03-02")) == ["the report was filed on 2020-03-02, after the scoring day 2020-02-28"]
    assert by_hand.held(drawn, followed(filed="2020-02-01")) == ["the lab's day 2020-02-20 is 19 days after the filing day 2020-02-01"]
    assert by_hand.held(drawn, followed(market_cap=999.0)) == ["the market cap followed is 999.0 and the table's is 1000.0", "the value by hand is 0.12012012012012012 and the drawn value is 0.12"]
