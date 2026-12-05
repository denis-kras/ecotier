import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.geometry.circles"))

import math

import pytest


def test_arc_length__quarter_turn():
    assert m.arc_length(2, 90) == pytest.approx(math.pi)


def test_arc_length__negative_angle_ignores_sign():
    assert m.arc_length(1, -90) == pytest.approx(math.pi / 2)


def test_arc_length__not_wrapped_above_360():
    assert m.arc_length(1, 720) == pytest.approx(4 * math.pi)


def test_arc_length__negative_radius_raises():
    with pytest.raises(ValueError):
        m.arc_length(-1, 90)


def test_circle_relation__separate():
    assert m.circle_relation(1, 1, 5) == "separate"


def test_circle_relation__touching_outside():
    assert m.circle_relation(3, 2, 5) == "touching"


def test_circle_relation__touching_inside():
    assert m.circle_relation(5, 2, 3) == "touching"


def test_circle_relation__nested():
    assert m.circle_relation(5, 2, 1) == "nested"


def test_circle_relation__crossing():
    assert m.circle_relation(3, 3, 4) == "crossing"


def test_chord_length__diameter():
    assert m.chord_length(3, 180) == 6.0


def test_chord_length__rounds_to_four_places():
    assert m.chord_length(10, 90) == 14.1421


def test_chord_length__sixty_degrees_equals_radius():
    assert m.chord_length(7, 60) == 7.0


def test_chord_length__zero_angle():
    assert m.chord_length(4, 0) == 0.0


def test_point_on_circle__right():
    assert m.point_on_circle(0, 0, 3, 0) == (3.0, 0.0)


def test_point_on_circle__top_with_offset():
    assert m.point_on_circle(2, 5, 1, 90) == (2.0, 6.0)


def test_point_on_circle__rounded_to_six_places():
    assert m.point_on_circle(0, 0, 1, 45) == (0.707107, 0.707107)
