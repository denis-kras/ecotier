import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.shipping.routelegs"))

import pytest


def test_leg_minutes__driving_only():
    assert m.leg_minutes(120, 60) == 120


def test_leg_minutes__rounds_up_to_minute():
    assert m.leg_minutes(10, 40) == 15 and m.leg_minutes(1, 7) == 9


def test_leg_minutes__one_stop():
    assert m.leg_minutes(100, 50, 1, 10) == 130


def test_leg_minutes__each_stop_adds_dwell():
    assert m.leg_minutes(100, 50, 3, 10) == 150


def test_leg_minutes__default_dwell_applies_per_stop():
    assert m.leg_minutes(60, 60, 2) == 120


def test_leg_minutes__zero_speed_raises():
    with pytest.raises(ValueError):
        m.leg_minutes(10, 0)


def test_arrival_time__same_day():
    assert m.arrival_time(600, 120) == (0, 720)


def test_arrival_time__next_day():
    assert m.arrival_time(1380, 120) == (1, 60)


def test_arrival_time__multiple_days():
    assert m.arrival_time(0, 3000) == (2, 120)


def test_arrival_time__bad_departure_raises():
    with pytest.raises(ValueError):
        m.arrival_time(1440, 10)


def test_breaks_required__none_for_short():
    assert m.breaks_required(100) == 0 and m.breaks_required(0) == 0


def test_breaks_required__limit_needs_no_break():
    assert m.breaks_required(270) == 0


def test_breaks_required__just_over_limit():
    assert m.breaks_required(271) == 1 and m.breaks_required(540) == 1


def test_breaks_required__two_breaks():
    assert m.breaks_required(541) == 2 and m.breaks_required(600) == 2


def test_breaks_required__negative_raises():
    with pytest.raises(ValueError):
        m.breaks_required(-5)


def test_route_total_minutes__no_break():
    assert m.route_total_minutes([100, 100]) == 200


def test_route_total_minutes__one_break():
    assert m.route_total_minutes([200, 200]) == 445


def test_route_total_minutes__custom_break():
    assert m.route_total_minutes([300], break_minutes=20) == 320


def test_route_total_minutes__empty():
    assert m.route_total_minutes([]) == 0
