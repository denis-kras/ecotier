import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.finance.invoice"))

import pytest


def test_invoice_total__whole_cents():
    assert m.invoice_total([1000, 2000], 10) == 3300


def test_invoice_total__empty_invoice():
    assert m.invoice_total([], 20) == 0


def test_invoice_total__tax_rounded_once_on_subtotal():
    assert m.invoice_total([105, 105, 105], 10) == 347


def test_invoice_total__zero_tax():
    assert m.invoice_total([199, 250], 0) == 449


def test_invoice_total__negative_rate_raises():
    with pytest.raises(ValueError):
        m.invoice_total([100], -1)


def test_early_pay_discount__inside_window():
    assert m.early_pay_discount(50000, 5, 2, 10) == 1000


def test_early_pay_discount__last_day_still_counts():
    assert m.early_pay_discount(50000, 10, 2, 10) == 1000


def test_early_pay_discount__after_window():
    assert m.early_pay_discount(50000, 25, 2, 10) == 0


def test_early_pay_discount__halfway_rounds_up():
    assert m.early_pay_discount(250, 1, 1, 10) == 3


def test_late_fee__half_a_month():
    assert m.late_fee(100000, 15, 2) == 1000


def test_late_fee__not_late():
    assert m.late_fee(100000, -3, 2) == 0


def test_late_fee__rounds_to_cent():
    assert m.late_fee(10000, 1, 2) == 7


def test_age_bucket__current():
    assert m.age_bucket(-4) == "current"


def test_age_bucket__upper_ends_belong_to_bucket():
    assert (m.age_bucket(30), m.age_bucket(60), m.age_bucket(90)) == ("1-30", "31-60", "61-90")


def test_age_bucket__just_above_each_end():
    assert (m.age_bucket(1), m.age_bucket(31), m.age_bucket(91)) == ("1-30", "31-60", "90+")
