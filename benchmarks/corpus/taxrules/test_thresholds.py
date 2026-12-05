import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.taxrules.thresholds"))

import pytest


def test_registration_required__over():
    assert m.registration_required(1000001, 1000000) is True


def test_registration_required__exactly_at_threshold():
    assert m.registration_required(1000000, 1000000) is True


def test_registration_required__just_under():
    assert m.registration_required(999999, 1000000) is False


def test_cliff_relief__full_at_lower():
    assert m.cliff_relief(100, 100, 200, 900) == 900


def test_cliff_relief__zero_at_upper():
    assert m.cliff_relief(200, 100, 200, 900) == 0


def test_cliff_relief__linear_and_rounded_down():
    assert m.cliff_relief(133, 100, 200, 1000) == 670


def test_cliff_relief__bad_range_raises():
    with pytest.raises(ValueError):
        m.cliff_relief(5, 10, 10, 100)


def test_filing_due_month__default_lag():
    assert m.filing_due_month(9) == 10


def test_filing_due_month__explicit_lag_inside_year():
    assert m.filing_due_month(4, 3) == 7


def test_filing_due_month__wraps_into_next_year():
    assert m.filing_due_month(11, 2) == 1


def test_filing_due_month__december_default_wraps():
    assert m.filing_due_month(12) == 1


def test_filing_due_month__bad_month_raises():
    with pytest.raises(ValueError):
        m.filing_due_month(13)


def test_exceeds_by_percent__below():
    assert m.exceeds_by_percent(50, 100) == 0


def test_exceeds_by_percent__exactly_equal():
    assert m.exceeds_by_percent(100, 100) == 0


def test_exceeds_by_percent__rounds_down():
    assert m.exceeds_by_percent(119, 100) == 19
    assert m.exceeds_by_percent(1999, 1000) == 99


def test_exceeds_by_percent__double():
    assert m.exceeds_by_percent(200, 100) == 100


def test_exceeds_by_percent__bad_threshold_raises():
    with pytest.raises(ValueError):
        m.exceeds_by_percent(5, 0)
