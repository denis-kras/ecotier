import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.warehouse.bincapacity"))

import pytest


def test_units_per_bin__explicit_factor():
    assert m.units_per_bin(100, 2, 0.5) == 25


def test_units_per_bin__full_factor_rounds_down():
    assert m.units_per_bin(60, 7, 1) == 8


def test_units_per_bin__default_factor():
    assert m.units_per_bin(200, 4) == 42


def test_units_per_bin__default_factor_exact():
    assert m.units_per_bin(100, 1) == 85


def test_units_per_bin__bad_volume_raises():
    with pytest.raises(ValueError):
        m.units_per_bin(0, 2)


def test_bins_needed__partial_last_bin():
    assert m.bins_needed(25, 10) == 3


def test_bins_needed__exact_fit():
    assert m.bins_needed(30, 10) == 3


def test_bins_needed__zero_quantity():
    assert m.bins_needed(0, 10) == 0


def test_bins_needed__bad_per_bin_raises():
    with pytest.raises(ValueError):
        m.bins_needed(5, 0)


def test_fits_weight__under_limit():
    assert m.fits_weight([10, 15.5, 4.5], 30) is True


def test_fits_weight__exactly_at_limit():
    assert m.fits_weight([10, 20], 30) is True


def test_fits_weight__over_limit():
    assert m.fits_weight([20, 20], 30) is False


def test_fits_weight__empty_load():
    assert m.fits_weight([], 0) is True


def test_free_percent__quarter_used():
    assert m.free_percent(200, 50) == 75


def test_free_percent__rounds_down():
    assert m.free_percent(300, 100) == 66


def test_free_percent__empty_and_full():
    assert (m.free_percent(80, 0), m.free_percent(80, 80)) == (100, 0)


def test_free_percent__overfull_raises():
    with pytest.raises(ValueError):
        m.free_percent(100, 101)
