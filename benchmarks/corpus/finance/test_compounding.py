import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.finance.compounding"))

import pytest


def test_compound_value__yearly():
    assert m.compound_value(1000, 5, 1, periods_per_year=1) == 1050.0


def test_compound_value__default_is_monthly():
    assert m.compound_value(1000, 12, 1) == 1126.83


def test_compound_value__explicit_quarterly():
    assert m.compound_value(1000, 12, 1, periods_per_year=4) == 1125.51


def test_compound_value__zero_rate():
    assert m.compound_value(500, 0, 10) == 500.0


def test_compound_value__bad_periods_raises():
    with pytest.raises(ValueError):
        m.compound_value(1000, 5, 1, periods_per_year=0)


def test_effective_annual_rate__monthly():
    assert m.effective_annual_rate(12, 12) == 12.683


def test_effective_annual_rate__single_period_equals_nominal():
    assert m.effective_annual_rate(6, 1) == 6.0


def test_effective_annual_rate__bad_periods_raises():
    with pytest.raises(ValueError):
        m.effective_annual_rate(6, 0)


def test_years_to_double__ten_percent():
    assert m.years_to_double(10) == 7.3


def test_years_to_double__seven_two():
    assert m.years_to_double(7.2) == 10.0


def test_years_to_double__zero_rate_raises():
    with pytest.raises(ValueError):
        m.years_to_double(0)


def test_real_return__moderate_inflation():
    assert m.real_return(5, 2) == 2.94


def test_real_return__negative_result():
    assert m.real_return(2, 5) == -2.86


def test_real_return__equal_rates_is_zero():
    assert m.real_return(3, 3) == 0.0
