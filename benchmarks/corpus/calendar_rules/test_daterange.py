import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.calendar_rules.daterange"))

from datetime import date

import pytest


def D(day):
    return date(2024, 1, day)


def test_range_length_days__month():
    assert m.range_length_days(date(2024, 3, 1), date(2024, 3, 31)) == 31


def test_range_length_days__single_day():
    assert m.range_length_days(D(1), D(1)) == 1


def test_range_length_days__across_leap_day():
    assert m.range_length_days(date(2024, 2, 28), date(2024, 3, 1)) == 3


def test_range_length_days__reversed_raises():
    with pytest.raises(ValueError):
        m.range_length_days(D(5), D(4))


def test_overlap_days__partial():
    assert m.overlap_days((D(1), D(10)), (D(8), D(20))) == 3


def test_overlap_days__touching_share_nothing():
    assert m.overlap_days((D(1), D(5)), (D(6), D(9))) == 0


def test_overlap_days__single_shared_day():
    assert m.overlap_days((D(1), D(5)), (D(5), D(9))) == 1


def test_overlap_days__contained():
    assert m.overlap_days((D(1), D(30)), (D(10), D(12))) == 3


def test_merge_ranges__overlapping_unsorted():
    assert m.merge_ranges([(D(3), D(8)), (D(1), D(4))]) == [(D(1), D(8))]


def test_merge_ranges__adjacent_are_joined():
    assert m.merge_ranges([(D(1), D(3)), (D(4), D(6))]) == [(D(1), D(6))]


def test_merge_ranges__gap_kept():
    assert m.merge_ranges([(D(1), D(3)), (D(5), D(6))]) == [(D(1), D(3)), (D(5), D(6))]


def test_merge_ranges__contained_range_absorbed():
    assert m.merge_ranges([(D(1), D(20)), (D(5), D(6))]) == [(D(1), D(20))]


def test_merge_ranges__empty_and_input_untouched():
    data = [(D(3), D(4)), (D(1), D(2))]
    assert m.merge_ranges([]) == []
    m.merge_ranges(data)
    assert data == [(D(3), D(4)), (D(1), D(2))]


def test_split_into_chunks__short_last_chunk():
    assert m.split_into_chunks(D(1), D(5), 2) == [(D(1), D(2)), (D(3), D(4)), (D(5), D(5))]


def test_split_into_chunks__exact_multiple():
    assert m.split_into_chunks(D(1), D(6), 3) == [(D(1), D(3)), (D(4), D(6))]


def test_split_into_chunks__end_before_start_is_empty():
    assert m.split_into_chunks(D(5), D(1), 3) == []


def test_split_into_chunks__bad_size_raises():
    with pytest.raises(ValueError):
        m.split_into_chunks(D(1), D(5), 0)
