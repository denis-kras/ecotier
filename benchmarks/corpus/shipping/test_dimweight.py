import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.shipping.dimweight"))

import pytest


def test_volumetric_kg__exact():
    assert m.volumetric_kg(40, 30, 20) == 4.8


def test_volumetric_kg__rounds_up():
    assert m.volumetric_kg(11, 10, 10) == 0.3


def test_volumetric_kg__rounds_up_tiny_remainder():
    assert m.volumetric_kg(21, 10, 10) == 0.5


def test_volumetric_kg__custom_divisor():
    assert m.volumetric_kg(40, 30, 20, divisor=6000) == 4.0


def test_volumetric_kg__zero_side_raises():
    with pytest.raises(ValueError):
        m.volumetric_kg(0, 10, 10)


def test_billable_kg__volumetric_wins():
    assert m.billable_kg(2.0, 4.8) == 4.8


def test_billable_kg__actual_wins():
    assert m.billable_kg(9.0, 4.8) == 9.0


def test_billable_kg__minimum_applies():
    assert m.billable_kg(0.1, 0.2) == 0.5


def test_billable_kg__negative_raises():
    with pytest.raises(ValueError):
        m.billable_kg(-1, 2)


def test_weight_band__upper_limit_inclusive():
    assert m.weight_band(1.0) == 1 and m.weight_band(10) == 10


def test_weight_band__just_over_limit():
    assert m.weight_band(1.01) == 2


def test_weight_band__top_band():
    assert m.weight_band(30) == 30


def test_weight_band__over_thirty_raises():
    with pytest.raises(ValueError):
        m.weight_band(30.5)


def test_parcel_class__standard():
    assert m.parcel_class(30, 20, 10) == "standard"


def test_parcel_class__longest_side_limit_inclusive():
    assert m.parcel_class(60, 10, 10) == "standard"
    assert m.parcel_class(61, 10, 10) == "large"


def test_parcel_class__girth_makes_large():
    assert m.parcel_class(50, 40, 30) == "large"


def test_parcel_class__oversize_by_length():
    assert m.parcel_class(121, 5, 5) == "oversize"


def test_parcel_class__bad_side_raises():
    with pytest.raises(ValueError):
        m.parcel_class(10, -1, 10)
