import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.calendar_rules.holidayrules"))

from datetime import date

import pytest


def test_observed_date__weekday_unchanged():
    assert m.observed_date(date(2024, 7, 4)) == date(2024, 7, 4)


def test_observed_date__saturday_to_friday():
    assert m.observed_date(date(2026, 7, 4)) == date(2026, 7, 3)


def test_observed_date__sunday_to_monday():
    assert m.observed_date(date(2027, 7, 4)) == date(2027, 7, 5)


def test_observed_date__sunday_new_year_moves_forward():
    assert m.observed_date(date(2023, 1, 1)) == date(2023, 1, 2)


def test_observed_date__saturday_new_year_goes_back_a_year():
    assert m.observed_date(date(2022, 1, 1)) == date(2021, 12, 31)


def test_nth_weekday_of_month__fourth_thursday():
    assert m.nth_weekday_of_month(2024, 11, 3, 4) == date(2024, 11, 28)


def test_nth_weekday_of_month__first_can_be_day_one():
    assert m.nth_weekday_of_month(2024, 9, 6, 1) == date(2024, 9, 1)


def test_nth_weekday_of_month__fifth_occurrence():
    assert m.nth_weekday_of_month(2024, 2, 3, 5) == date(2024, 2, 29)


def test_nth_weekday_of_month__missing_fifth_raises():
    with pytest.raises(ValueError):
        m.nth_weekday_of_month(2023, 2, 2, 5)


def test_nth_weekday_of_month__n_out_of_range_raises():
    with pytest.raises(ValueError):
        m.nth_weekday_of_month(2024, 5, 0, 6)


def test_last_weekday_of_month__last_monday():
    assert m.last_weekday_of_month(2024, 5, 0) == date(2024, 5, 27)


def test_last_weekday_of_month__month_end_is_weekday():
    assert m.last_weekday_of_month(2024, 8, 5) == date(2024, 8, 31)


def test_last_weekday_of_month__leap_february():
    assert m.last_weekday_of_month(2024, 2, 3) == date(2024, 2, 29)


def test_easter_sunday__2024():
    assert m.easter_sunday(2024) == date(2024, 3, 31)


def test_easter_sunday__2025():
    assert m.easter_sunday(2025) == date(2025, 4, 20)


def test_easter_sunday__year_2000():
    assert m.easter_sunday(2000) == date(2000, 4, 23)


def test_easter_sunday__early_limit():
    assert m.easter_sunday(1818) == date(1818, 3, 22)


def test_easter_sunday__before_1583_raises():
    with pytest.raises(ValueError):
        m.easter_sunday(1500)
