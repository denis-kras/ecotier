import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.units.mileage"))

import pytest


def test_mpg_us_to_l_per_100km__thirty_mpg():
    assert m.mpg_us_to_l_per_100km(30) == 7.8


def test_mpg_us_to_l_per_100km__round_trip_value():
    assert m.mpg_us_to_l_per_100km(23.5215) == 10.0


def test_mpg_us_to_l_per_100km__zero_raises():
    with pytest.raises(ValueError):
        m.mpg_us_to_l_per_100km(0)


def test_l_per_100km_to_mpg_imperial__eight_litres():
    assert m.l_per_100km_to_mpg_imperial(8) == 35.3


def test_l_per_100km_to_mpg_imperial__ten_litres():
    assert m.l_per_100km_to_mpg_imperial(10) == 28.2


def test_l_per_100km_to_mpg_imperial__negative_raises():
    with pytest.raises(ValueError):
        m.l_per_100km_to_mpg_imperial(-3)


def test_trip_fuel_cost_cents__exact_cents():
    assert m.trip_fuel_cost_cents(100, 8, 150) == 1200


def test_trip_fuel_cost_cents__fraction_rounds_up():
    assert m.trip_fuel_cost_cents(10, 7.5, 155) == 117


def test_trip_fuel_cost_cents__tiny_fraction_still_a_cent():
    assert m.trip_fuel_cost_cents(1, 5, 21) == 2


def test_trip_fuel_cost_cents__zero_distance():
    assert m.trip_fuel_cost_cents(0, 8, 150) == 0


def test_trip_fuel_cost_cents__negative_raises():
    with pytest.raises(ValueError):
        m.trip_fuel_cost_cents(10, -1, 150)


def test_range_remaining_km__full_tank():
    assert m.range_remaining_km(40, 5, 7) == 500


def test_range_remaining_km__rounds_down():
    assert m.range_remaining_km(10, 0, 6) == 166


def test_range_remaining_km__below_reserve_is_zero():
    assert m.range_remaining_km(3, 5, 7) == 0


def test_range_remaining_km__zero_consumption_raises():
    with pytest.raises(ValueError):
        m.range_remaining_km(10, 1, 0)
