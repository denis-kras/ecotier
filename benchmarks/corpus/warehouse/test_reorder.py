import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.warehouse.reorder"))

import pytest


def test_reorder_point__with_safety():
    assert m.reorder_point(12, 5, 20) == 80


def test_reorder_point__rounds_lead_demand_up():
    assert m.reorder_point(2.5, 3) == 8


def test_reorder_point__default_safety_zero():
    assert m.reorder_point(10, 4) == 40


def test_reorder_point__negative_raises():
    with pytest.raises(ValueError):
        m.reorder_point(-1, 4)


def test_needs_reorder__below_point():
    assert m.needs_reorder(30, 10, 50) is True


def test_needs_reorder__equal_to_point():
    assert m.needs_reorder(40, 10, 50) is True


def test_needs_reorder__above_point():
    assert m.needs_reorder(60, 20, 50) is False


def test_needs_reorder__on_order_counts():
    assert m.needs_reorder(10, 45, 50) is False


def test_order_quantity__rounds_up_to_cases():
    assert m.order_quantity(35, 100, 12) == 72


def test_order_quantity__exact_cases():
    assert m.order_quantity(40, 100, 20) == 60


def test_order_quantity__already_at_target():
    assert m.order_quantity(100, 100, 6) == 0


def test_order_quantity__bad_case_size_raises():
    with pytest.raises(ValueError):
        m.order_quantity(0, 10, 0)


def test_days_of_cover__rounds_down():
    assert m.days_of_cover(50, 12) == 4


def test_days_of_cover__exact():
    assert m.days_of_cover(60, 12) == 5


def test_days_of_cover__no_demand_is_none():
    assert m.days_of_cover(10, 0) is None
