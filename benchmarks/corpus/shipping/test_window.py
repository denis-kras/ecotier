import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.shipping.window"))

import pytest


def test_window_length__same_day():
    assert m.window_length(540, 660) == 120


def test_window_length__past_midnight():
    assert m.window_length(1320, 120) == 240


def test_window_length__equal_times_raise():
    with pytest.raises(ValueError):
        m.window_length(300, 300)


def test_window_length__out_of_range_raises():
    with pytest.raises(ValueError):
        m.window_length(0, 1440)


def test_in_window__inside():
    assert m.in_window(600, 540, 660) is True


def test_in_window__start_inside_end_outside():
    assert m.in_window(540, 540, 660) is True
    assert m.in_window(660, 540, 660) is False


def test_in_window__overnight_late_part():
    assert m.in_window(1400, 1320, 120) is True


def test_in_window__overnight_early_part():
    assert m.in_window(60, 1320, 120) is True


def test_in_window__overnight_outside_and_end():
    assert m.in_window(120, 1320, 120) is False
    assert m.in_window(700, 1320, 120) is False


def test_in_window__bad_minute_raises():
    with pytest.raises(ValueError):
        m.in_window(1500, 540, 660)


def test_next_slot__same_day():
    assert m.next_slot(600, [900, 540, 720]) == (0, 720)


def test_next_slot__exact_match_counts():
    assert m.next_slot(720, [540, 720]) == (0, 720)


def test_next_slot__wraps_to_tomorrow():
    assert m.next_slot(1000, [720, 540]) == (1, 540)


def test_next_slot__empty_raises():
    with pytest.raises(ValueError):
        m.next_slot(100, [])


def test_format_window__plain():
    assert m.format_window(540, 690) == "09:00-11:30"


def test_format_window__overnight_suffix():
    assert m.format_window(1320, 120) == "22:00-02:00 (+1)"


def test_format_window__midnight_start():
    assert m.format_window(0, 59) == "00:00-00:59"


def test_format_window__empty_raises():
    with pytest.raises(ValueError):
        m.format_window(100, 100)
