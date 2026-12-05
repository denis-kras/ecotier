import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.billing.creditnotes"))

import pytest


def test_credit_note_amount__within_limit():
    assert m.credit_note_amount(10000, 2000, 3000) == 3000


def test_credit_note_amount__exactly_available():
    assert m.credit_note_amount(10000, 2000, 8000) == 8000


def test_credit_note_amount__capped_at_available():
    assert m.credit_note_amount(10000, 2000, 9000) == 8000


def test_credit_note_amount__nothing_left():
    assert m.credit_note_amount(10000, 10000, 500) == 0


def test_credit_note_amount__negative_request_raises():
    with pytest.raises(ValueError):
        m.credit_note_amount(10000, 0, -1)


def test_remaining_balance__payments_and_credits():
    assert m.remaining_balance(10000, 4000, 1000) == 5000


def test_remaining_balance__credits_default_to_zero():
    assert m.remaining_balance(10000, 4000) == 6000


def test_remaining_balance__overpaid_is_zero():
    assert m.remaining_balance(1000, 1500) == 0


def test_apply_credit_to_invoices__partial_second():
    assert m.apply_credit_to_invoices(500, [300, 400]) == [300, 200]


def test_apply_credit_to_invoices__surplus_unallocated():
    assert m.apply_credit_to_invoices(1000, [300, 400]) == [300, 400]


def test_apply_credit_to_invoices__empty_list():
    assert m.apply_credit_to_invoices(100, []) == []


def test_credit_status__none():
    assert m.credit_status(5000, 0) == "none"


def test_credit_status__partial():
    assert m.credit_status(5000, 1000) == "partial"


def test_credit_status__full_is_exact_match():
    assert m.credit_status(5000, 5000) == "full"


def test_credit_status__over():
    assert m.credit_status(5000, 5001) == "over"
