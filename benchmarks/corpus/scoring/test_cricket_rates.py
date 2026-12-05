import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scoring.cricket_rates"))

import pytest


def test_run_rate__two_decimals():
    assert m.run_rate(10, 7) == 8.57


def test_run_rate__no_balls():
    assert m.run_rate(0, 0) == 0.0


def test_run_rate__no_runs():
    assert m.run_rate(0, 30) == 0.0


def test_run_rate__small_fraction():
    assert m.run_rate(1, 7) == 0.86


def test_overs_text__mid_over():
    assert m.overs_text(26) == "4.2"


def test_overs_text__exact_overs():
    assert m.overs_text(120) == "20.0"


def test_overs_text__one_over_less_a_ball():
    assert m.overs_text(35) == "5.5"


def test_overs_text__negative_raises():
    with pytest.raises(ValueError):
        m.overs_text(-1)


def test_required_rate__whole():
    assert m.required_rate(150, 90, 30) == 12.0


def test_required_rate__fraction():
    assert m.required_rate(100, 40, 45) == 8.0


def test_required_rate__already_won():
    assert m.required_rate(100, 100, 6) == 0.0


def test_required_rate__no_balls_raises():
    with pytest.raises(ValueError):
        m.required_rate(100, 0, 0)


def test_strike_rate__rounds_one_decimal():
    assert m.strike_rate(7, 9) == 77.8


def test_strike_rate__hundred():
    assert m.strike_rate(30, 30) == 100.0


def test_strike_rate__no_balls():
    assert m.strike_rate(0, 0) == 0.0
