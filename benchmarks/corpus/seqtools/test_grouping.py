import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.seqtools.grouping"))

import pytest


def test_group_by_key__first_seen_key_order():
    result = m.group_by_key([3, 1, 4, 11, 5], lambda n: n % 2)
    assert list(result) == [1, 0]
    assert result == {1: [3, 1, 11, 5], 0: [4]}


def test_group_by_key__single_group():
    assert m.group_by_key(["a", "b"], lambda s: 0) == {0: ["a", "b"]}


def test_group_by_key__empty():
    assert m.group_by_key([], str) == {}


def test_partition_by__preserves_order():
    assert m.partition_by([5, 2, 8, 1], lambda n: n > 3) == ([5, 8], [2, 1])


def test_partition_by__all_fail():
    assert m.partition_by([1, 2], lambda n: n > 10) == ([], [1, 2])


def test_partition_by__truthy_values():
    assert m.partition_by(["", "a", 0, 3], bool) == (["a", 3], ["", 0])


def test_split_at_markers__edges_give_empty_groups():
    assert m.split_at_markers([0, 1, 0], 0) == [[], [1], []]


def test_split_at_markers__adjacent_markers():
    assert m.split_at_markers([1, 0, 0, 2], 0) == [[1], [], [2]]


def test_split_at_markers__no_marker():
    assert m.split_at_markers([1, 2], 9) == [[1, 2]]


def test_split_at_markers__empty_input():
    assert m.split_at_markers([], "-") == [[]]


def test_bucket_numbers__boundary_belongs_to_upper_bucket():
    assert m.bucket_numbers([4, 5, 9, 10], 5) == {0: [4], 5: [5, 9], 10: [10]}


def test_bucket_numbers__negative_rounds_down():
    assert m.bucket_numbers([-1, -5, -6], 5) == {-10: [-6], -5: [-1, -5]}


def test_bucket_numbers__ascending_keys():
    assert list(m.bucket_numbers([20, 3, 11], 10)) == [0, 10, 20]


def test_bucket_numbers__zero_width_raises():
    with pytest.raises(ValueError):
        m.bucket_numbers([1], 0)
