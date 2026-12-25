"""The rule of the checker's comparison (research/reviews/ws_02/compare.py), on made-up values: what counts as a difference."""
from __future__ import annotations

import pandas as pd

from research.reviews.ws_02 import compare


def values(**named) -> pd.Series:
    return pd.Series(named, dtype="float64")


def test_the_same_names_and_values_agree():
    got = compare.beside(values(A=1.0, B=2.0, C=3.0), values(A=1.0, B=2.0 * (1 + 1e-12), C=3.0))
    assert got["agrees"] and got["both"] == 3 and not got["apart"] and not got["ranks_apart"]


def test_a_name_in_one_only_is_a_difference():
    got = compare.beside(values(A=1.0, B=2.0), values(A=1.0, C=3.0))
    assert not got["agrees"] and got["only_mine"] == ["B"] and got["only_theirs"] == ["C"]


def test_a_value_apart_is_a_difference():
    got = compare.beside(values(A=1.0, B=2.0, C=3.0), values(A=1.0, B=2.0001, C=3.0))
    assert not got["agrees"] and [key for key, _, _ in got["apart"]] == ["B"]
    large = compare.beside(values(A=1e6, B=2.0), values(A=1e6 * (1 + 1e-10), B=2.0))
    assert large["agrees"]                                  # the tolerance is of the value's own size


def test_equal_values_split_in_one_version_are_a_difference_of_ranks():
    got = compare.beside(values(A=1.0, B=1.0, C=3.0), values(A=1.0, B=1.0 + 1e-13, C=3.0))
    assert not got["agrees"] and not got["apart"] and got["ranks_apart"] == ["A", "B"]


def test_share_classes_apart_and_near_values_are_counted():
    theirs = values(A=0.25, B=0.25, C=0.5, D=0.5 + 1e-14, E=0.75)
    got = compare.equal_values(theirs, {"A": "F1", "B": "F1", "C": "F2", "D": "F2", "E": None})
    assert got["companies_with_two_names"] == 2 and got["classes_apart"] == [["C", "D"]] and got["near_and_not_equal"] == 1


def test_only_numbers_count_as_values():
    got = compare.with_a_value(pd.Series({"A": 1.0, "B": float("nan"), "C": None, "D": float("inf")}, dtype=object))
    assert got.to_dict() == {"A": 1.0}
