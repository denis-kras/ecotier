import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.finance.depreciation"))

import pytest


def test_straight_line_annual__no_salvage():
    assert m.straight_line_annual(12000, 0, 4) == 3000.0


def test_straight_line_annual__salvage_is_deducted():
    assert m.straight_line_annual(10000, 1000, 5) == 1800.0


def test_straight_line_annual__salvage_equal_to_cost():
    assert m.straight_line_annual(500, 500, 3) == 0.0


def test_straight_line_annual__rounds_to_cents():
    assert m.straight_line_annual(1000, 0, 3) == 333.33


def test_straight_line_annual__zero_life_raises():
    with pytest.raises(ValueError):
        m.straight_line_annual(1000, 0, 0)


def test_book_value_after__mid_life():
    assert m.book_value_after(10000, 1000, 5, 2) == 6400.0


def test_book_value_after__past_the_end_stays_at_salvage():
    assert m.book_value_after(10000, 1000, 5, 9) == 1000.0


def test_book_value_after__part_year():
    assert m.book_value_after(10000, 0, 4, 2.5) == 3750.0


def test_sum_of_years_schedule__first_year_is_largest():
    assert m.sum_of_years_schedule(6000, 0, 3) == [3000.0, 2000.0, 1000.0]


def test_sum_of_years_schedule__last_charge_absorbs_rounding():
    result = m.sum_of_years_schedule(1000, 0, 3)
    assert result == [500.0, 333.33, 166.67]


def test_sum_of_years_schedule__single_year():
    assert m.sum_of_years_schedule(5000, 1000, 1) == [4000.0]


def test_units_of_production_charge__typical():
    assert m.units_of_production_charge(20000, 2000, 90000, 15000) == 3000.0


def test_units_of_production_charge__no_use():
    assert m.units_of_production_charge(20000, 2000, 90000, 0) == 0.0


def test_units_of_production_charge__over_total_raises():
    with pytest.raises(ValueError):
        m.units_of_production_charge(20000, 2000, 90000, 90001)
