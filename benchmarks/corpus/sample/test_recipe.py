import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.sample.recipe"))

import pytest


def test_scale_quantity__doubling():
    assert m.scale_quantity(100, 2, 4) == 200.0


def test_scale_quantity__rounds_to_two_decimals():
    assert m.scale_quantity(1, 3, 1) == 0.33


def test_scale_quantity__same_servings():
    assert m.scale_quantity(7.5, 4, 4) == 7.5


def test_scale_quantity__zero_from_servings_raises():
    with pytest.raises(ValueError):
        m.scale_quantity(100, 0, 4)


def test_scale_quantity__zero_to_servings_raises():
    with pytest.raises(ValueError):
        m.scale_quantity(100, 4, 0)


def test_scale_quantity__negative_from_servings_raises():
    with pytest.raises(ValueError):
        m.scale_quantity(100, -2, 4)


def test_to_grams__kilograms():
    assert m.to_grams(2, "kg") == 2000.0


def test_to_grams__ounces():
    assert m.to_grams(4, "oz") == 113.4


def test_to_grams__upper_case_unit():
    assert m.to_grams(1, " LB ") == 453.6


def test_to_grams__unknown_unit_raises():
    with pytest.raises(ValueError):
        m.to_grams(1, "stone")


def test_round_to_quarter__rounds_down():
    assert m.round_to_quarter(1.3) == 1.25


def test_round_to_quarter__halfway_goes_up():
    assert m.round_to_quarter(0.125) == 0.25


def test_round_to_quarter__already_a_quarter():
    assert m.round_to_quarter(2.5) == 2.5


def test_round_to_quarter__negative_raises():
    with pytest.raises(ValueError):
        m.round_to_quarter(-0.5)


def test_merge_ingredients__ignores_case_and_spaces():
    assert m.merge_ingredients([("Salt", 1), (" salt", 2)]) == [("salt", 3)]


def test_merge_ingredients__sorted_by_name():
    assert m.merge_ingredients([("b", 1), ("a", 2)]) == [("a", 2), ("b", 1)]


def test_merge_ingredients__empty():
    assert m.merge_ingredients([]) == []
