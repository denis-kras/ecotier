import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.statskit.reporting"))

import pytest


def test_round_half_up__half_goes_up():
    assert m.round_half_up(2.5) == 3.0


def test_round_half_up__negative_half_goes_away_from_zero():
    assert m.round_half_up(-1.005, 2) == -1.01


def test_round_half_up__binary_float_case():
    assert m.round_half_up(2.675, 2) == 2.68


def test_round_half_up__negative_places():
    assert m.round_half_up(1250, -2) == 1300.0


def test_percent_text__default_one_decimal():
    assert m.percent_text(1, 8) == "12.5%"


def test_percent_text__zero_places():
    assert m.percent_text(2, 3, 0) == "67%"


def test_percent_text__above_hundred():
    assert m.percent_text(3, 2) == "150.0%"


def test_percent_text__zero_whole_raises():
    with pytest.raises(ValueError):
        m.percent_text(1, 0)


def test_compact_number__thousands():
    assert m.compact_number(1500) == "1.5K"


def test_compact_number__negative_millions():
    assert m.compact_number(-2500000) == "-2.5M"


def test_compact_number__small_in_full():
    assert m.compact_number(999) == "999"


def test_compact_number__billions():
    assert m.compact_number(2000000000) == "2B"


def test_compact_number__whole_thousand_drops_decimal():
    assert m.compact_number(3000) == "3K"


def test_significant_figures__large():
    assert m.significant_figures(123456, 2) == 120000.0


def test_significant_figures__fraction():
    assert m.significant_figures(3.14159, 3) == 3.14


def test_significant_figures__zero():
    assert m.significant_figures(0, 3) == 0.0


def test_significant_figures__bad_digits_raises():
    with pytest.raises(ValueError):
        m.significant_figures(5, 0)
