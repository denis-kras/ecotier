import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.seqtools.rotation"))

import pytest


def test_rotate_list__wraps_large_shift():
    assert m.rotate_list([1, 2, 3], 4) == [2, 3, 1]


def test_rotate_list__negative_large():
    assert m.rotate_list([1, 2, 3, 4, 5], -7) == [4, 5, 1, 2, 3]


def test_rotate_list__empty():
    assert m.rotate_list([], 3) == []


def test_interleave_round_robin__uneven_lengths():
    assert m.interleave_round_robin([1], ["a", "b", "c"], [True, False]) == [1, "a", True, "b", False, "c"]


def test_interleave_round_robin__single_sequence():
    assert m.interleave_round_robin([1, 2]) == [1, 2]


def test_interleave_round_robin__with_empty_member():
    assert m.interleave_round_robin([], [1, 2]) == [1, 2]


def test_reverse_blocks__short_last_block_reversed():
    assert m.reverse_blocks([1, 2, 3, 4, 5], 2) == [2, 1, 4, 3, 5]


def test_reverse_blocks__last_block_of_three():
    assert m.reverse_blocks([1, 2, 3, 4, 5, 6, 7], 4) == [4, 3, 2, 1, 7, 6, 5]


def test_reverse_blocks__size_over_length():
    assert m.reverse_blocks([1, 2, 3], 10) == [3, 2, 1]


def test_reverse_blocks__zero_size_raises():
    with pytest.raises(ValueError):
        m.reverse_blocks([1], 0)


def test_swap_halves__even_length():
    assert m.swap_halves([1, 2, 3, 4, 5, 6]) == [4, 5, 6, 1, 2, 3]


def test_swap_halves__odd_middle_stays():
    assert m.swap_halves([1, 2, 3, 4, 5]) == [4, 5, 3, 1, 2]


def test_swap_halves__three_items():
    assert m.swap_halves(["a", "b", "c"]) == ["c", "b", "a"]


def test_swap_halves__empty():
    assert m.swap_halves([]) == []
