"""The checker's values by hand (research/reviews/ws_02/by_hand.py): what is held of each row it names, and the combination
worked out from counts, on made-up rows. No return is read and no file is opened."""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
import pytest

from research.reviews.ws_02 import by_hand
from research.reviews.ws_02 import own_version as own

D = date.fromisoformat
AS_OF = D("2020-05-29")


def table(lines: list) -> by_hand.Table:
    made = object.__new__(by_hand.Table)                  # no file is read
    made.figures = pd.DataFrame(lines, columns=["date", "filings", "item", "tag", "period_end", "kind", "value"])
    return made


ROWS = [(D("2019-05-01"), "F", "assets", "Assets", D("2019-03-31"), "balance", 100.0),
        (D("2020-05-07"), "F", "assets", "Assets", D("2020-03-31"), "balance", 120.0),
        (D("2020-06-30"), "F", "assets", "Assets", D("2020-04-30"), "balance", 999.0),            # public after the scoring day
        (D("2020-05-07"), "F", "assets", "Assets", D("2020-03-31"), by_hand.MARK, float("nan")),
        (D("2020-05-07"), "G", "assets", "Assets", D("2020-03-31"), "balance", 555.0),            # another company's
        (D("2015-02-20"), "F", "debt_due_in_a_year", "LongTermDebtCurrent", D("2014-12-31"), "balance", 7.0),
        (D("2015-02-20"), "F", "debt_due_in_a_year", "LongTermDebtCurrent", D("2014-12-31"), by_hand.MARK, float("nan")),
        (D("2019-08-01"), "F", "short_term_borrowings", "ShortTermBorrowings", D("2019-06-30"), by_hand.MARK, float("nan"))]


def test_a_row_named_is_the_one_row_of_the_company_public_by_the_day():
    got = by_hand.one_row(table(ROWS), "F", AS_OF, "assets", "Assets", "2020-03-31", newest=True)
    assert got["value"] == 120.0 and got["public"] == "2020-05-07" and got["days_before_the_scoring_day"] == 59
    assert got["no_later_period_of_the_tag"] is True and got["held"] is True
    before = by_hand.one_row(table(ROWS), "F", AS_OF, "assets", "Assets", "2019-03-31", newest=False)
    assert before["value"] == 100.0 and before["held"] is True
    not_the_newest = by_hand.one_row(table(ROWS), "F", AS_OF, "assets", "Assets", "2019-03-31", newest=True)
    assert not_the_newest["held"] is False
    with pytest.raises(RuntimeError):
        by_hand.one_row(table(ROWS), "F", AS_OF, "assets", "Assets", "2020-04-30", newest=True)       # not public yet


def test_a_line_read_as_zero_has_no_row_in_date_and_no_mark_in_the_twelve_months():
    old = by_hand.read_as_zero(table(ROWS), "F", AS_OF, "debt_due_in_a_year", "2020-03-31")
    assert old == {"item": "debt_due_in_a_year", "rows_of_a_period_in_date": 0, "marks_in_the_twelve_months": 0, "newest_figure_of_any_day": "2014-12-31",
                   "held": True}
    marked = by_hand.read_as_zero(table(ROWS), "F", AS_OF, "short_term_borrowings", "2020-03-31")
    assert marked["marks_in_the_twelve_months"] == 1 and marked["held"] is False
    never = by_hand.read_as_zero(table(ROWS), "F", AS_OF, "minority_interest", "2020-03-31")
    assert never["held"] is True and never["newest_figure_of_any_day"] is None


def test_the_combination_by_hand_is_the_combination():
    names = [f"N{i:02d}" for i in range(30)]
    rng = np.random.default_rng(3)
    frame = pd.DataFrame({entry: rng.integers(0, 12, 30).astype(float) for entry in own.IDS}, index=names)     # many equal values
    frame.loc["N00", list(own.IDS[5:])] = np.nan                                                             # five of the seven
    frame.loc["N01", list(own.IDS[3:])] = np.nan                                                             # three: no value
    seven = {entry: frame[entry].dropna() for entry in own.IDS}
    expected = own.combination(frame)
    for key in ("N00", "N07", "N29"):
        got = by_hand.combination_by_hand(seven, key)
        assert got["by_hand"] == pytest.approx(expected[key], abs=1e-12)
    assert by_hand.combination_by_hand(seven, "N00")["entries_with_a_rank"] == 5
    assert by_hand.combination_by_hand(seven, "N01")["by_hand"] is None and "N01" not in expected.index
