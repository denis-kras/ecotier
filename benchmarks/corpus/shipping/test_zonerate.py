import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.shipping.zonerate"))

import pytest


def test_zone_for_distance__zero():
    assert m.zone_for_distance(0) == 1


def test_zone_for_distance__limit_is_inclusive():
    assert m.zone_for_distance(50) == 1 and m.zone_for_distance(400) == 3


def test_zone_for_distance__just_over_limit():
    assert m.zone_for_distance(150.5) == 3


def test_zone_for_distance__far():
    assert m.zone_for_distance(900) == 4 and m.zone_for_distance(901) == 5


def test_zone_for_distance__negative_raises():
    with pytest.raises(ValueError):
        m.zone_for_distance(-1)


def test_zone_rate_cents__first_kg():
    assert m.zone_rate_cents(2, 1) == 700 and m.zone_rate_cents(2, 0.2) == 700


def test_zone_rate_cents__started_kg_counts():
    assert m.zone_rate_cents(3, 2.1) == 950 + 2 * 120


def test_zone_rate_cents__top_zone():
    assert m.zone_rate_cents(5, 4) == 1800 + 3 * 260


def test_zone_rate_cents__bad_zone_raises():
    with pytest.raises(ValueError):
        m.zone_rate_cents(6, 1)


def test_zone_rate_cents__zero_weight_raises():
    with pytest.raises(ValueError):
        m.zone_rate_cents(1, 0)


def test_apply_volume_discount__no_discount():
    assert m.apply_volume_discount(10000, 99) == 10000


def test_apply_volume_discount__tier_start():
    assert m.apply_volume_discount(10000, 500) == 9000


def test_apply_volume_discount__top_tier():
    assert m.apply_volume_discount(10000, 5000) == 8500


def test_apply_volume_discount__discount_rounds_down():
    assert m.apply_volume_discount(199, 100) == 190


def test_apply_volume_discount__negative_raises():
    with pytest.raises(ValueError):
        m.apply_volume_discount(100, -1)


def test_quote_cents__default_no_discount():
    assert m.quote_cents(30, 1) == 500


def test_quote_cents__with_discount():
    assert m.quote_cents(120, 2, 100) == 741


def test_quote_cents__far_heavy():
    assert m.quote_cents(1000, 2) == 1800 + 260


def test_quote_cents__bad_weight_raises():
    with pytest.raises(ValueError):
        m.quote_cents(10, 0)
