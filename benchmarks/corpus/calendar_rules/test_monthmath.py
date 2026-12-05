import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.calendar_rules.monthmath"))

from datetime import date

import pytest


def test_days_in_month__leap_february():
    assert m.days_in_month(2024, 2) == 29


def test_days_in_month__common_february():
    assert m.days_in_month(2023, 2) == 28


def test_days_in_month__century_rules():
    assert m.days_in_month(1900, 2) == 28
    assert m.days_in_month(2000, 2) == 29


def test_days_in_month__thirty_and_thirty_one():
    assert (m.days_in_month(2023, 11), m.days_in_month(2023, 12)) == (30, 31)


def test_days_in_month__bad_month_raises():
    with pytest.raises(ValueError):
        m.days_in_month(2024, 0)


def test_add_months__simple():
    assert m.add_months(date(2024, 1, 15), 1) == date(2024, 2, 15)


def test_add_months__backward_across_year():
    assert m.add_months(date(2024, 3, 10), -4) == date(2023, 11, 10)


def test_add_months__clamps_to_leap_february():
    assert m.add_months(date(2024, 1, 31), 1) == date(2024, 2, 29)


def test_add_months__clamps_to_short_month_not_next_month():
    assert m.add_months(date(2023, 3, 31), 1) == date(2023, 4, 30)


def test_add_months__zero():
    assert m.add_months(date(2024, 5, 31), 0) == date(2024, 5, 31)


def test_add_months__forward_across_year():
    assert m.add_months(date(2023, 12, 1), 2) == date(2024, 2, 1)


def test_quarter_bounds__first():
    assert m.quarter_bounds(2024, 1) == (date(2024, 1, 1), date(2024, 3, 31))


def test_quarter_bounds__second_ends_june_thirtieth():
    assert m.quarter_bounds(2024, 2) == (date(2024, 4, 1), date(2024, 6, 30))


def test_quarter_bounds__fourth():
    assert m.quarter_bounds(2024, 4) == (date(2024, 10, 1), date(2024, 12, 31))


def test_quarter_bounds__bad_quarter_raises():
    with pytest.raises(ValueError):
        m.quarter_bounds(2024, 5)


def test_months_between__one_day_short():
    assert m.months_between(date(2024, 1, 15), date(2024, 2, 14)) == 0


def test_months_between__exact_month():
    assert m.months_between(date(2024, 1, 15), date(2024, 2, 15)) == 1


def test_months_between__across_years():
    assert m.months_between(date(2023, 11, 20), date(2024, 3, 20)) == 4


def test_months_between__reversed_raises():
    with pytest.raises(ValueError):
        m.months_between(date(2024, 3, 1), date(2024, 2, 1))
