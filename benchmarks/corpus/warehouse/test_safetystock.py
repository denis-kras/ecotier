import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.warehouse.safetystock"))

import pytest


def test_service_z__table_value():
    assert m.service_z(0.99) == 2.33


def test_service_z__between_levels_uses_higher():
    assert m.service_z(0.93) == 1.65


def test_service_z__low_level():
    assert m.service_z(0.5) == 1.28


def test_service_z__above_range_raises():
    with pytest.raises(ValueError):
        m.service_z(0.995)


def test_demand_std__known_series():
    assert m.demand_std([2, 4, 4, 4, 5, 5, 7, 9]) == 2.14


def test_demand_std__two_samples():
    assert m.demand_std([10, 14]) == 2.83


def test_demand_std__constant_series():
    assert m.demand_std([6, 6, 6, 6]) == 0.0


def test_demand_std__single_sample():
    assert m.demand_std([8]) == 0.0


def test_demand_std__empty():
    assert m.demand_std([]) == 0.0


def test_safety_stock__exact():
    assert m.safety_stock(2.0, 10, 4) == 40


def test_safety_stock__rounds_up():
    assert m.safety_stock(1.28, 5, 9) == 20


def test_safety_stock__zero_lead():
    assert m.safety_stock(1.65, 10, 0) == 0


def test_safety_stock__negative_raises():
    with pytest.raises(ValueError):
        m.safety_stock(-1, 5, 4)


def test_stockout_risk__ten_percent():
    assert m.stockout_risk(0.9) == 10.0


def test_stockout_risk__one_decimal():
    assert m.stockout_risk(0.975) == 2.5


def test_stockout_risk__full_service():
    assert m.stockout_risk(1) == 0.0


def test_stockout_risk__out_of_range_raises():
    with pytest.raises(ValueError):
        m.stockout_risk(1.2)
