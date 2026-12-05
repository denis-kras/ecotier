import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.statskit.binning"))

import pytest


def test_equal_width_edges__basic():
    assert m.equal_width_edges(0, 10, 5) == [0.0, 2.0, 4.0, 6.0, 8.0, 10.0]


def test_equal_width_edges__last_edge_is_hi():
    assert m.equal_width_edges(0, 0.3, 3)[-1] == 0.3


def test_equal_width_edges__one_bin():
    assert m.equal_width_edges(5, 9, 1) == [5.0, 9.0]


def test_equal_width_edges__empty_range_raises():
    with pytest.raises(ValueError):
        m.equal_width_edges(3, 3, 2)


def test_bin_index__lower_edge_included():
    assert m.bin_index(4, [0, 2, 4, 6]) == 2


def test_bin_index__interior_edge_goes_up():
    assert m.bin_index(2, [0, 2, 4, 6]) == 1


def test_bin_index__outside_is_none():
    assert m.bin_index(-1, [0, 2, 4, 6]) is None
    assert m.bin_index(7, [0, 2, 4, 6]) is None


def test_bin_index__last_edge_in_last_bin():
    assert m.bin_index(6, [0, 2, 4, 6]) == 2


def test_histogram_counts__basic():
    assert m.histogram_counts([1, 2, 3, 6, 9], [0, 3, 6]) == [2, 2]


def test_histogram_counts__empty_values():
    assert m.histogram_counts([], [0, 1, 2]) == [0, 0]


def test_histogram_counts__outside_ignored():
    assert m.histogram_counts([-5, 0.5, 50], [0, 1]) == [1]


def test_histogram_counts__too_few_edges_raises():
    with pytest.raises(ValueError):
        m.histogram_counts([1], [0])


def test_sturges_bin_count__power_of_two():
    assert m.sturges_bin_count(8) == 4


def test_sturges_bin_count__single_value():
    assert m.sturges_bin_count(1) == 1


def test_sturges_bin_count__rounds_up():
    assert m.sturges_bin_count(100) == 8


def test_sturges_bin_count__just_above_power():
    assert m.sturges_bin_count(9) == 5


def test_sturges_bin_count__zero_raises():
    with pytest.raises(ValueError):
        m.sturges_bin_count(0)
