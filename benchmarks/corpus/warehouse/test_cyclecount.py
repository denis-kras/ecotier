import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.warehouse.cyclecount"))

import pytest


def test_variance_percent__shortage():
    assert m.variance_percent(200, 190) == 5.0


def test_variance_percent__surplus_is_absolute():
    assert m.variance_percent(200, 210) == 5.0


def test_variance_percent__one_decimal():
    assert m.variance_percent(300, 299) == 0.3


def test_variance_percent__system_zero():
    assert (m.variance_percent(0, 3), m.variance_percent(0, 0)) == (100.0, 0.0)


def test_variance_percent__negative_raises():
    with pytest.raises(ValueError):
        m.variance_percent(-1, 0)


def test_needs_recount__over_tolerance():
    assert m.needs_recount(100, 90) is True


def test_needs_recount__equal_to_tolerance():
    assert m.needs_recount(100, 98) is False


def test_needs_recount__custom_tolerance():
    assert m.needs_recount(100, 94, tolerance_pct=5.0) is True


def test_needs_recount__exact_count():
    assert m.needs_recount(50, 50) is False


def test_counts_per_year__class_a():
    assert m.counts_per_year("A") == 12


def test_counts_per_year__class_b():
    assert m.counts_per_year("B") == 4


def test_counts_per_year__lowercase_c():
    assert m.counts_per_year("c") == 1


def test_counts_per_year__unknown_raises():
    with pytest.raises(ValueError):
        m.counts_per_year("D")


def test_count_interval_days__monthly():
    assert m.count_interval_days(12) == 30


def test_count_interval_days__yearly():
    assert m.count_interval_days(1) == 365


def test_count_interval_days__rounds_down():
    assert m.count_interval_days(4) == 91


def test_count_interval_days__zero_raises():
    with pytest.raises(ValueError):
        m.count_interval_days(0)
