import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.billing.usage"))

import pytest


def test_billable_gb__none():
    assert m.billable_gb(0) == 0


def test_billable_gb__exactly_one():
    assert m.billable_gb(1000000000) == 1


def test_billable_gb__started_gigabyte_billed():
    assert m.billable_gb(1000000001) == 2


def test_billable_gb__decimal_gigabytes():
    assert m.billable_gb(3000000000) == 3


def test_billable_gb__negative_raises():
    with pytest.raises(ValueError):
        m.billable_gb(-1)


def test_overage_charge__above_allowance():
    assert m.overage_charge(1300, 1000, 5) == 1500


def test_overage_charge__under_allowance():
    assert m.overage_charge(900, 1000, 5) == 0


def test_overage_charge__exact_allowance():
    assert m.overage_charge(1000, 1000, 5) == 0


def test_billable_seconds__rounds_up():
    assert m.billable_seconds(61) == 120


def test_billable_seconds__zero():
    assert m.billable_seconds(0) == 0


def test_billable_seconds__custom_increment():
    assert m.billable_seconds(7, increment=15) == 15


def test_commit_shortfall__below_commit():
    assert m.commit_shortfall(7000, 10000) == 3000


def test_commit_shortfall__equal():
    assert m.commit_shortfall(10000, 10000) == 0


def test_commit_shortfall__above_commit():
    assert m.commit_shortfall(15000, 10000) == 0
