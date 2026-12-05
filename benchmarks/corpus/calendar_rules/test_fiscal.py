import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.calendar_rules.fiscal"))

from datetime import date

import pytest


def test_fiscal_year__before_start():
    assert m.fiscal_year(date(2024, 3, 15)) == 2024


def test_fiscal_year__after_start():
    assert m.fiscal_year(date(2024, 10, 1)) == 2025


def test_fiscal_year__first_day_of_start_month():
    assert m.fiscal_year(date(2024, 4, 1)) == 2025


def test_fiscal_year__january_start_is_calendar_year():
    assert m.fiscal_year(date(2024, 1, 1), start_month=1) == 2024


def test_fiscal_year__day_before_start_month():
    assert m.fiscal_year(date(2024, 3, 31)) == 2024


def test_fiscal_year__bad_month_raises():
    with pytest.raises(ValueError):
        m.fiscal_year(date(2024, 3, 15), start_month=13)


def test_fiscal_quarter__first_month():
    assert m.fiscal_quarter(date(2024, 4, 30)) == 1


def test_fiscal_quarter__wraps_into_new_year():
    assert m.fiscal_quarter(date(2024, 1, 1)) == 4


def test_fiscal_quarter__custom_start():
    assert m.fiscal_quarter(date(2024, 9, 10), start_month=7) == 1
    assert m.fiscal_quarter(date(2024, 10, 1), start_month=7) == 2


def test_fiscal_year_bounds__default():
    assert m.fiscal_year_bounds(2025) == (date(2024, 4, 1), date(2025, 3, 31))


def test_fiscal_year_bounds__january_start():
    assert m.fiscal_year_bounds(2024, start_month=1) == (date(2024, 1, 1), date(2024, 12, 31))


def test_fiscal_year_bounds__leap_february_end():
    assert m.fiscal_year_bounds(2024, start_month=3)[1] == date(2024, 2, 29)


def test_is_fiscal_year_end__true():
    assert m.is_fiscal_year_end(date(2025, 3, 31)) is True


def test_is_fiscal_year_end__false_day_before():
    assert m.is_fiscal_year_end(date(2025, 3, 30)) is False


def test_is_fiscal_year_end__december_year_end():
    assert m.is_fiscal_year_end(date(2024, 12, 31), start_month=1) is True
