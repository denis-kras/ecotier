import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scoring.leaderboard_ranks"))

import pytest


def test_competition_ranks__skips_after_tie():
    assert m.competition_ranks([10, 10, 10, 5]) == [1, 1, 1, 4]


def test_competition_ranks__keeps_input_order():
    assert m.competition_ranks([1, 3, 2]) == [3, 1, 2]


def test_competition_ranks__empty():
    assert m.competition_ranks([]) == []


def test_dense_ranks__no_gap_after_tie():
    assert m.dense_ranks([10, 10, 10, 5]) == [1, 1, 1, 2]


def test_dense_ranks__keeps_input_order():
    assert m.dense_ranks([1, 3, 2, 3]) == [3, 1, 2, 1]


def test_dense_ranks__all_equal():
    assert m.dense_ranks([4, 4]) == [1, 1]


def test_page_slice__second_page():
    assert m.page_slice(list(range(25)), 2) == list(range(10, 20))


def test_page_slice__short_last_page():
    assert m.page_slice(list(range(25)), 3) == [20, 21, 22, 23, 24]


def test_page_slice__past_the_end():
    assert m.page_slice([1, 2], 5) == []


def test_page_slice__page_zero_raises():
    with pytest.raises(ValueError):
        m.page_slice([1, 2], 0)


def test_percentile_rank__rounds_down():
    assert m.percentile_rank(1, 3) == 66


def test_percentile_rank__middle():
    assert m.percentile_rank(3, 5) == 40


def test_percentile_rank__single_player():
    assert m.percentile_rank(1, 1) == 0


def test_percentile_rank__rank_too_big_raises():
    with pytest.raises(ValueError):
        m.percentile_rank(5, 4)
