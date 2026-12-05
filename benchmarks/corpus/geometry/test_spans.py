import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.geometry.spans"))


def test_merge_intervals__overlapping_and_unsorted():
    assert m.merge_intervals([(5, 8), (1, 3), (2, 4)]) == [(1, 4), (5, 8)]


def test_merge_intervals__shared_end_point_joins():
    assert m.merge_intervals([(1, 2), (2, 3)]) == [(1, 3)]


def test_merge_intervals__separate_stay_apart():
    assert m.merge_intervals([(1, 2), (3, 4)]) == [(1, 2), (3, 4)]


def test_merge_intervals__nested():
    assert m.merge_intervals([(0, 10), (2, 3)]) == [(0, 10)]


def test_overlap_length__partial():
    assert m.overlap_length((1, 5), (3, 9)) == 2


def test_overlap_length__nested():
    assert m.overlap_length((0, 10), (2, 4)) == 2


def test_overlap_length__apart_is_zero():
    assert m.overlap_length((0, 1), (5, 6)) == 0


def test_overlap_length__meeting_at_end_point():
    assert m.overlap_length((0, 3), (3, 6)) == 0


def test_free_gaps__between_busy():
    assert m.free_gaps([(2, 4), (3, 6)], 0, 10) == [(0, 2), (6, 10)]


def test_free_gaps__no_busy():
    assert m.free_gaps([], 5, 8) == [(5, 8)]


def test_free_gaps__busy_outside_window_is_clipped():
    assert m.free_gaps([(-5, 2), (8, 20)], 0, 10) == [(2, 8)]


def test_free_gaps__touching_busy_leaves_no_zero_gap():
    assert m.free_gaps([(0, 4), (4, 10)], 0, 10) == []


def test_point_in_any__inside_second():
    assert m.point_in_any([(1, 3), (7, 9)], 8) is True


def test_point_in_any__both_ends_count():
    assert m.point_in_any([(1, 3)], 1) is True
    assert m.point_in_any([(1, 3)], 3) is True


def test_point_in_any__gap_and_empty():
    assert m.point_in_any([(1, 3), (7, 9)], 5) is False
    assert m.point_in_any([], 0) is False


def test_free_gaps__empty_window_before_busy():
    assert m.free_gaps([(7, 9)], 5, 5) == []
