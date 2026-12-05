import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.seqtools.dedupe"))

import pytest


def test_unique_stable__first_kept():
    assert m.unique_stable([5, 3, 5, 1, 3]) == [5, 3, 1]


def test_unique_stable__with_key_keeps_first_item():
    assert m.unique_stable(["Bob", "bob", "Al", "AL"], key=str.lower) == ["Bob", "Al"]


def test_unique_stable__empty():
    assert m.unique_stable([]) == []


def test_drop_consecutive__later_return_kept():
    assert m.drop_consecutive(["a", "a", "b", "a", "a"]) == ["a", "b", "a"]


def test_drop_consecutive__all_equal():
    assert m.drop_consecutive([7, 7, 7]) == [7]


def test_drop_consecutive__no_runs():
    assert m.drop_consecutive([1, 2, 3]) == [1, 2, 3]


def test_cap_repeats__default_limit_is_two():
    assert m.cap_repeats([1, 1, 1, 1]) == [1, 1]


def test_cap_repeats__explicit_limit():
    assert m.cap_repeats([1, 1, 2, 1, 2, 2], limit=1) == [1, 2]


def test_cap_repeats__limit_three():
    assert m.cap_repeats([9, 9, 9, 9, 8], limit=3) == [9, 9, 9, 8]


def test_cap_repeats__keeps_earliest():
    assert m.cap_repeats(["x", "y", "x", "y", "x"], limit=2) == ["x", "y", "x", "y"]


def test_cap_repeats__zero_limit_raises():
    with pytest.raises(ValueError):
        m.cap_repeats([1], limit=0)


def test_repeated_values__first_occurrence_order():
    assert m.repeated_values([2, 1, 2, 1, 3]) == [2, 1]


def test_repeated_values__reported_once():
    assert m.repeated_values(["a", "a", "a"]) == ["a"]


def test_repeated_values__none():
    assert m.repeated_values([]) == []
