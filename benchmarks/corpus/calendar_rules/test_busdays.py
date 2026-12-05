import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.calendar_rules.busdays"))

from datetime import date


def test_is_business_day__weekday():
    assert m.is_business_day(date(2024, 1, 3)) is True


def test_is_business_day__weekend():
    assert m.is_business_day(date(2024, 1, 7)) is False


def test_is_business_day__listed_holiday():
    assert m.is_business_day(date(2024, 1, 3), holidays={date(2024, 1, 3)}) is False


def test_add_business_days__over_weekend():
    assert m.add_business_days(date(2024, 1, 5), 1) == date(2024, 1, 8)


def test_add_business_days__backward():
    assert m.add_business_days(date(2024, 1, 8), -1) == date(2024, 1, 5)


def test_add_business_days__zero_keeps_weekend_start():
    assert m.add_business_days(date(2024, 1, 6), 0) == date(2024, 1, 6)


def test_add_business_days__skips_holiday():
    assert m.add_business_days(date(2024, 1, 1), 2, holidays=[date(2024, 1, 2)]) == date(2024, 1, 4)


def test_add_business_days__backward_skips_holiday():
    assert m.add_business_days(date(2024, 1, 9), -1, holidays=(date(2024, 1, 8),)) == date(2024, 1, 5)


def test_count_business_days__one_week():
    assert m.count_business_days(date(2024, 1, 1), date(2024, 1, 8)) == 5


def test_count_business_days__end_excluded():
    assert m.count_business_days(date(2024, 1, 1), date(2024, 1, 3)) == 2


def test_count_business_days__end_before_start():
    assert m.count_business_days(date(2024, 1, 8), date(2024, 1, 1)) == 0


def test_count_business_days__holiday_not_counted():
    assert m.count_business_days(date(2024, 1, 1), date(2024, 1, 8), holidays={date(2024, 1, 3)}) == 4


def test_roll_forward__saturday():
    assert m.roll_forward(date(2024, 1, 6)) == date(2024, 1, 8)


def test_roll_forward__already_open():
    assert m.roll_forward(date(2024, 1, 9)) == date(2024, 1, 9)


def test_roll_forward__holiday_monday():
    assert m.roll_forward(date(2024, 1, 5), holidays={date(2024, 1, 5), date(2024, 1, 8)}) == date(2024, 1, 9)
