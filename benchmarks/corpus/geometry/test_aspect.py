import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.geometry.aspect"))

import pytest


def test_fit_inside__width_limited():
    assert m.fit_inside(1920, 1080, 960, 960) == (960, 540)


def test_fit_inside__height_limited():
    assert m.fit_inside(100, 100, 50, 80) == (50, 50)


def test_fit_inside__scales_up():
    assert m.fit_inside(10, 5, 40, 40) == (40, 20)


def test_fit_inside__other_dimension_rounds_down():
    assert m.fit_inside(30, 20, 10, 10) == (10, 6)


def test_fit_inside__other_dimension_rounds_down_second_case():
    assert m.fit_inside(7, 10, 100, 30) == (21, 30)


def test_fit_inside__zero_raises():
    with pytest.raises(ValueError):
        m.fit_inside(0, 10, 5, 5)


def test_simplify_ratio__widescreen():
    assert m.simplify_ratio(1920, 1080) == (16, 9)


def test_simplify_ratio__already_reduced():
    assert m.simplify_ratio(7, 5) == (7, 5)


def test_simplify_ratio__square():
    assert m.simplify_ratio(640, 640) == (1, 1)


def test_simplify_ratio__non_positive_raises():
    with pytest.raises(ValueError):
        m.simplify_ratio(16, 0)


def test_fill_crop__wide_source():
    assert m.fill_crop(1920, 1080, 1, 1) == (420, 0, 1080, 1080)


def test_fill_crop__tall_target():
    assert m.fill_crop(100, 100, 2, 1) == (0, 25, 100, 50)


def test_fill_crop__same_proportions_is_whole_picture():
    assert m.fill_crop(160, 90, 16, 9) == (0, 0, 160, 90)


def test_fill_crop__offset_rounds_down():
    assert m.fill_crop(101, 50, 1, 1) == (25, 0, 50, 50)


def test_height_for_width__exact():
    assert m.height_for_width(1600, 900, 800) == 450


def test_height_for_width__rounds_to_nearest():
    assert m.height_for_width(3, 1, 10) == 3
    assert m.height_for_width(3, 1, 11) == 4


def test_height_for_width__half_rounds_up():
    assert m.height_for_width(4, 1, 2) == 1
