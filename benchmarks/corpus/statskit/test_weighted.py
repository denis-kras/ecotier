import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.statskit.weighted"))

import pytest


def test_weighted_mean__basic():
    assert m.weighted_mean([80, 90], [1, 3]) == 87.5


def test_weighted_mean__zero_weight_ignored():
    assert m.weighted_mean([5, 100], [2, 0]) == 5.0


def test_weighted_mean__equal_weights_is_plain_mean():
    assert m.weighted_mean([1, 2, 6], [1, 1, 1]) == 3.0


def test_weighted_mean__length_difference_raises():
    with pytest.raises(ValueError):
        m.weighted_mean([1, 2], [1])


def test_weighted_median__heavy_last():
    assert m.weighted_median([1, 2, 3], [1, 1, 3]) == 3


def test_weighted_median__unsorted_input():
    assert m.weighted_median([9, 4], [5, 1]) == 9


def test_weighted_median__exact_half_is_enough():
    assert m.weighted_median([1, 2], [1, 1]) == 1


def test_weighted_median__exact_half_in_the_middle():
    assert m.weighted_median([3, 1, 2], [2, 1, 1]) == 2


def test_weighted_median__zero_total_raises():
    with pytest.raises(ValueError):
        m.weighted_median([1, 2], [0, 0])


def test_weighted_geometric_mean__basic():
    assert m.weighted_geometric_mean([2, 8], [1, 1]) == 4.0


def test_weighted_geometric_mean__single_value():
    assert m.weighted_geometric_mean([5], [3]) == 5.0


def test_weighted_geometric_mean__unequal_weights():
    assert m.weighted_geometric_mean([1, 16], [3, 1]) == 2.0


def test_weighted_geometric_mean__non_positive_value_raises():
    with pytest.raises(ValueError):
        m.weighted_geometric_mean([0, 4], [1, 1])


def test_normalize_weights__basic():
    assert m.normalize_weights([1, 1, 2]) == [0.25, 0.25, 0.5]


def test_normalize_weights__zero_entry_kept():
    assert m.normalize_weights([0, 5]) == [0.0, 1.0]


def test_normalize_weights__negative_raises():
    with pytest.raises(ValueError):
        m.normalize_weights([1, -1, 3])
