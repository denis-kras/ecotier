import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.statskit.outliers"))

import pytest


def test_iqr_fences__odd_count_excludes_middle():
    assert m.iqr_fences([1, 2, 3, 4, 5, 6, 7, 8, 100]) == (-5.0, 15.0)


def test_iqr_fences__zero_k_gives_quartiles():
    assert m.iqr_fences([1, 2, 3, 4], 0) == (1.5, 3.5)


def test_iqr_fences__unsorted_input():
    assert m.iqr_fences([4, 1, 3, 2], 0) == (1.5, 3.5)


def test_iqr_fences__single_value_raises():
    with pytest.raises(ValueError):
        m.iqr_fences([3])


def test_flag_outliers__high_value():
    assert m.flag_outliers([1, 2, 3, 4, 5, 6, 7, 8, 100]) == [8]


def test_flag_outliers__low_value():
    assert m.flag_outliers([-90, 10, 11, 12, 13, 14, 15]) == [0]


def test_flag_outliers__no_outliers():
    assert m.flag_outliers([4, 4, 4, 4]) == []


def test_flag_outliers__value_on_fence_is_kept():
    assert m.flag_outliers([10, 10, 10, 20, 20, 20, 35]) == []


def test_winsorize_fences__clamps_high():
    assert m.winsorize_fences([1, 2, 3, 4, 5, 6, 7, 8, 100])[-2:] == [8.0, 15.0]


def test_winsorize_fences__clamps_low_and_keeps_order():
    out = m.winsorize_fences([-90, 10, 11, 12, 13, 14, 15])
    assert out[0] == 4.0
    assert out[1:] == [10.0, 11.0, 12.0, 13.0, 14.0, 15.0]


def test_winsorize_fences__constant_list():
    assert m.winsorize_fences([2, 2, 2]) == [2.0, 2.0, 2.0]


def test_winsorize_fences__negative_k_raises():
    with pytest.raises(ValueError):
        m.winsorize_fences([1, 2, 3], -1)


def test_zscore_outliers__single_spike():
    assert m.zscore_outliers([10] * 9 + [50], 2) == [9]


def test_zscore_outliers__constant_values():
    assert m.zscore_outliers([5, 5, 5]) == []


def test_zscore_outliers__default_threshold_is_three():
    assert m.zscore_outliers([10] * 9 + [50]) == []


def test_zscore_outliers__empty_raises():
    with pytest.raises(ValueError):
        m.zscore_outliers([])
