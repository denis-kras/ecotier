import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.finance.loanplan"))

import pytest


def test_monthly_payment__zero_rate():
    assert m.monthly_payment(120000, 0, 12) == 10000


def test_monthly_payment__with_interest():
    assert m.monthly_payment(100000, 12, 12) == 8885


def test_monthly_payment__zero_rate_rounds_half_up():
    assert m.monthly_payment(1001, 0, 2) == 501


def test_monthly_payment__bad_months_raises():
    with pytest.raises(ValueError):
        m.monthly_payment(1000, 5, 0)


def test_first_month_interest__exact_cents():
    assert m.first_month_interest(100000, 6) == 500


def test_first_month_interest__tiny_fraction_rounds_up():
    assert m.first_month_interest(100001, 6) == 501


def test_first_month_interest__fraction_below_half_rounds_up():
    assert m.first_month_interest(1000, 0.3) == 1


def test_first_month_interest__zero_rate():
    assert m.first_month_interest(50000, 0) == 0


def test_balance_after__no_payments():
    assert m.balance_after(120000, 0, 12, 0) == 120000


def test_balance_after__halfway_no_interest():
    assert m.balance_after(120000, 0, 12, 6) == 60000


def test_balance_after__final_payment_clears():
    assert m.balance_after(100000, 12, 12, 12) == 0


def test_balance_after__one_payment_with_interest():
    assert m.balance_after(100000, 12, 12, 1) == 100000 + 1000 - 8885


def test_balance_after__too_many_payments_raises():
    with pytest.raises(ValueError):
        m.balance_after(1000, 0, 4, 5)


def test_payoff_months__exact_division():
    assert m.payoff_months(100000, 0, 30000) == 4


def test_payoff_months__zero_balance():
    assert m.payoff_months(0, 5, 100) == 0


def test_payoff_months__with_interest():
    assert m.payoff_months(100000, 12, 50000) == 3


def test_payoff_months__payment_too_small_raises():
    with pytest.raises(ValueError):
        m.payoff_months(100000, 12, 1000)
