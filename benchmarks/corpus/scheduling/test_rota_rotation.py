import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scheduling.rota_rotation"))

import pytest

P = ["early", "late", "off"]


def test_shift_for_day__day_zero_uses_offset():
    assert m.shift_for_day(P, 1, 0) == "late"


def test_shift_for_day__repeats():
    assert m.shift_for_day(P, 0, 7) == "late"


def test_shift_for_day__negative_day():
    assert m.shift_for_day(P, 0, -1) == "off"


def test_shift_for_day__empty_pattern_raises():
    with pytest.raises(ValueError):
        m.shift_for_day([], 0, 3)


def test_week_of_cycle__first_week():
    assert m.week_of_cycle(0) == 1
    assert m.week_of_cycle(6) == 1


def test_week_of_cycle__second_week():
    assert m.week_of_cycle(7) == 2


def test_week_of_cycle__week_boundary_13_14():
    assert (m.week_of_cycle(13), m.week_of_cycle(14)) == (2, 3)


def test_week_of_cycle__restarts():
    assert m.week_of_cycle(28) == 1


def test_week_of_cycle__custom_cycle():
    assert m.week_of_cycle(14, 2) == 1


def test_week_of_cycle__negative_raises():
    with pytest.raises(ValueError):
        m.week_of_cycle(-1)


def test_rest_hours__overnight():
    assert m.rest_hours(2, 1320, 3, 480) == 10


def test_rest_hours__same_day():
    assert m.rest_hours(2, 600, 2, 780) == 3


def test_rest_hours__rounds_down():
    assert m.rest_hours(2, 1320, 3, 539) == 10


def test_rest_hours__overlap_raises():
    with pytest.raises(ValueError):
        m.rest_hours(2, 700, 2, 600)


def test_is_rest_sufficient__exactly_minimum():
    assert m.is_rest_sufficient(2, 1320, 3, 540) is True


def test_is_rest_sufficient__one_hour_short():
    assert m.is_rest_sufficient(2, 1320, 3, 480) is False


def test_is_rest_sufficient__custom_minimum():
    assert m.is_rest_sufficient(2, 1320, 3, 480, min_hours=10) is True
