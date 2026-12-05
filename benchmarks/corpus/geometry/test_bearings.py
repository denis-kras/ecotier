import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.geometry.bearings"))

import pytest


def test_normalize_degrees__negative():
    assert m.normalize_degrees(-90) == 270.0


def test_normalize_degrees__full_turn_is_zero():
    assert m.normalize_degrees(360) == 0.0


def test_normalize_degrees__many_turns():
    assert m.normalize_degrees(725) == 5.0


def test_normalize_degrees__already_in_range():
    assert m.normalize_degrees(359.5) == 359.5


def test_compass_bearing__north():
    assert m.compass_bearing(0, 5) == 0.0


def test_compass_bearing__east_and_south():
    assert m.compass_bearing(3, 0) == 90.0
    assert m.compass_bearing(0, -2) == 180.0


def test_compass_bearing__rounds_to_one_decimal():
    assert m.compass_bearing(1, 2) == 26.6


def test_compass_bearing__rounding_up_to_360_wraps():
    assert m.compass_bearing(-1, 20000) == 0.0


def test_compass_bearing__zero_raises():
    with pytest.raises(ValueError):
        m.compass_bearing(0, 0)


def test_angle_difference__simple():
    assert m.angle_difference(10, 50) == 40.0


def test_angle_difference__across_north():
    assert m.angle_difference(350, 10) == 20.0


def test_angle_difference__counter_clockwise_is_negative():
    assert m.angle_difference(10, 350) == -20.0


def test_angle_difference__half_turn_is_positive():
    assert m.angle_difference(0, 180) == 180.0
    assert m.angle_difference(90, 270) == 180.0


def test_rotate_toward__within_reach():
    assert m.rotate_toward(350, 10, 30) == 10.0


def test_rotate_toward__capped_clockwise():
    assert m.rotate_toward(0, 90, 10) == 10.0


def test_rotate_toward__capped_counter_clockwise_wraps():
    assert m.rotate_toward(5, 270, 20) == 345.0


def test_rotate_toward__negative_step_raises():
    with pytest.raises(ValueError):
        m.rotate_toward(0, 10, -1)


def test_normalize_degrees__tiny_negative_never_360():
    assert m.normalize_degrees(-1e-20) == 0.0
