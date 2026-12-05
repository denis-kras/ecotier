import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.finance.billsplit"))

import pytest


def test_tip_amount__fifteen_percent():
    assert m.tip_amount(4000, 15) == 600


def test_tip_amount__halfway_rounds_up():
    assert m.tip_amount(1010, 15) == 152


def test_tip_amount__fractional_rate():
    assert m.tip_amount(2000, 12.5) == 250


def test_tip_amount__negative_bill_raises():
    with pytest.raises(ValueError):
        m.tip_amount(-1, 15)


def test_split_evenly__exact():
    assert m.split_evenly(900, 3) == [300, 300, 300]


def test_split_evenly__leftover_goes_to_first_people():
    assert m.split_evenly(1001, 3) == [334, 334, 333]


def test_split_evenly__single_leftover_cent():
    assert m.split_evenly(1001, 2) == [501, 500]


def test_split_evenly__sum_is_preserved():
    assert sum(m.split_evenly(9999, 7)) == 9999


def test_split_evenly__zero_people_raises():
    with pytest.raises(ValueError):
        m.split_evenly(100, 0)


def test_split_by_weights__proportional():
    assert m.split_by_weights(1000, [1, 1, 2]) == [250, 250, 500]


def test_split_by_weights__tie_goes_to_first():
    assert m.split_by_weights(100, [1, 1, 1]) == [34, 33, 33]


def test_split_by_weights__zero_weight_gets_nothing():
    assert m.split_by_weights(101, [0, 1, 1]) == [0, 51, 50]


def test_split_by_weights__all_zero_raises():
    with pytest.raises(ValueError):
        m.split_by_weights(100, [0, 0])


def test_tip_total_rounded_up__rounds_up_to_dollar():
    assert m.tip_total_rounded_up(4000, 15) == 4600


def test_tip_total_rounded_up__already_a_multiple():
    assert m.tip_total_rounded_up(4000, 10) == 4400


def test_tip_total_rounded_up__custom_step():
    assert m.tip_total_rounded_up(1000, 10, step_cents=500) == 1500
