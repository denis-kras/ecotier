import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.calendar_rules.agerules"))

from datetime import date

import pytest


def test_age_in_years__day_before_birthday():
    assert m.age_in_years(date(2000, 5, 17), date(2024, 5, 16)) == 23


def test_age_in_years__on_birthday():
    assert m.age_in_years(date(2000, 5, 17), date(2024, 5, 17)) == 24


def test_age_in_years__leap_birth_in_common_year():
    assert m.age_in_years(date(2000, 2, 29), date(2023, 2, 28)) == 22
    assert m.age_in_years(date(2000, 2, 29), date(2023, 3, 1)) == 23


def test_age_in_years__same_day_is_zero():
    assert m.age_in_years(date(2024, 1, 1), date(2024, 1, 1)) == 0


def test_age_in_years__future_birth_raises():
    with pytest.raises(ValueError):
        m.age_in_years(date(2025, 1, 1), date(2024, 1, 1))


def test_next_birthday__today_counts():
    assert m.next_birthday(date(2000, 5, 17), date(2024, 5, 17)) == date(2024, 5, 17)


def test_next_birthday__rolls_to_next_year():
    assert m.next_birthday(date(2000, 5, 17), date(2024, 5, 18)) == date(2025, 5, 17)


def test_next_birthday__later_this_year():
    assert m.next_birthday(date(2000, 11, 2), date(2024, 5, 18)) == date(2024, 11, 2)


def test_next_birthday__leap_birth_common_year_is_march_first():
    assert m.next_birthday(date(2000, 2, 29), date(2023, 1, 10)) == date(2023, 3, 1)


def test_next_birthday__leap_birth_leap_year():
    assert m.next_birthday(date(2000, 2, 29), date(2024, 1, 10)) == date(2024, 2, 29)


def test_days_until_birthday__week_ahead():
    assert m.days_until_birthday(date(2000, 5, 17), date(2024, 5, 10)) == 7


def test_days_until_birthday__today_is_zero():
    assert m.days_until_birthday(date(2000, 5, 17), date(2024, 5, 17)) == 0


def test_days_until_birthday__day_after():
    assert m.days_until_birthday(date(2000, 5, 17), date(2024, 5, 18)) == 364


def test_is_milestone_anniversary__five_years():
    assert m.is_milestone_anniversary(date(2015, 6, 1), date(2020, 6, 1)) is True


def test_is_milestone_anniversary__off_year():
    assert m.is_milestone_anniversary(date(2015, 6, 1), date(2024, 6, 1)) is False


def test_is_milestone_anniversary__wrong_day():
    assert m.is_milestone_anniversary(date(2015, 6, 1), date(2025, 6, 2)) is False


def test_is_milestone_anniversary__zero_years_excluded():
    assert m.is_milestone_anniversary(date(2015, 6, 1), date(2015, 6, 1)) is False


def test_is_milestone_anniversary__custom_step():
    assert m.is_milestone_anniversary(date(2015, 6, 1), date(2018, 6, 1), step=3) is True


def test_is_milestone_anniversary__bad_step_raises():
    with pytest.raises(ValueError):
        m.is_milestone_anniversary(date(2015, 6, 1), date(2020, 6, 1), step=0)
