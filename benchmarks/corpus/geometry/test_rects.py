import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.geometry.rects"))

import pytest


def test_overlap_area__partial():
    assert m.overlap_area((0, 0, 4, 4), (2, 1, 4, 4)) == 6


def test_overlap_area__touching_edge_is_zero():
    assert m.overlap_area((0, 0, 2, 2), (2, 0, 2, 2)) == 0


def test_overlap_area__contained():
    assert m.overlap_area((0, 0, 10, 10), (3, 3, 2, 2)) == 4


def test_overlap_area__apart():
    assert m.overlap_area((0, 0, 1, 1), (5, 5, 1, 1)) == 0


def test_contains_point__inside():
    assert m.contains_point((0, 0, 10, 10), 5, 5) is True


def test_contains_point__left_top_edge_inside():
    assert m.contains_point((2, 3, 10, 10), 2, 3) is True


def test_contains_point__right_edge_outside():
    assert m.contains_point((0, 0, 10, 10), 10, 5) is False


def test_contains_point__bottom_edge_outside():
    assert m.contains_point((0, 0, 10, 10), 5, 10) is False


def test_contains_point__far_away():
    assert m.contains_point((0, 0, 10, 10), -1, 5) is False


def test_split_columns__three():
    assert m.split_columns((0, 0, 9, 3), 3) == [(0, 0, 3, 3), (3, 0, 3, 3), (6, 0, 3, 3)]


def test_split_columns__offset_origin():
    assert m.split_columns((10, 5, 8, 2), 2) == [(10, 5, 4, 2), (14, 5, 4, 2)]


def test_split_columns__single():
    assert m.split_columns((1, 1, 5, 5), 1) == [(1, 1, 5, 5)]


def test_split_columns__zero_raises():
    with pytest.raises(ValueError):
        m.split_columns((0, 0, 5, 5), 0)


def test_inflate__grow():
    assert m.inflate((2, 2, 4, 4), 1) == (1, 1, 6, 6)


def test_inflate__shrink():
    assert m.inflate((0, 0, 10, 6), -1) == (1, 1, 8, 4)


def test_inflate__shrink_past_zero_centres():
    assert m.inflate((0, 0, 2, 10), -3) == (1, 3, 0, 4)
