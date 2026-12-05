import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.shipping.customs"))

import pytest


def test_duty_free_threshold_cents__known():
    assert m.duty_free_threshold_cents("US") == 80000 and m.duty_free_threshold_cents("CA") == 2000


def test_duty_free_threshold_cents__case_and_spaces():
    assert m.duty_free_threshold_cents(" gb ") == 13500


def test_duty_free_threshold_cents__unknown_is_zero():
    assert m.duty_free_threshold_cents("ZZ") == 0


def test_is_dutiable__above():
    assert m.is_dutiable(20000, "GB") is True


def test_is_dutiable__equal_is_not_dutiable():
    assert m.is_dutiable(13500, "GB") is False


def test_is_dutiable__unknown_country_any_value():
    assert m.is_dutiable(1, "ZZ") is True and m.is_dutiable(0, "ZZ") is False


def test_is_dutiable__negative_raises():
    with pytest.raises(ValueError):
        m.is_dutiable(-1, "US")


def test_duty_cents__on_whole_value():
    assert m.duty_cents(20000, "GB", 20) == 4000


def test_duty_cents__below_threshold():
    assert m.duty_cents(10000, "GB", 20) == 0


def test_duty_cents__rounds_half_up():
    assert m.duty_cents(13501, "GB", 10) == 1350 and m.duty_cents(13505, "GB", 10) == 1351


def test_duty_cents__negative_rate_raises():
    with pytest.raises(ValueError):
        m.duty_cents(20000, "GB", -1)


def test_declared_value_cents__explicit_true():
    assert m.declared_value_cents([1000, 2500], 500, True) == 4000


def test_declared_value_cents__default_includes_shipping():
    assert m.declared_value_cents([1000, 2500], 500) == 4000


def test_declared_value_cents__explicit_false():
    assert m.declared_value_cents([1000], 200, False) == 1000


def test_declared_value_cents__empty_items_default():
    assert m.declared_value_cents([], 300) == 300


def test_declared_value_cents__negative_raises():
    with pytest.raises(ValueError):
        m.declared_value_cents([100, -1], 0)
