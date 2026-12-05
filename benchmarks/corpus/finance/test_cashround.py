import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.finance.cashround"))

import pytest


def test_round_cash__rounds_up():
    assert m.round_cash(103) == 105


def test_round_cash__rounds_down():
    assert m.round_cash(101) == 100


def test_round_cash__multiple_unchanged():
    assert m.round_cash(110) == 110


def test_round_cash__halfway_goes_up():
    assert m.round_cash(105, step=10) == 110


def test_round_cash__negative_raises():
    with pytest.raises(ValueError):
        m.round_cash(-1)


def test_cash_total__rounds_once_at_the_end():
    assert m.cash_total([102, 102, 102]) == 305


def test_cash_total__empty_basket():
    assert m.cash_total([]) == 0


def test_cash_total__halfway_total_goes_up():
    assert m.cash_total([500, 505], step=10) == 1010


def test_rounding_adjustment__down():
    assert m.rounding_adjustment(1002) == -2


def test_rounding_adjustment__up():
    assert m.rounding_adjustment(1003) == 2


def test_rounding_adjustment__multiple():
    assert m.rounding_adjustment(1005) == 0


def test_change_coins__mixed():
    assert m.change_coins(185) == [100, 50, 20, 10, 5]


def test_change_coins__below_smallest_coin():
    assert m.change_coins(4) == []


def test_change_coins__custom_coins():
    assert m.change_coins(90, coins=(25, 10)) == [25, 25, 25, 10]
