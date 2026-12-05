import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.warehouse.pallet"))

import pytest


def test_boxes_per_layer__straight_grid():
    assert m.boxes_per_layer(120, 80, 40, 30) == 8


def test_boxes_per_layer__turned_is_better():
    assert m.boxes_per_layer(120, 100, 50, 30) == 8


def test_boxes_per_layer__box_too_big():
    assert m.boxes_per_layer(120, 80, 130, 90) == 0


def test_boxes_per_layer__no_overhang():
    assert m.boxes_per_layer(100, 100, 60, 60) == 1


def test_layers_that_fit__explicit_zero_base():
    assert m.layers_that_fit(120, 20, 0) == 6


def test_layers_that_fit__default_base_deducted():
    assert m.layers_that_fit(170, 20) == 7


def test_layers_that_fit__custom_base():
    assert m.layers_that_fit(150, 25, 25) == 5


def test_layers_that_fit__none_fit():
    assert m.layers_that_fit(10, 20, 0) == 0


def test_layers_that_fit__bad_height_raises():
    with pytest.raises(ValueError):
        m.layers_that_fit(100, 0)


def test_pallet_weight__default_pallet():
    assert m.pallet_weight(5, 8, 12.5) == 520.0


def test_pallet_weight__custom_pallet():
    assert m.pallet_weight(0, 8, 12.5, 18.5) == 18.5


def test_pallet_weight__rounds_to_one_decimal():
    assert m.pallet_weight(1, 3, 0.333) == 21.0


def test_pallets_needed__partial_last():
    assert m.pallets_needed(100, 40) == 3


def test_pallets_needed__exact():
    assert m.pallets_needed(80, 40) == 2


def test_pallets_needed__zero_boxes():
    assert m.pallets_needed(0, 40) == 0


def test_pallets_needed__bad_capacity_raises():
    with pytest.raises(ValueError):
        m.pallets_needed(10, 0)
