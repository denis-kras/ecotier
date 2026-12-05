import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.taxrules.taxround"))

import pytest


def test_round_half_up__positive_half():
    assert m.round_half_up(3, 2) == 2


def test_round_half_up__below_half():
    assert m.round_half_up(4, 3) == 1


def test_round_half_up__negative_half_goes_away_from_zero():
    assert m.round_half_up(-5, 2) == -3


def test_round_half_up__negative_mirrors_positive():
    assert m.round_half_up(-7, 3) == -m.round_half_up(7, 3)


def test_round_half_up__zero_denominator_raises():
    with pytest.raises(ValueError):
        m.round_half_up(1, 0)


def test_round_half_even__half_to_even_down():
    assert m.round_half_even(5, 2) == 2


def test_round_half_even__half_to_even_up():
    assert m.round_half_even(7, 2) == 4


def test_round_half_even__not_a_half():
    assert m.round_half_even(10, 3) == 3


def test_round_half_even__negative_raises():
    with pytest.raises(ValueError):
        m.round_half_even(-1, 2)


def test_round_to_step__rounds_down():
    assert m.round_to_step(1232, 5) == 1230


def test_round_to_step__half_goes_up():
    assert m.round_to_step(1235, 10) == 1240


def test_round_to_step__already_multiple():
    assert m.round_to_step(1240, 20) == 1240


def test_round_to_step__bad_step_raises():
    with pytest.raises(ValueError):
        m.round_to_step(100, 0)


def test_distribute_tax__tie_goes_to_earlier_line():
    assert m.distribute_tax(100, [1, 1, 1]) == [34, 33, 33]


def test_distribute_tax__largest_remainder_first():
    assert m.distribute_tax(10, [1, 1, 2]) == [3, 2, 5]


def test_distribute_tax__sums_to_total():
    assert sum(m.distribute_tax(1001, [5, 3, 3, 7])) == 1001


def test_distribute_tax__zero_weights_raise():
    with pytest.raises(ValueError):
        m.distribute_tax(10, [0, 0])
