import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scoring.darts_checkout"))

import pytest


def test_dart_value__double():
    assert m.dart_value("double", 16) == 32


def test_dart_value__outer_bull_ignores_number():
    assert m.dart_value("outer_bull", 7) == 25


def test_dart_value__miss():
    assert m.dart_value("miss") == 0


def test_dart_value__bad_ring_raises():
    with pytest.raises(ValueError):
        m.dart_value("quad", 5)


def test_dart_value__bad_number_raises():
    with pytest.raises(ValueError):
        m.dart_value("single", 21)


def test_is_bust__over():
    assert m.is_bust(32, 33) is True


def test_is_bust__exact_finish_is_not_bust():
    assert m.is_bust(32, 32) is False


def test_is_bust__leaves_one():
    assert m.is_bust(32, 31) is True


def test_is_bust__leaves_one_without_double_out():
    assert m.is_bust(32, 31, double_out=False) is False


def test_checkout_possible__top_score():
    assert m.checkout_possible(170) is True


def test_checkout_possible__above_top():
    assert m.checkout_possible(171) is False


def test_checkout_possible__bogey_number():
    assert m.checkout_possible(159) is False


def test_checkout_possible__lowest():
    assert m.checkout_possible(2) is True


def test_checkout_possible__one_and_zero():
    assert m.checkout_possible(1) is False


def test_visit_average__rounds_to_one_decimal():
    assert m.visit_average(100, 9) == 33.3


def test_visit_average__zero_points():
    assert m.visit_average(0, 12) == 0.0


def test_visit_average__no_darts_raises():
    with pytest.raises(ValueError):
        m.visit_average(10, 0)
