import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.shipping.surcharge"))

import pytest


def test_fuel_surcharge_cents__below_threshold():
    assert m.fuel_surcharge_cents(1000, 90) == 0 and m.fuel_surcharge_cents(1000, 100) == 0


def test_fuel_surcharge_cents__full_steps_only():
    assert m.fuel_surcharge_cents(1000, 139) == 30


def test_fuel_surcharge_cents__rounds_half_up():
    assert m.fuel_surcharge_cents(250, 120) == 5 and m.fuel_surcharge_cents(150, 110) == 2


def test_fuel_surcharge_cents__cap_at_25_percent():
    assert m.fuel_surcharge_cents(1000, 400) == 250


def test_fuel_surcharge_cents__cap_is_reached_exactly():
    assert m.fuel_surcharge_cents(1000, 350) == 250


def test_fuel_surcharge_cents__negative_raises():
    with pytest.raises(ValueError):
        m.fuel_surcharge_cents(-1, 120)


def test_residential_surcharge_cents__business():
    assert m.residential_surcharge_cents(False, 5) == 0


def test_residential_surcharge_cents__home_light():
    assert m.residential_surcharge_cents(True, 30) == 400


def test_residential_surcharge_cents__home_heavy():
    assert m.residential_surcharge_cents(True, 30.5) == 500


def test_residential_surcharge_cents__negative_raises():
    with pytest.raises(ValueError):
        m.residential_surcharge_cents(True, -1)


def test_peak_season_cents__first_and_last_day():
    assert m.peak_season_cents(305, 1000) == 120 and m.peak_season_cents(360, 1000) == 120


def test_peak_season_cents__outside():
    assert m.peak_season_cents(304, 1000) == 0 and m.peak_season_cents(361, 1000) == 0


def test_peak_season_cents__rounds_down():
    assert m.peak_season_cents(330, 99) == 11


def test_peak_season_cents__bad_day_raises():
    with pytest.raises(ValueError):
        m.peak_season_cents(0, 100)


def test_sum_surcharges_cents__skips_none():
    assert m.sum_surcharges_cents([None, 100, None, 50]) == 150


def test_sum_surcharges_cents__empty():
    assert m.sum_surcharges_cents([]) == 0


def test_sum_surcharges_cents__zero_entries():
    assert m.sum_surcharges_cents([0, 0, 7]) == 7


def test_sum_surcharges_cents__negative_raises():
    with pytest.raises(ValueError):
        m.sum_surcharges_cents([100, -5])
