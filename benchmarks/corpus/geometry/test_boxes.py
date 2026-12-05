import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.geometry.boxes"))

import pytest


def test_bounds_of_points__scattered():
    assert m.bounds_of_points([(1, 5), (4, 2), (3, 3)]) == (1, 2, 4, 5)


def test_bounds_of_points__negative_coordinates():
    assert m.bounds_of_points([(-3, -1), (2, 4)]) == (-3, -1, 2, 4)


def test_bounds_of_points__single_point():
    assert m.bounds_of_points([(7, 7)]) == (7, 7, 7, 7)


def test_bounds_of_points__empty_raises():
    with pytest.raises(ValueError):
        m.bounds_of_points([])


def test_merge_boxes__two_apart():
    assert m.merge_boxes([(0, 0, 2, 2), (5, 1, 6, 8)]) == (0, 0, 6, 8)


def test_merge_boxes__nested():
    assert m.merge_boxes([(0, 0, 10, 10), (2, 2, 3, 3)]) == (0, 0, 10, 10)


def test_merge_boxes__empty_is_none():
    assert m.merge_boxes([]) is None


def test_box_intersection__overlap():
    assert m.box_intersection((0, 0, 4, 4), (2, 1, 6, 3)) == (2, 1, 4, 3)


def test_box_intersection__apart_is_none():
    assert m.box_intersection((0, 0, 1, 1), (3, 3, 4, 4)) is None


def test_box_intersection__touching_edge_is_flat_box():
    assert m.box_intersection((0, 0, 2, 2), (2, 0, 4, 2)) == (2, 0, 2, 2)


def test_box_intersection__touching_corner():
    assert m.box_intersection((0, 0, 1, 1), (1, 1, 2, 2)) == (1, 1, 1, 1)


def test_expand_to_square__already_square():
    assert m.expand_to_square((0, 0, 4, 4)) == (0, 0, 4, 4)


def test_expand_to_square__wide_box_grows_vertically():
    assert m.expand_to_square((0, 0, 4, 2)) == (0, -1, 4, 3)


def test_expand_to_square__tall_box_grows_horizontally():
    assert m.expand_to_square((10, 0, 12, 6)) == (8, 0, 14, 6)


def test_expand_to_square__keeps_centre():
    x0, y0, x1, y1 = m.expand_to_square((1, 1, 2, 8))
    assert ((x0 + x1) / 2, (y0 + y1) / 2) == (1.5, 4.5)
