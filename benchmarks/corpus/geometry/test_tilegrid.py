import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.geometry.tilegrid"))

import pytest


def test_tiles_needed__exact():
    assert m.tiles_needed(10, 6, 5, 3) == 4


def test_tiles_needed__rounds_each_direction_up():
    assert m.tiles_needed(11, 7, 5, 3) == 9


def test_tiles_needed__single_tile_larger_than_area():
    assert m.tiles_needed(2, 2, 50, 50) == 1


def test_tiles_needed__zero_size_raises():
    with pytest.raises(ValueError):
        m.tiles_needed(10, 10, 0, 5)


def test_cell_index__origin():
    assert m.cell_index(0, 0, 3) == 0


def test_cell_index__row_major():
    assert m.cell_index(2, 1, 3) == 5


def test_cell_index__second_row_start():
    assert m.cell_index(0, 2, 4) == 8


def test_cell_index__col_out_of_range_raises():
    with pytest.raises(ValueError):
        m.cell_index(3, 0, 3)


def test_cell_index__negative_row_raises():
    with pytest.raises(ValueError):
        m.cell_index(0, -1, 3)


def test_cell_origin__no_gap():
    assert m.cell_origin(3, 2, 10, 5) == (30, 10)


def test_cell_origin__with_gap():
    assert m.cell_origin(1, 1, 10, 5, gap=2) == (12, 7)


def test_cell_origin__first_cell_is_origin():
    assert m.cell_origin(0, 0, 10, 5, gap=4) == (0, 0)


def test_fit_count__no_gap():
    assert m.fit_count(100, 20) == 5


def test_fit_count__gap_has_no_trailing_space():
    assert m.fit_count(110, 20, gap=10) == 4


def test_fit_count__exact_fit_with_gap():
    assert m.fit_count(50, 10, gap=10) == 3


def test_fit_count__tile_too_big():
    assert m.fit_count(10, 20, gap=2) == 0


def test_fit_count__bad_tile_raises():
    with pytest.raises(ValueError):
        m.fit_count(100, 0)
