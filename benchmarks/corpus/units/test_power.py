import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.units.power"))

import pytest


def test_kcal_to_kj__hundred():
    assert m.kcal_to_kj(100) == 418.4


def test_kcal_to_kj__rounds_one_decimal():
    assert m.kcal_to_kj(2000) == 8368.0


def test_kcal_to_kj__negative_raises():
    with pytest.raises(ValueError):
        m.kcal_to_kj(-1)


def test_btu_to_kwh__ten_thousand():
    assert m.btu_to_kwh(10000) == 2.9307


def test_btu_to_kwh__zero():
    assert m.btu_to_kwh(0) == 0.0


def test_btu_to_kwh__negative_raises():
    with pytest.raises(ValueError):
        m.btu_to_kwh(-5)


def test_appliance_kwh__one_day_default():
    assert m.appliance_kwh(1500, 2) == 3.0


def test_appliance_kwh__many_days():
    assert m.appliance_kwh(60, 5, days=30) == 9.0


def test_appliance_kwh__three_decimals():
    assert m.appliance_kwh(7, 1.5) == 0.011


def test_appliance_kwh__too_many_hours_raises():
    with pytest.raises(ValueError):
        m.appliance_kwh(100, 25)


def test_tiered_bill_cents__first_tier_only():
    assert m.tiered_bill_cents(50) == 600


def test_tiered_bill_cents__top_of_first_tier():
    assert m.tiered_bill_cents(100) == 1200


def test_tiered_bill_cents__second_tier_is_marginal():
    assert m.tiered_bill_cents(150) == 1950


def test_tiered_bill_cents__third_tier_is_marginal():
    assert m.tiered_bill_cents(400) == 1200 + 3000 + 2200


def test_tiered_bill_cents__negative_raises():
    with pytest.raises(ValueError):
        m.tiered_bill_cents(-1)
