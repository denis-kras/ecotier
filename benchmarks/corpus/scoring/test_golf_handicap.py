import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scoring.golf_handicap"))

import pytest


def test_course_handicap__neutral_course():
    assert m.course_handicap(15.4, 113, 70.0, 70) == 15


def test_course_handicap__easy_course_negative():
    assert m.course_handicap(0.0, 113, 69.0, 72) == -3


def test_course_handicap__half_rounds_up():
    assert m.course_handicap(10.5, 113, 72.0, 72) == 11


def test_course_handicap__bad_slope_raises():
    with pytest.raises(ValueError):
        m.course_handicap(10.0, 0, 72.0, 72)


def test_playing_handicap__default_allowance():
    assert m.playing_handicap(30) == 29


def test_playing_handicap__full_allowance():
    assert m.playing_handicap(14, 100) == 14


def test_playing_handicap__negative_floor():
    assert m.playing_handicap(-3, 100) == 0


def test_playing_handicap__half_rounds_up():
    assert m.playing_handicap(10, 85) == 9


def test_strokes_on_hole__hardest_hole():
    assert m.strokes_on_hole(1, 1) == 1


def test_strokes_on_hole__index_equal_to_remainder():
    assert m.strokes_on_hole(10, 10) == 1


def test_strokes_on_hole__index_above_remainder():
    assert m.strokes_on_hole(10, 11) == 0


def test_strokes_on_hole__second_lap():
    assert m.strokes_on_hole(30, 12) == 2


def test_strokes_on_hole__bad_index_raises():
    with pytest.raises(ValueError):
        m.strokes_on_hole(10, 19)


def test_capped_hole_score__below_cap():
    assert m.capped_hole_score(5, 4, 0) == 5


def test_capped_hole_score__above_cap():
    assert m.capped_hole_score(9, 4, 0) == 6


def test_capped_hole_score__cap_includes_strokes():
    assert m.capped_hole_score(10, 5, 2) == 9


def test_capped_hole_score__exactly_cap():
    assert m.capped_hole_score(7, 5, 0) == 7
