import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.units.kitchen"))

import pytest


def test_cups_to_ml__explicit_us():
    assert m.cups_to_ml(1, system="us") == 237


def test_cups_to_ml__default_is_us():
    assert m.cups_to_ml(2) == 473


def test_cups_to_ml__metric_and_imperial():
    assert (m.cups_to_ml(2, "metric"), m.cups_to_ml(1, "imperial")) == (500, 284)


def test_cups_to_ml__unknown_system_raises():
    with pytest.raises(ValueError):
        m.cups_to_ml(1, "japanese")


def test_scale_recipe_amount__scale_up():
    assert m.scale_recipe_amount(200, 4, 6) == 300.0


def test_scale_recipe_amount__rounds_to_two_decimals():
    assert m.scale_recipe_amount(1, 3, 1) == 0.33


def test_scale_recipe_amount__zero_servings_raises():
    with pytest.raises(ValueError):
        m.scale_recipe_amount(5, 0, 2)


def test_oven_gas_mark__exact_start():
    assert m.oven_gas_mark(180) == 4


def test_oven_gas_mark__between_marks():
    assert m.oven_gas_mark(175) == 3


def test_oven_gas_mark__below_and_above_range():
    assert (m.oven_gas_mark(139), m.oven_gas_mark(300)) == (0, 9)


def test_oven_gas_mark__negative_raises():
    with pytest.raises(ValueError):
        m.oven_gas_mark(-1)


def test_round_to_quarter__nearest():
    assert m.round_to_quarter(0.4) == 0.5


def test_round_to_quarter__halfway_goes_up():
    assert m.round_to_quarter(0.125) == 0.25


def test_round_to_quarter__down_below_half():
    assert m.round_to_quarter(1.1) == 1.0


def test_round_to_quarter__negative_raises():
    with pytest.raises(ValueError):
        m.round_to_quarter(-0.1)
