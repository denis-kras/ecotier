import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.seqtools.topn"))

import pytest


def test_top_n__ties_keep_input_order():
    assert m.top_n(["bb", "aa", "c", "dd"], 2, key=len) == ["bb", "aa"]


def test_top_n__n_larger_than_list():
    assert m.top_n([2, 3], 5) == [3, 2]


def test_top_n__zero():
    assert m.top_n([1, 2], 0) == []


def test_top_n__negative_raises():
    with pytest.raises(ValueError):
        m.top_n([1], -1)


def test_nth_distinct_largest__duplicates_count_once():
    assert m.nth_distinct_largest([9, 9, 5, 1], 2) == 5


def test_nth_distinct_largest__maximum():
    assert m.nth_distinct_largest([2, 7, 7], 1) == 7


def test_nth_distinct_largest__too_few_distinct():
    assert m.nth_distinct_largest([3, 3, 3], 2) is None


def test_nth_distinct_largest__plain_values():
    assert m.nth_distinct_largest([10, 30, 20], 3) == 10


def test_nth_distinct_largest__zero_place_raises():
    with pytest.raises(ValueError):
        m.nth_distinct_largest([1], 0)


def test_top_share__rounds_to_three_places():
    assert m.top_share([2, 1], 1) == 0.667


def test_top_share__all_values():
    assert m.top_share([4, 6], 9) == 1.0


def test_top_share__zero_total():
    assert m.top_share([0, 0], 1) == 0.0


def test_running_peaks__equal_value_is_not_a_peak():
    assert m.running_peaks([1, 1, 2, 2]) == [1, 2]


def test_running_peaks__descending():
    assert m.running_peaks([5, 4, 3]) == [5]


def test_running_peaks__ascending():
    assert m.running_peaks([1, 2, 3]) == [1, 2, 3]
