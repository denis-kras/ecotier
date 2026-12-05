import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scheduling.queue_wait"))

import pytest


def test_expected_wait__exact_division():
    assert m.expected_wait(6, 5, 2) == 15


def test_expected_wait__rounds_up():
    assert m.expected_wait(3, 5, 2) == 8


def test_expected_wait__nobody_ahead():
    assert m.expected_wait(0, 5) == 0


def test_expected_wait__single_counter_default():
    assert m.expected_wait(4, 7) == 28


def test_expected_wait__tiny_fraction_still_rounds_up():
    assert m.expected_wait(1, 1, 60) == 1


def test_expected_wait__no_counters_raises():
    with pytest.raises(ValueError):
        m.expected_wait(3, 5, 0)


def test_ready_time__same_day():
    assert m.ready_time(600, 45) == 645


def test_ready_time__wraps_midnight():
    assert m.ready_time(1420, 30) == 10


def test_ready_time__lands_on_midnight():
    assert m.ready_time(1380, 60) == 0


def test_served_in_window__whole():
    assert m.served_in_window(12, 30) == 6


def test_served_in_window__rounds_down():
    assert m.served_in_window(10, 45) == 7


def test_served_in_window__short_window():
    assert m.served_in_window(10, 5) == 0


def test_wait_band__short_boundary():
    assert m.wait_band(10) == "short"


def test_wait_band__medium_range():
    assert (m.wait_band(11), m.wait_band(30)) == ("medium", "medium")


def test_wait_band__long():
    assert m.wait_band(31) == "long"


def test_wait_band__negative_raises():
    with pytest.raises(ValueError):
        m.wait_band(-1)
