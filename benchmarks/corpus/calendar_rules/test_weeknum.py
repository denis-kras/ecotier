import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.calendar_rules.weeknum"))

from datetime import date

import pytest


def test_iso_week_label__mid_year():
    assert m.iso_week_label(date(2024, 3, 15)) == "2024-W11"


def test_iso_week_label__year_boundary_forward():
    assert m.iso_week_label(date(2024, 12, 30)) == "2025-W01"


def test_iso_week_label__year_boundary_backward():
    assert m.iso_week_label(date(2021, 1, 1)) == "2020-W53"


def test_iso_week_label__single_digit_week_is_padded():
    assert m.iso_week_label(date(2024, 1, 3)) == "2024-W01"


def test_iso_week_label__week_nine_padded():
    assert m.iso_week_label(date(2024, 2, 28)) == "2024-W09"


def test_weeks_in_iso_year__thursday_start():
    assert m.weeks_in_iso_year(2015) == 53


def test_weeks_in_iso_year__ordinary_year():
    assert m.weeks_in_iso_year(2023) == 52


def test_weeks_in_iso_year__leap_wednesday_start():
    assert m.weeks_in_iso_year(2020) == 53


def test_us_week_number__first_day():
    assert m.us_week_number(date(2024, 1, 1)) == 1


def test_us_week_number__first_sunday_starts_week_two():
    assert m.us_week_number(date(2024, 1, 7)) == 2


def test_us_week_number__sunday_new_year():
    assert m.us_week_number(date(2023, 1, 1)) == 1
    assert m.us_week_number(date(2023, 1, 8)) == 2


def test_us_week_number__year_end():
    assert m.us_week_number(date(2024, 12, 31)) == 53


def test_week_start__monday_default():
    assert m.week_start(date(2024, 3, 15)) == date(2024, 3, 11)


def test_week_start__sunday_first():
    assert m.week_start(date(2024, 3, 15), first_weekday=6) == date(2024, 3, 10)


def test_week_start__already_start():
    assert m.week_start(date(2024, 3, 11)) == date(2024, 3, 11)


def test_week_start__bad_weekday_raises():
    with pytest.raises(ValueError):
        m.week_start(date(2024, 3, 15), first_weekday=7)
