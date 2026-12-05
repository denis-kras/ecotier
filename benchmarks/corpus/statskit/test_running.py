import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.statskit.running"))

import pytest


def test_running_total__basic():
    assert m.running_total([1, 2, 3]) == [1, 3, 6]


def test_running_total__with_start():
    assert m.running_total([5, -2], 10) == [15, 13]


def test_running_total__empty():
    assert m.running_total([]) == []


def test_running_max__basic():
    assert m.running_max([3, 1, 4, 1, 5]) == [3, 3, 4, 4, 5]


def test_running_max__all_negative():
    assert m.running_max([-2, -5]) == [-2, -2]


def test_running_max__empty():
    assert m.running_max([]) == []


def test_reset_total__exceeds_limit():
    assert m.reset_total([3, 4, 5, 2, 6], 10) == [3, 7, 12, 2, 8]


def test_reset_total__never_reaches_limit():
    assert m.reset_total([1, 1], 5) == [1, 2]


def test_reset_total__equal_to_limit_resets():
    assert m.reset_total([5, 5, 1], 10) == [5, 10, 1]


def test_reset_total__resets_repeatedly():
    assert m.reset_total([4, 4, 4, 4], 4) == [4, 4, 4, 4]


def test_reset_total__bad_limit_raises():
    with pytest.raises(ValueError):
        m.reset_total([1], 0)


def test_cumulative_share__basic():
    assert m.cumulative_share([1, 1, 2]) == [25.0, 50.0, 100.0]


def test_cumulative_share__rounds_to_one_decimal():
    assert m.cumulative_share([1, 1, 1]) == [33.3, 66.7, 100.0]


def test_cumulative_share__empty():
    assert m.cumulative_share([]) == []


def test_cumulative_share__zero_sum_raises():
    with pytest.raises(ValueError):
        m.cumulative_share([2, -2])
