import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.sample.parking"))

import pytest


def test_billable_hours__zero_minutes():
    assert m.billable_hours(0) == 0


def test_billable_hours__exactly_grace():
    assert m.billable_hours(15) == 0


def test_billable_hours__just_over_grace():
    assert m.billable_hours(16) == 1


def test_billable_hours__exact_hours():
    assert m.billable_hours(120) == 2


def test_billable_hours__custom_grace_boundary():
    assert m.billable_hours(30, grace_minutes=30) == 0


def test_billable_hours__negative_raises():
    with pytest.raises(ValueError):
        m.billable_hours(-1)


def test_apply_daily_cap__below_cap():
    assert m.apply_daily_cap(900, 1500) == 900


def test_apply_daily_cap__above_cap():
    assert m.apply_daily_cap(4000, 1500) == 1500


def test_apply_daily_cap__zero_cap_means_no_cap():
    assert m.apply_daily_cap(5000, 0) == 5000


def test_night_surcharge__late_evening():
    assert m.night_surcharge(22, 1000) == 250


def test_night_surcharge__early_morning():
    assert m.night_surcharge(5, 1000) == 250


def test_night_surcharge__daytime_edge():
    assert m.night_surcharge(6, 1000) == 0


def test_night_surcharge__rounds_half_up():
    assert m.night_surcharge(0, 10) == 3


def test_night_surcharge__bad_hour_raises():
    with pytest.raises(ValueError):
        m.night_surcharge(24, 1000)


def test_format_fee__whole_units():
    assert m.format_fee(1500) == "EUR 15.00"


def test_format_fee__zero():
    assert m.format_fee(0) == "EUR 0.00"


def test_format_fee__no_thousands_separator():
    assert m.format_fee(123456) == "EUR 1234.56"


def test_format_fee__negative_raises():
    with pytest.raises(ValueError):
        m.format_fee(-5)
