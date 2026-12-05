import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.geometry.paperfmt"))

import pytest


def test_paper_size_mm__a4_portrait():
    assert m.paper_size_mm("A4") == (210, 297)


def test_paper_size_mm__landscape_swaps():
    assert m.paper_size_mm("A3", landscape=True) == (420, 297)


def test_paper_size_mm__case_and_spaces_ignored():
    assert m.paper_size_mm("  a5 ") == (148, 210)


def test_paper_size_mm__unknown_raises():
    with pytest.raises(ValueError):
        m.paper_size_mm("B5")


def test_printable_area__simple():
    assert m.printable_area(210, 297, 10) == (190, 277)


def test_printable_area__zero_margin():
    assert m.printable_area(100, 200, 0) == (100, 200)


def test_printable_area__margin_capped_at_quarter_of_short_side():
    assert m.printable_area(200, 400, 90) == (100, 300)


def test_printable_area__negative_margin_raises():
    with pytest.raises(ValueError):
        m.printable_area(100, 100, -1)


def test_mm_to_points__one_inch():
    assert m.mm_to_points(25.4) == 72.0


def test_mm_to_points__rounds_to_two_places():
    assert m.mm_to_points(1) == 2.83


def test_mm_to_points__zero():
    assert m.mm_to_points(0) == 0.0


def test_mm_to_points__negative_raises():
    with pytest.raises(ValueError):
        m.mm_to_points(-1)


def test_booklet_pages__multiple_of_four_unchanged():
    assert m.booklet_pages(8) == 8


def test_booklet_pages__rounds_up_to_four():
    assert m.booklet_pages(5) == 8
    assert m.booklet_pages(9) == 12


def test_booklet_pages__one_page():
    assert m.booklet_pages(1) == 4


def test_booklet_pages__zero_and_negative():
    assert m.booklet_pages(0) == 0
    with pytest.raises(ValueError):
        m.booklet_pages(-4)
