import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.taxrules.mileage"))

import pytest


def test_mileage_allowance__inside_first_tier():
    assert m.mileage_allowance(1000, 40, 25) == 40000


def test_mileage_allowance__exactly_default_tier():
    assert m.mileage_allowance(5000, 40, 25) == 200000


def test_mileage_allowance__beyond_default_tier():
    assert m.mileage_allowance(8000, 40, 25) == 200000 + 75000


def test_mileage_allowance__explicit_tier():
    assert m.mileage_allowance(300, 10, 5, tier_km=100) == 1000 + 1000


def test_mileage_allowance__negative_raises():
    with pytest.raises(ValueError):
        m.mileage_allowance(-1, 40, 25)


def test_miles_to_km__rounds_up():
    assert m.miles_to_km(3) == 5


def test_miles_to_km__rounds_down():
    assert m.miles_to_km(2) == 3


def test_miles_to_km__zero():
    assert m.miles_to_km(0) == 0


def test_business_use_ok__exact_threshold():
    assert m.business_use_ok(1000, 500) is True


def test_business_use_ok__just_below():
    assert m.business_use_ok(1000, 499) is False


def test_business_use_ok__custom_percent():
    assert m.business_use_ok(1000, 750, min_percent=80) is False


def test_business_use_ok__too_much_business_raises():
    with pytest.raises(ValueError):
        m.business_use_ok(100, 101)


def test_commute_deduction__short_commute():
    assert m.commute_deduction(100, 10, 20) == 40000


def test_commute_deduction__capped_distance():
    assert m.commute_deduction(1, 45, 10) == 600


def test_commute_deduction__custom_cap():
    assert m.commute_deduction(1, 45, 10, max_km=40) == 800
