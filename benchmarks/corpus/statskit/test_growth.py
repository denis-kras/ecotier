import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.statskit.growth"))

import pytest


def test_percent_change__rise():
    assert m.percent_change(80, 100) == 25.0


def test_percent_change__fall():
    assert m.percent_change(200, 150) == -25.0


def test_percent_change__negative_base_uses_absolute_value():
    assert m.percent_change(-50, -25) == 50.0


def test_percent_change__zero_old_raises():
    with pytest.raises(ValueError):
        m.percent_change(0, 5)


def test_cagr__two_years():
    assert m.cagr(100, 121, 2) == 10.0


def test_cagr__decline():
    assert m.cagr(200, 100, 1) == -50.0


def test_cagr__fractional_years():
    assert m.cagr(100, 110, 0.5) == 21.0


def test_cagr__non_positive_start_raises():
    with pytest.raises(ValueError):
        m.cagr(0, 10, 1)


def test_project_value__compound():
    assert m.project_value(1000, 5, 2) == 1102.5


def test_project_value__negative_rate():
    assert m.project_value(200, -50, 1) == 100.0


def test_project_value__zero_periods():
    assert m.project_value(123.456, 7, 0) == 123.46


def test_project_value__rate_at_minus_100_raises():
    with pytest.raises(ValueError):
        m.project_value(10, -100, 1)


def test_doubling_time__hundred_percent():
    assert m.doubling_time(100) == 1


def test_doubling_time__fifty_percent():
    assert m.doubling_time(50) == 2


def test_doubling_time__rounds_up():
    assert m.doubling_time(10) == 8


def test_doubling_time__zero_rate_raises():
    with pytest.raises(ValueError):
        m.doubling_time(0)
