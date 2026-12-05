import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.units.pressure"))

import pytest


def test_psi_to_kpa__ten_psi():
    assert m.psi_to_kpa(10) == 68.95


def test_psi_to_kpa__more_digits():
    assert m.psi_to_kpa(1, digits=4) == 6.8948


def test_psi_to_kpa__zero_digits():
    assert m.psi_to_kpa(100, digits=0) == 689.0


def test_psi_to_kpa__negative_raises():
    with pytest.raises(ValueError):
        m.psi_to_kpa(-1)


def test_bar_to_atm__one_atmosphere():
    assert m.bar_to_atm(1.01325) == 1.0


def test_bar_to_atm__two_bar():
    assert m.bar_to_atm(2) == 1.9738


def test_bar_to_atm__negative_raises():
    with pytest.raises(ValueError):
        m.bar_to_atm(-0.5)


def test_altitude_pressure_hpa__one_km():
    assert m.altitude_pressure_hpa(1000) == 898.7


def test_altitude_pressure_hpa__top_is_included():
    assert 225 < m.altitude_pressure_hpa(11000) < 227


def test_altitude_pressure_hpa__above_limit_raises():
    with pytest.raises(ValueError):
        m.altitude_pressure_hpa(11001)


def test_altitude_pressure_hpa__below_sea_level_raises():
    with pytest.raises(ValueError):
        m.altitude_pressure_hpa(-1)


def test_tire_status__low():
    assert m.tire_status(29.9, 32) == "low"


def test_tire_status__limits_are_ok():
    assert (m.tire_status(30, 32), m.tire_status(34, 32)) == ("ok", "ok")


def test_tire_status__high_and_custom_tolerance():
    assert (m.tire_status(34.1, 32), m.tire_status(34.1, 32, tolerance=3)) == ("high", "ok")


def test_tire_status__negative_tolerance_raises():
    with pytest.raises(ValueError):
        m.tire_status(30, 32, tolerance=-1)
