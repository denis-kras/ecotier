import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.seqtools.chunking"))

import pytest


def test_chunk_list__remainder_last():
    assert m.chunk_list([1, 2, 3, 4, 5, 6, 7], 3) == [[1, 2, 3], [4, 5, 6], [7]]


def test_chunk_list__empty():
    assert m.chunk_list([], 4) == []


def test_chunk_list__size_larger_than_list():
    assert m.chunk_list([1, 2], 5) == [[1, 2]]


def test_chunk_list__zero_size_raises():
    with pytest.raises(ValueError):
        m.chunk_list([1], 0)


def test_sliding_windows__step_one():
    assert m.sliding_windows([1, 2, 3, 4, 5], 3) == [[1, 2, 3], [2, 3, 4], [3, 4, 5]]


def test_sliding_windows__only_complete_windows():
    assert m.sliding_windows([1, 2, 3, 4, 5, 6], 4, step=3) == [[1, 2, 3, 4]]


def test_sliding_windows__too_short():
    assert m.sliding_windows([1, 2], 3) == []


def test_sliding_windows__bad_step_raises():
    with pytest.raises(ValueError):
        m.sliding_windows([1, 2, 3], 2, step=0)


def test_split_even__extra_items_go_first():
    assert m.split_even([1, 2, 3, 4, 5, 6, 7], 3) == [[1, 2, 3], [4, 5], [6, 7]]


def test_split_even__more_parts_than_items():
    assert m.split_even([1, 2], 4) == [[1], [2], [], []]


def test_split_even__single_extra():
    assert m.split_even(["a", "b", "c", "d", "e"], 4) == [["a", "b"], ["c"], ["d"], ["e"]]


def test_split_even__empty_input():
    assert m.split_even([], 2) == [[], []]


def test_split_even__zero_parts_raises():
    with pytest.raises(ValueError):
        m.split_even([1], 0)


def test_chunk_by_total__limit_is_inclusive():
    assert m.chunk_by_total([5, 3, 4, 4], 8) == [[5, 3], [4, 4]]


def test_chunk_by_total__oversized_item_alone():
    assert m.chunk_by_total([2, 20, 3], 10) == [[2], [20], [3]]


def test_chunk_by_total__empty():
    assert m.chunk_by_total([], 5) == []


def test_chunk_by_total__bad_limit_raises():
    with pytest.raises(ValueError):
        m.chunk_by_total([1], 0)
