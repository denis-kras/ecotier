import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.warehouse.abcclass"))

import pytest


def test_usage_value__product():
    assert m.usage_value(1200, 350) == 420000


def test_usage_value__unused_item():
    assert m.usage_value(0, 999) == 0


def test_usage_value__negative_raises():
    with pytest.raises(ValueError):
        m.usage_value(-1, 5)


def test_classify_by_share__three_items():
    assert m.classify_by_share({"x": 50, "y": 35, "z": 15}) == {"x": "A", "y": "B", "z": "C"}


def test_classify_by_share__single_item_is_a():
    assert m.classify_by_share({"only": 100}) == {"only": "A"}


def test_classify_by_share__dominant_item_is_a():
    assert m.classify_by_share({"big": 90, "s1": 6, "s2": 4}) == {"big": "A", "s1": "C", "s2": "C"}


def test_classify_by_share__all_three_classes():
    values = {"a": 60, "b": 25, "c": 10, "d": 5}
    assert m.classify_by_share(values) == {"a": "A", "b": "B", "c": "B", "d": "C"}


def test_classify_by_share__zero_total_is_c():
    assert m.classify_by_share({"a": 0, "b": 0}) == {"a": "C", "b": "C"}


def test_classify_by_share__empty():
    assert m.classify_by_share({}) == {}


def test_turnover_ratio__whole():
    assert m.turnover_ratio(900000, 300000) == 3.0


def test_turnover_ratio__rounds_to_two_decimals():
    assert m.turnover_ratio(100000, 300000) == 0.33


def test_turnover_ratio__no_sales():
    assert m.turnover_ratio(0, 500) == 0.0


def test_turnover_ratio__zero_inventory_raises():
    with pytest.raises(ValueError):
        m.turnover_ratio(100, 0)


def test_slow_movers__limit_is_included():
    assert m.slow_movers({"a": 30}, 30) == ["a"]


def test_slow_movers__default_limit_and_order():
    assert m.slow_movers({"b": 120, "a": 95, "c": 10}) == ["a", "b"]


def test_slow_movers__just_below_default():
    assert m.slow_movers({"a": 89}) == []
