import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.taxrules.perdiem"))

import pytest


def test_daily_allowance__under_eight_hours():
    assert m.daily_allowance(7.5, 1500, 3000) == 0


def test_daily_allowance__exactly_eight_hours():
    assert m.daily_allowance(8, 1500, 3000) == 1500


def test_daily_allowance__just_under_a_full_day():
    assert m.daily_allowance(23.9, 1500, 3000) == 1500


def test_daily_allowance__exactly_twenty_four_hours():
    assert m.daily_allowance(24, 1500, 3000) == 3000


def test_daily_allowance__negative_raises():
    with pytest.raises(ValueError):
        m.daily_allowance(-1, 1500, 3000)


def test_meal_deduction__no_meals():
    assert m.meal_deduction(3000, False, False, False) == 3000


def test_meal_deduction__breakfast():
    assert m.meal_deduction(3000, True, False, False) == 2400


def test_meal_deduction__lunch():
    assert m.meal_deduction(3000, False, True, False) == 1800


def test_meal_deduction__all_meals():
    assert m.meal_deduction(3000, True, True, True) == 0


def test_meal_deduction__deduction_rounds_down():
    assert m.meal_deduction(1003, False, False, True) == 602


def test_long_stay_allowance__last_full_day():
    assert m.long_stay_allowance(30, 3000) == 3000


def test_long_stay_allowance__first_reduced_day():
    assert m.long_stay_allowance(31, 3001) == 1501


def test_long_stay_allowance__custom_limit():
    assert m.long_stay_allowance(11, 3000, reduce_after=10) == 1500


def test_long_stay_allowance__day_zero_raises():
    with pytest.raises(ValueError):
        m.long_stay_allowance(0, 3000)


def test_trip_total__mixed_days():
    assert m.trip_total([24, 8, 7], 1000, 2500) == 3500


def test_trip_total__empty():
    assert m.trip_total([], 1000, 2500) == 0


def test_trip_total__all_short_days():
    assert m.trip_total([1, 2, 3], 1000, 2500) == 0
