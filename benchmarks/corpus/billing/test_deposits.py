import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.billing.deposits"))

import pytest


def test_deposit_due__quarter():
    assert m.deposit_due(100000, 25) == 25000


def test_deposit_due__rounds_up():
    assert m.deposit_due(1001, 50) == 501


def test_deposit_due__minimum_applies():
    assert m.deposit_due(10000, 10, 2500) == 2500


def test_deposit_due__never_above_total():
    assert m.deposit_due(3000, 10, 5000) == 3000


def test_deposit_balance__remainder():
    assert m.deposit_balance(50000, 12500) == 37500


def test_deposit_balance__fully_paid():
    assert m.deposit_balance(800, 800) == 0


def test_deposit_balance__too_large_raises():
    with pytest.raises(ValueError):
        m.deposit_balance(800, 801)


def test_deposit_refund__full_far_ahead():
    assert m.deposit_refund(20000, 45) == 20000


def test_deposit_refund__thirty_days_is_full():
    assert m.deposit_refund(20000, 30) == 20000


def test_deposit_refund__half_in_middle_band():
    assert m.deposit_refund(20000, 20) == 10000


def test_deposit_refund__fourteen_days_is_half():
    assert m.deposit_refund(20001, 14) == 10000


def test_deposit_refund__late_cancellation():
    assert m.deposit_refund(20000, 3) == 0


def test_deposit_schedule__even():
    assert m.deposit_schedule(1000, 400, 3) == [400, 200, 200, 200]


def test_deposit_schedule__leftover_on_last():
    assert m.deposit_schedule(1000, 0, 3) == [0, 333, 333, 334]


def test_deposit_schedule__sums_to_total():
    assert sum(m.deposit_schedule(9999, 1234, 7)) == 9999


def test_deposit_schedule__no_instalments_raises():
    with pytest.raises(ValueError):
        m.deposit_schedule(1000, 100, 0)
