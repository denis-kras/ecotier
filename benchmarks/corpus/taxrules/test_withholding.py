import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.taxrules.withholding"))

import pytest


def test_withholding_amount__no_threshold():
    assert m.withholding_amount(20000, 2000) == 4000


def test_withholding_amount__at_threshold_is_free():
    assert m.withholding_amount(1000, 1500, 1000) == 0


def test_withholding_amount__above_threshold_taxes_whole_payment():
    assert m.withholding_amount(10000, 1500, 1000) == 1500


def test_withholding_amount__rounds_down():
    assert m.withholding_amount(99, 1500) == 14


def test_withholding_amount__bad_rate_raises():
    with pytest.raises(ValueError):
        m.withholding_amount(100, 10001)


def test_net_payment__plain():
    assert m.net_payment(20000, 2000) == 16000


def test_net_payment__below_threshold_paid_in_full():
    assert m.net_payment(1000, 5000, 1000) == 1000


def test_net_payment__zero_rate():
    assert m.net_payment(777, 0) == 777


def test_gross_up__exact():
    assert m.gross_up(9000, 1000) == 10000


def test_gross_up__rounds_up():
    assert m.gross_up(100, 3333) == 150


def test_gross_up__full_rate_raises():
    with pytest.raises(ValueError):
        m.gross_up(100, 10000)


def test_treaty_rate_bp__lower_treaty_wins():
    assert m.treaty_rate_bp(3000, 500) == 500


def test_treaty_rate_bp__higher_treaty_ignored():
    assert m.treaty_rate_bp(1000, 2000) == 1000


def test_treaty_rate_bp__equal_rates():
    assert m.treaty_rate_bp(1500, 1500) == 1500
