import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scheduling.clock_format"))

import pytest


def test_to_minutes__normal():
    assert m.to_minutes("09:05") == 545


def test_to_minutes__end_of_day():
    assert m.to_minutes("24:00") == 1440


def test_to_minutes__last_minute():
    assert m.to_minutes("23:59") == 1439


def test_to_minutes__bad_minutes_raise():
    with pytest.raises(ValueError):
        m.to_minutes("10:60")


def test_to_minutes__bad_form_raises():
    with pytest.raises(ValueError):
        m.to_minutes("9:05")


def test_to_clock__padded():
    assert m.to_clock(545) == "09:05"


def test_to_clock__wraps_forward():
    assert m.to_clock(1500) == "01:00"


def test_to_clock__full_day_is_midnight():
    assert m.to_clock(1440) == "00:00"


def test_to_clock__negative_wraps_backwards():
    assert m.to_clock(-1) == "23:59"


def test_add_minutes__plain():
    assert m.add_minutes(100, 50) == 150


def test_add_minutes__forward_past_midnight():
    assert m.add_minutes(1430, 20) == 10


def test_add_minutes__backward_past_midnight():
    assert m.add_minutes(10, -30) == 1420


def test_add_minutes__more_than_a_day():
    assert m.add_minutes(600, 1500) == 660


def test_add_minutes__negative_staying_in_day():
    assert m.add_minutes(100, -40) == 60


def test_round_up_to_slot__rounds_up():
    assert m.round_up_to_slot(541) == 555


def test_round_up_to_slot__boundary_unchanged():
    assert m.round_up_to_slot(540) == 540


def test_round_up_to_slot__custom_slot():
    assert m.round_up_to_slot(61, 30) == 90


def test_round_up_to_slot__bad_slot_raises():
    with pytest.raises(ValueError):
        m.round_up_to_slot(10, 0)
