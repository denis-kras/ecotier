import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.access.quota"))

import pytest


def test_remaining_quota__plain():
    assert m.remaining_quota(500, 200) == 300


def test_remaining_quota__over_limit_floors_at_zero():
    assert m.remaining_quota(500, 900) == 0


def test_remaining_quota__unlimited_is_none():
    assert m.remaining_quota(0, 12345) is None


def test_remaining_quota__unlimited_empty_is_none():
    assert m.remaining_quota(0, 0) is None


def test_charge__within_limit():
    assert m.charge(10, 20, 100) == 30


def test_charge__lands_exactly_on_limit():
    assert m.charge(60, 40, 100) == 100


def test_charge__over_limit_raises():
    with pytest.raises(m.QuotaExceeded):
        m.charge(60, 41, 100)


def test_charge__zero_limit_accepts_everything():
    assert m.charge(10, 10**6, 0) == 10 + 10**6


def test_refund__normal():
    assert m.refund(300, 100) == 200


def test_refund__to_exactly_zero():
    assert m.refund(100, 100) == 0


def test_refund__more_than_used():
    assert m.refund(10, 500) == 0


def test_percent_used__exact():
    assert m.percent_used(250, 1000) == 25


def test_percent_used__rounds_up():
    assert m.percent_used(1, 1000) == 1


def test_percent_used__rounds_up_fraction():
    assert m.percent_used(1, 3) == 34


def test_percent_used__capped():
    assert m.percent_used(5000, 1000) == 100


def test_percent_used__unlimited_is_zero():
    assert m.percent_used(999, 0) == 0
