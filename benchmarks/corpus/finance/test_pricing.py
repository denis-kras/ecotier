import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.finance.pricing"))

import pytest


def test_price_from_markup__quarter():
    assert m.price_from_markup(40, 25) == 50.0


def test_price_from_markup__zero_markup():
    assert m.price_from_markup(12.5, 0) == 12.5


def test_price_from_markup__rounds_to_cents():
    assert m.price_from_markup(19.99, 15) == 22.99


def test_price_from_margin__forty_percent():
    assert m.price_from_margin(60, 40) == 100.0


def test_price_from_margin__zero_margin_is_cost():
    assert m.price_from_margin(25, 0) == 25.0


def test_price_from_margin__hundred_raises():
    with pytest.raises(ValueError):
        m.price_from_margin(60, 100)


def test_markup_to_margin__doubling():
    assert m.markup_to_margin(100) == 50.0


def test_markup_to_margin__rounds():
    assert m.markup_to_margin(30) == 23.08


def test_markup_to_margin__zero():
    assert m.markup_to_margin(0) == 0.0


def test_max_discount_pct__typical():
    assert m.max_discount_pct(200, 100, 25) == 33


def test_max_discount_pct__exactly_on_the_limit_is_allowed():
    assert m.max_discount_pct(100, 60, 20) == 25


def test_max_discount_pct__rounds_down():
    assert m.max_discount_pct(100, 50, 30) == 28


def test_max_discount_pct__below_minimum_margin_is_zero():
    assert m.max_discount_pct(100, 90, 20) == 0


def test_max_discount_pct__capped_at_fifty():
    assert m.max_discount_pct(100, 10, 10) == 50
