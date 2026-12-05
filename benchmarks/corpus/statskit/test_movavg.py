import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.statskit.movavg"))

import pytest


def test_simple_moving_average__basic():
    assert m.simple_moving_average([1, 2, 3, 4, 5], 3) == [2.0, 3.0, 4.0]


def test_simple_moving_average__window_one():
    assert m.simple_moving_average([4, 6], 1) == [4.0, 6.0]


def test_simple_moving_average__window_too_long():
    assert m.simple_moving_average([1, 2], 5) == []


def test_simple_moving_average__zero_window_raises():
    with pytest.raises(ValueError):
        m.simple_moving_average([1, 2], 0)


def test_exponential_moving_average__explicit_alpha():
    assert m.exponential_moving_average([10, 20, 30], 0.5) == [10.0, 15.0, 22.5]


def test_exponential_moving_average__default_alpha_is_half():
    assert m.exponential_moving_average([4, 8, 8]) == [4.0, 6.0, 7.0]


def test_exponential_moving_average__alpha_one_follows_input():
    assert m.exponential_moving_average([3, 9, 1], 1) == [3.0, 9.0, 1.0]


def test_exponential_moving_average__empty():
    assert m.exponential_moving_average([]) == []


def test_exponential_moving_average__bad_alpha_raises():
    with pytest.raises(ValueError):
        m.exponential_moving_average([1, 2], 0)


def test_centered_moving_average__window_three():
    assert m.centered_moving_average([1, 2, 3, 4, 5], 3) == [None, 2.0, 3.0, 4.0, None]


def test_centered_moving_average__window_five():
    assert m.centered_moving_average([1, 2, 3, 4, 5], 5) == [None, None, 3.0, None, None]


def test_centered_moving_average__even_window_raises():
    with pytest.raises(ValueError):
        m.centered_moving_average([1, 2, 3], 2)


def test_moving_median__odd_window():
    assert m.moving_median([5, 1, 3, 2], 3) == [3.0, 2.0]


def test_moving_median__even_window():
    assert m.moving_median([5, 1, 3, 2], 2) == [3.0, 2.0, 2.5]


def test_moving_median__window_too_long():
    assert m.moving_median([1], 2) == []


def test_moving_median__bad_window_raises():
    with pytest.raises(ValueError):
        m.moving_median([1, 2], -1)
