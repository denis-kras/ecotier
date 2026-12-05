import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.units.thermo"))

import pytest


def test_celsius_to_fahrenheit__boiling():
    assert m.celsius_to_fahrenheit(100) == 212.0


def test_celsius_to_fahrenheit__default_one_decimal():
    assert m.celsius_to_fahrenheit(36.6) == 97.9


def test_celsius_to_fahrenheit__custom_digits():
    assert m.celsius_to_fahrenheit(36.6, digits=2) == 97.88


def test_celsius_to_fahrenheit__negative_digits_raise():
    with pytest.raises(ValueError):
        m.celsius_to_fahrenheit(10, digits=-1)


def test_kelvin_from_celsius__room():
    assert m.kelvin_from_celsius(25) == 298.15


def test_kelvin_from_celsius__absolute_zero_allowed():
    assert m.kelvin_from_celsius(-273.15) == 0.0


def test_kelvin_from_celsius__below_zero_kelvin_raises():
    with pytest.raises(ValueError):
        m.kelvin_from_celsius(-273.16)


def test_wind_chill_c__cold_and_windy():
    assert m.wind_chill_c(-10, 30) == -19.5


def test_wind_chill_c__warm_day_unchanged():
    assert m.wind_chill_c(15, 20) == 15.0


def test_wind_chill_c__ten_degrees_is_included():
    assert m.wind_chill_c(10, 30) < 10


def test_wind_chill_c__calm_air_unchanged():
    assert m.wind_chill_c(-5, 4.8) == -5.0


def test_wind_chill_c__negative_wind_raises():
    with pytest.raises(ValueError):
        m.wind_chill_c(0, -1)


def test_temperature_band__freezing():
    assert m.temperature_band(-0.1) == "freezing"


def test_temperature_band__lower_edges_belong_to_band():
    assert [m.temperature_band(t) for t in (0, 10, 20, 30)] == ["cold", "mild", "warm", "hot"]


def test_temperature_band__top_of_each_band():
    assert [m.temperature_band(t) for t in (9.9, 19.9, 29.9)] == ["cold", "mild", "warm"]


def test_temperature_band__impossible_raises():
    with pytest.raises(ValueError):
        m.temperature_band(-300)
