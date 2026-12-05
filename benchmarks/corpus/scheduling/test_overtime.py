import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scheduling.overtime"))

import pytest


def test_split_week__with_overtime():
    assert m.split_week(2700) == (2400, 300)


def test_split_week__exactly_at_limit():
    assert m.split_week(2400) == (2400, 0)


def test_split_week__custom_limit():
    assert m.split_week(1000, regular_limit=900) == (900, 100)


def test_split_week__negative_raises():
    with pytest.raises(ValueError):
        m.split_week(-1)


def test_daily_excess__mixed_days():
    assert m.daily_excess([540, 480, 420, 600]) == 180


def test_daily_excess__short_days_do_not_cancel():
    assert m.daily_excess([600, 300]) == 120


def test_daily_excess__custom_limit():
    assert m.daily_excess([500, 500], daily_limit=450) == 100


def test_daily_excess__empty():
    assert m.daily_excess([]) == 0


def test_overtime_pay_cents__default_multiplier():
    assert m.overtime_pay_cents(60, 2000) == 3000


def test_overtime_pay_cents__custom_multiplier():
    assert m.overtime_pay_cents(30, 1000, 200) == 1000


def test_overtime_pay_cents__rounds_down():
    assert m.overtime_pay_cents(1, 1001) == 25


def test_overtime_pay_cents__zero_minutes():
    assert m.overtime_pay_cents(0, 2000) == 0


def test_paid_overtime__no_cap():
    assert m.paid_overtime(90) == 90


def test_paid_overtime__cap_not_reached():
    assert m.paid_overtime(90, 120) == 90


def test_paid_overtime__cap_applies():
    assert m.paid_overtime(300, 120) == 120


def test_paid_overtime__cap_zero_pays_nothing():
    assert m.paid_overtime(45, 0) == 0


def test_paid_overtime__negative_raises():
    with pytest.raises(ValueError):
        m.paid_overtime(-5)
