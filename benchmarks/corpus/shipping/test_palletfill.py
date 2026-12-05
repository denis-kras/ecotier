import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.shipping.palletfill"))

import pytest


def test_boxes_per_layer__turning_helps():
    assert m.boxes_per_layer(120, 80, 40, 30) == 8


def test_boxes_per_layer__square_boxes():
    assert m.boxes_per_layer(120, 80, 50, 50) == 2


def test_boxes_per_layer__box_too_big():
    assert m.boxes_per_layer(120, 80, 130, 100) == 0


def test_boxes_per_layer__zero_dimension_raises():
    with pytest.raises(ValueError):
        m.boxes_per_layer(120, 80, 0, 30)


def test_layers_allowed__default_limit():
    assert m.layers_allowed(30) == 4


def test_layers_allowed__exact_fit_allowed():
    assert m.layers_allowed(45, 150) == 3


def test_layers_allowed__custom_limit():
    assert m.layers_allowed(40, 100) == 2


def test_layers_allowed__nothing_fits():
    assert m.layers_allowed(200) == 0 and m.layers_allowed(10, 10) == 0


def test_pallet_load_units__space_limits():
    assert m.pallet_load_units(12, 5, 1000, 10) == 60


def test_pallet_load_units__weight_limits():
    assert m.pallet_load_units(12, 5, 300, 10) == 30


def test_pallet_load_units__weight_exact_limit():
    assert m.pallet_load_units(10, 10, 250, 25) == 10


def test_pallet_load_units__heavy_box_partial():
    assert m.pallet_load_units(10, 10, 100, 30) == 3


def test_pallet_load_units__bad_box_weight_raises():
    with pytest.raises(ValueError):
        m.pallet_load_units(1, 1, 100, 0)


def test_fill_percent__simple():
    assert m.fill_percent(45, 60) == 75.0


def test_fill_percent__rounds_to_one_decimal():
    assert m.fill_percent(1, 3) == 33.3 and m.fill_percent(2, 3) == 66.7


def test_fill_percent__half_rounds_up():
    assert m.fill_percent(1, 16) == 6.3


def test_fill_percent__empty_and_full():
    assert m.fill_percent(0, 10) == 0.0 and m.fill_percent(10, 10) == 100.0


def test_fill_percent__overfull_raises():
    with pytest.raises(ValueError):
        m.fill_percent(11, 10)
