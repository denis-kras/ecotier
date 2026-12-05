import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.seqtools.sparse"))

import pytest


def test_compress_ranges__duplicates_ignored():
    assert m.compress_ranges([3, 3, 4, 4, 9]) == "3-4,9"


def test_compress_ranges__single_number():
    assert m.compress_ranges([7]) == "7"


def test_compress_ranges__no_gaps():
    assert m.compress_ranges(range(0, 5)) == "0-4"


def test_expand_ranges__mixed():
    assert m.expand_ranges("2-4,9,11-12") == [2, 3, 4, 9, 11, 12]


def test_expand_ranges__single_value_range():
    assert m.expand_ranges("5-5") == [5]


def test_expand_ranges__backwards_raises():
    with pytest.raises(ValueError):
        m.expand_ranges("5-3")


def test_expand_ranges__empty_parts_skipped():
    assert m.expand_ranges("1,,2") == [1, 2]


def test_missing_numbers__high_end_reported():
    assert m.missing_numbers([1, 2, 3], 1, 5) == [4, 5]


def test_missing_numbers__low_end_reported():
    assert m.missing_numbers([3, 4], 1, 4) == [1, 2]


def test_missing_numbers__outside_span_ignored():
    assert m.missing_numbers([0, 9], 3, 4) == [3, 4]


def test_missing_numbers__nothing_missing():
    assert m.missing_numbers([1, 2, 3], 1, 3) == []


def test_merge_intervals__touching_merged():
    assert m.merge_intervals([(1, 3), (4, 6)]) == [(1, 6)]


def test_merge_intervals__gap_of_one_kept():
    assert m.merge_intervals([(1, 3), (5, 6)]) == [(1, 3), (5, 6)]


def test_merge_intervals__contained_interval():
    assert m.merge_intervals([(1, 10), (3, 4)]) == [(1, 10)]


def test_merge_intervals__backwards_raises():
    with pytest.raises(ValueError):
        m.merge_intervals([(5, 1)])
