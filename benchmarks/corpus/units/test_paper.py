import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.units.paper"))

import pytest


def test_a_series_mm__a4():
    assert m.a_series_mm(4) == (210, 297)


def test_a_series_mm__a0_and_a1():
    assert (m.a_series_mm(0), m.a_series_mm(1)) == ((841, 1189), (594, 841))


def test_a_series_mm__a10():
    assert m.a_series_mm(10) == (26, 37)


def test_a_series_mm__out_of_range_raises():
    with pytest.raises(ValueError):
        m.a_series_mm(11)


def test_fits_on_sheet__upright():
    assert m.fits_on_sheet(200, 290, 4) is True


def test_fits_on_sheet__too_big():
    assert m.fits_on_sheet(300, 400, 4) is False


def test_fits_on_sheet__turned_item():
    assert m.fits_on_sheet(290, 200, 4) is True


def test_fits_on_sheet__exact_size():
    assert m.fits_on_sheet(210, 297, 4) is True


def test_fits_on_sheet__bad_size_raises():
    with pytest.raises(ValueError):
        m.fits_on_sheet(0, 10, 4)


def test_pages_per_sheet__a5_on_a3():
    assert m.pages_per_sheet(5, 3) == 4


def test_pages_per_sheet__same_size():
    assert m.pages_per_sheet(4, 4) == 1


def test_pages_per_sheet__bigger_page_raises():
    with pytest.raises(ValueError):
        m.pages_per_sheet(3, 5)


def test_mm_to_points__a4_width():
    assert m.mm_to_points(210) == 595


def test_mm_to_points__one_inch():
    assert m.mm_to_points(25.4) == 72


def test_mm_to_points__negative_raises():
    with pytest.raises(ValueError):
        m.mm_to_points(-1)
