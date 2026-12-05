import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.statskit.quantiles"))

import pytest


def test_linear_quantile__median_even():
    assert m.linear_quantile([4, 1, 3, 2], 0.5) == 2.5


def test_linear_quantile__extremes():
    assert m.linear_quantile([7, 3, 9], 0) == 3.0
    assert m.linear_quantile([7, 3, 9], 1) == 9.0


def test_linear_quantile__single_value():
    assert m.linear_quantile([5], 0.3) == 5.0


def test_linear_quantile__bad_q_raises():
    with pytest.raises(ValueError):
        m.linear_quantile([1, 2], 1.5)


def test_nearest_rank__exact_rank():
    assert m.nearest_rank([15, 20, 35, 40, 50], 40) == 20


def test_nearest_rank__rounds_rank_up():
    assert m.nearest_rank([15, 20, 35, 40, 50], 41) == 35


def test_nearest_rank__zero_gives_minimum():
    assert m.nearest_rank([9, 4, 6], 0) == 4


def test_nearest_rank__empty_raises():
    with pytest.raises(ValueError):
        m.nearest_rank([], 50)


def test_percentile_of_score__between_values():
    assert m.percentile_of_score([1, 2, 3, 4], 2.5) == 50.0


def test_percentile_of_score__equal_counts():
    assert m.percentile_of_score([1, 2, 3, 4], 2) == 50.0


def test_percentile_of_score__below_all():
    assert m.percentile_of_score([5, 6], 1) == 0.0


def test_percentile_of_score__rounds_to_one_decimal():
    assert m.percentile_of_score([1, 2, 3], 1) == 33.3


def test_iqr_spread__odd_count():
    assert m.iqr_spread([1, 2, 3, 4, 5]) == 2.0


def test_iqr_spread__even_count_interpolates():
    assert m.iqr_spread([4, 3, 2, 1]) == 1.5


def test_iqr_spread__constant_values():
    assert m.iqr_spread([2, 2, 2]) == 0.0


def test_iqr_spread__single_value_raises():
    with pytest.raises(ValueError):
        m.iqr_spread([1])
