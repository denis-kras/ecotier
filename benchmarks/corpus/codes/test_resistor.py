import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.codes.resistor"))

import pytest


def test_color_digit__ends_of_the_scale():
    assert (m.color_digit("black"), m.color_digit("white")) == (0, 9)


def test_color_digit__case_insensitive():
    assert m.color_digit("Orange") == 3


def test_color_digit__gray_spelling():
    assert (m.color_digit("gray"), m.color_digit("grey")) == (8, 8)


def test_color_digit__gold_and_unknown_raise():
    for bad in ("gold", "pink", ""):
        with pytest.raises(ValueError):
            m.color_digit(bad)


def test_resistor_ohms__kilo_value():
    assert m.resistor_ohms("yellow", "violet", "red") == 4700


def test_resistor_ohms__plain_ten():
    assert m.resistor_ohms("brown", "black", "black") == 10


def test_resistor_ohms__large_multiplier():
    assert m.resistor_ohms("green", "blue", "orange") == 56000


def test_resistor_ohms__leading_black_band():
    assert m.resistor_ohms("black", "red", "brown") == 20


def test_resistor_ohms__non_digit_band_raises():
    with pytest.raises(ValueError):
        m.resistor_ohms("red", "red", "gold")


def test_tolerance_percent__gold_and_silver():
    assert (m.tolerance_percent("Gold"), m.tolerance_percent("silver")) == (5.0, 10.0)


def test_tolerance_percent__fine_values():
    assert (m.tolerance_percent("blue"), m.tolerance_percent("grey")) == (0.25, 0.05)


def test_tolerance_percent__none_is_twenty():
    assert m.tolerance_percent("none") == 20.0


def test_tolerance_percent__no_tolerance_colour_raises():
    for bad in ("black", "orange", "white"):
        with pytest.raises(ValueError):
            m.tolerance_percent(bad)


def test_format_ohms__below_a_thousand():
    assert (m.format_ohms(0), m.format_ohms(470), m.format_ohms(999)) == ("0", "470", "999")


def test_format_ohms__kilo_and_mega():
    assert (m.format_ohms(4700), m.format_ohms(2200000)) == ("4.7k", "2.2M")


def test_format_ohms__whole_units_drop_decimal():
    assert (m.format_ohms(1000), m.format_ohms(10000), m.format_ohms(3000000)) == ("1k", "10k", "3M")


def test_format_ohms__truncates_not_rounds():
    assert m.format_ohms(4750) == "4.7k"


def test_format_ohms__top_of_kilo_range_stays_kilo():
    assert m.format_ohms(999999) == "999.9k"


def test_format_ohms__negative_raises():
    with pytest.raises(ValueError):
        m.format_ohms(-1)
