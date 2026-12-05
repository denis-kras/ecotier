import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.seqtools.paging"))

import pytest


def test_page_slice__default_page_size():
    assert m.page_slice(list(range(25)), 3) == [20, 21, 22, 23, 24]


def test_page_slice__past_the_end():
    assert m.page_slice([1, 2, 3], 2, per_page=3) == []


def test_page_slice__first_page():
    assert m.page_slice(["a", "b", "c"], 1, per_page=2) == ["a", "b"]


def test_page_slice__page_zero_raises():
    with pytest.raises(ValueError):
        m.page_slice([1], 0)


def test_page_count__rounds_up():
    assert m.page_count(21, per_page=10) == 3


def test_page_count__exact_multiple():
    assert m.page_count(30, per_page=10) == 3


def test_page_count__negative_total_raises():
    with pytest.raises(ValueError):
        m.page_count(-1)


def test_page_window__clipped_at_end():
    assert m.page_window(10, 10) == [8, 9, 10]


def test_page_window__radius_zero():
    assert m.page_window(4, 9, radius=0) == [4]


def test_page_window__no_pages():
    assert m.page_window(1, 0) == []


def test_page_window__current_out_of_range_raises():
    with pytest.raises(ValueError):
        m.page_window(6, 5)


def test_page_bounds__last_page_cut_at_total():
    assert m.page_bounds(3, 10, 25) == (21, 25)


def test_page_bounds__exact_last_page():
    assert m.page_bounds(2, 10, 20) == (11, 20)


def test_page_bounds__empty_list():
    assert m.page_bounds(1, 10, 0) == (0, 0)


def test_page_bounds__short_single_page():
    assert m.page_bounds(1, 10, 4) == (1, 4)


def test_page_bounds__bad_page_raises():
    with pytest.raises(ValueError):
        m.page_bounds(0, 10, 5)
