import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.finance.breakeven"))

import pytest


def test_contribution_margin_pct__typical():
    assert m.contribution_margin_pct(40, 25) == 37.5


def test_contribution_margin_pct__below_cost_is_negative():
    assert m.contribution_margin_pct(10, 12.5) == -25.0


def test_contribution_margin_pct__zero_price_raises():
    with pytest.raises(ValueError):
        m.contribution_margin_pct(0, 5)


def test_breakeven_units__exact():
    assert m.breakeven_units(1000, 25, 15) == 100


def test_breakeven_units__fraction_rounds_up():
    assert m.breakeven_units(1005, 25, 15) == 101


def test_breakeven_units__no_fixed_costs():
    assert m.breakeven_units(0, 25, 15) == 0


def test_breakeven_units__price_equal_to_cost_raises():
    with pytest.raises(ValueError):
        m.breakeven_units(1000, 15, 15)


def test_breakeven_revenue__typical():
    assert m.breakeven_revenue(30000, 40) == 75000.0


def test_breakeven_revenue__rounds_to_cents():
    assert m.breakeven_revenue(1000, 30) == 3333.33


def test_breakeven_revenue__zero_margin_raises():
    with pytest.raises(ValueError):
        m.breakeven_revenue(1000, 0)


def test_margin_of_safety_pct__above_breakeven():
    assert m.margin_of_safety_pct(120000, 90000) == 25.0


def test_margin_of_safety_pct__exactly_at_breakeven():
    assert m.margin_of_safety_pct(50000, 50000) == 0.0


def test_margin_of_safety_pct__below_breakeven_is_zero():
    assert m.margin_of_safety_pct(40000, 50000) == 0.0


def test_margin_of_safety_pct__rounds_to_one_decimal():
    assert m.margin_of_safety_pct(30000, 20000) == 33.3


def test_margin_of_safety_pct__zero_sales_raises():
    with pytest.raises(ValueError):
        m.margin_of_safety_pct(0, 100)
