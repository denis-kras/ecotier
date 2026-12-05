import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.billing.proration"))

import pytest


def test_prorate_start__mid_month():
    assert m.prorate_start(3000, 16, 30) == 1500


def test_prorate_start__first_day_is_full_month():
    assert m.prorate_start(3000, 1, 30) == 3000


def test_prorate_start__thirty_one_day_month():
    assert m.prorate_start(3100, 16, 31) == 1600


def test_prorate_start__last_day_is_one_day():
    assert m.prorate_start(2800, 28, 28) == 100


def test_prorate_start__bad_day_raises():
    with pytest.raises(ValueError):
        m.prorate_start(3000, 31, 30)


def test_upgrade_charge__upgrade():
    assert m.upgrade_charge(1000, 2000, 15, 30) == 500


def test_upgrade_charge__downgrade_is_credit():
    assert m.upgrade_charge(2000, 1000, 15, 30) == -500


def test_upgrade_charge__half_cent_rounds_up():
    assert m.upgrade_charge(0, 1, 15, 30) == 1


def test_refund_unused__most_unused():
    assert m.refund_unused(36500, 365, 100) == 26500


def test_refund_unused__fully_used():
    assert m.refund_unused(1200, 30, 30) == 0


def test_refund_unused__rounds_down():
    assert m.refund_unused(100, 3, 1) == 66


def test_refund_unused__used_beyond_term_raises():
    with pytest.raises(ValueError):
        m.refund_unused(100, 30, 31)


def test_hourly_charge__full_hour():
    assert m.hourly_charge(3600, 500) == 500


def test_hourly_charge__half_hour():
    assert m.hourly_charge(1800, 500) == 250


def test_hourly_charge__rounds_up_cent():
    assert m.hourly_charge(1, 500) == 1


def test_hourly_charge__no_time():
    assert m.hourly_charge(0, 500) == 0
