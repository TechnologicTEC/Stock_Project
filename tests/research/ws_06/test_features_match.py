"""The comparison of the 12 features with the list's own script (features_match.py): that it can say no."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from research.workstreams.ws_06 import candidate_shapes, features_match, run_entry

NAN = float("nan")


def _rows(*values) -> pd.Series:
    return pd.Series(values, index=[f"2020-01 N{place}" for place in range(len(values))], dtype=float)


def test_the_same_values_and_the_same_blanks_match():
    got = features_match.beside(_rows(1.0, NAN, 3.0), _rows(1.0, NAN, 3.0 + 1e-10))

    assert got["matches"] and got["largest_difference"] == pytest.approx(1e-10, rel=1e-3)
    assert (got["rows"], got["with_a_value_in_both"], got["blank_in_both"], got["equal_to_the_last_digit"]) == (3, 2, 1, 1)


@pytest.mark.parametrize("ours, theirs, what", [((1.0, 2.0), (1.0, 2.0 + 1e-8), "a value apart"), ((1.0, NAN), (1.0, 2.0), "a blank of ours"),
                                                ((1.0, 2.0), (1.0, NAN), "a blank of theirs"), ((1.0, np.inf), (1.0, np.inf), "infinite"),
                                                ((NAN, NAN), (NAN, NAN), "nothing to compare")])
def test_any_other_pair_does_not(ours, theirs, what):
    assert not features_match.beside(_rows(*ours), _rows(*theirs))["matches"], what


def test_a_name_out_of_place_is_an_error():
    with pytest.raises(ValueError, match="same names"):
        features_match.beside(_rows(1.0, 2.0), _rows(1.0, 2.0).iloc[::-1])


@pytest.mark.parametrize("count", [1, 2, 101])
def test_the_two_halves_are_every_month_once(count):
    months = list(range(count))
    assert [month for half in features_match.HALVES for month in features_match.half_of(months, half)] == months


def test_every_entry_has_a_definition_in_the_lists_script():
    names = {name.removeprefix("WS06-") for name in run_entry.ENTRIES}
    assert len(names) == 12 and names <= {*candidate_shapes.IDEAS, *candidate_shapes.OF_A_GROUP}
