import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.statskit.ranking"))

import pytest


def test_competition_rank__with_tie():
    assert m.competition_rank([10, 20, 20, 30]) == [4, 2, 2, 1]


def test_competition_rank__all_distinct():
    assert m.competition_rank([3, 1, 2]) == [1, 3, 2]


def test_competition_rank__empty():
    assert m.competition_rank([]) == []


def test_dense_rank__with_tie():
    assert m.dense_rank([10, 20, 20, 30]) == [3, 2, 2, 1]


def test_dense_rank__all_equal():
    assert m.dense_rank([5, 5]) == [1, 1]


def test_dense_rank__no_gap_after_tie():
    assert m.dense_rank([9, 9, 1]) == [1, 1, 2]


def test_average_rank__with_tie():
    assert m.average_rank([10, 20, 20, 30]) == [1.0, 2.5, 2.5, 4.0]


def test_average_rank__three_way_tie():
    assert m.average_rank([4, 4, 4]) == [2.0, 2.0, 2.0]


def test_average_rank__single():
    assert m.average_rank([7]) == [1.0]


def test_top_n__basic():
    assert m.top_n([5, 9, 1, 7], 2) == [1, 3]


def test_top_n__n_larger_than_list():
    assert m.top_n([1, 2], 10) == [1, 0]


def test_top_n__tie_prefers_earlier_position():
    assert m.top_n([5, 5, 1], 1) == [0]


def test_top_n__tie_order_in_full_result():
    assert m.top_n([2, 8, 8, 8], 3) == [1, 2, 3]


def test_top_n__negative_n_raises():
    with pytest.raises(ValueError):
        m.top_n([1], -1)
