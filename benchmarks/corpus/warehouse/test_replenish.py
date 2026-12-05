import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.warehouse.replenish"))

import pytest


def test_economic_order_qty__perfect_square():
    assert m.economic_order_qty(1000, 8, 10) == 40


def test_economic_order_qty__rounds_to_nearest():
    assert m.economic_order_qty(800, 100, 5) == 179


def test_economic_order_qty__rounds_down_below_half():
    assert m.economic_order_qty(1000, 50, 4) == 158


def test_economic_order_qty__nonpositive_raises():
    with pytest.raises(ValueError):
        m.economic_order_qty(1000, 0, 4)


def test_min_max_order__below_min():
    assert m.min_max_order(8, 10, 40) == 32


def test_min_max_order__at_min_no_order():
    assert m.min_max_order(10, 10, 40) == 0


def test_min_max_order__above_min():
    assert m.min_max_order(25, 10, 40) == 0


def test_min_max_order__bad_levels_raise():
    with pytest.raises(ValueError):
        m.min_max_order(5, 20, 10)


def test_order_interval_days__ten_days():
    assert m.order_interval_days(36500, 1000) == 10


def test_order_interval_days__full_year():
    assert m.order_interval_days(365, 365) == 365


def test_order_interval_days__uses_365_day_year():
    assert m.order_interval_days(730, 100) == 50


def test_order_interval_days__rounds_to_nearest():
    assert m.order_interval_days(1000, 120) == 44


def test_order_interval_days__bad_demand_raises():
    with pytest.raises(ValueError):
        m.order_interval_days(0, 10)


def test_yearly_order_cost__rounds_orders_up():
    assert m.yearly_order_cost(1000, 400, 500) == 1500


def test_yearly_order_cost__exact_orders():
    assert m.yearly_order_cost(800, 400, 500) == 1000


def test_yearly_order_cost__no_demand():
    assert m.yearly_order_cost(0, 400, 500) == 0


def test_yearly_order_cost__bad_qty_raises():
    with pytest.raises(ValueError):
        m.yearly_order_cost(100, 0, 500)
