import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.sample.colour"))

import pytest


def test_parse_hex__six_digits_with_hash():
    assert m.parse_hex("#102030") == (16, 32, 48)


def test_parse_hex__shorthand_without_hash():
    assert m.parse_hex("f80") == (255, 136, 0)


def test_parse_hex__upper_case_and_whitespace():
    assert m.parse_hex(" #FFEE00 ") == (255, 238, 0)


def test_parse_hex__bad_length_raises():
    with pytest.raises(ValueError):
        m.parse_hex("#12345")


def test_to_hex__typical():
    assert m.to_hex(16, 32, 48) == "#102030"


def test_to_hex__clamps_high_values():
    assert m.to_hex(300, 0, 256) == "#ff00ff"


def test_to_hex__clamps_negative_values():
    assert m.to_hex(-5, 0, 255) == "#0000ff"


def test_to_hex__lower_case_digits():
    assert m.to_hex(171, 205, 239) == "#abcdef"


def test_mix__midpoint_rounds_up():
    assert m.mix((255, 0, 0), (0, 0, 255)) == (128, 0, 128)


def test_mix__weight_zero_is_first():
    assert m.mix((10, 20, 30), (200, 100, 50), 0) == (10, 20, 30)


def test_mix__weight_one_is_second():
    assert m.mix((10, 20, 30), (200, 100, 50), 1) == (200, 100, 50)


def test_mix__quarter_weight_half_up():
    assert m.mix((0, 0, 0), (200, 100, 50), 0.25) == (50, 25, 13)


def test_mix__bad_weight_raises():
    with pytest.raises(ValueError):
        m.mix((0, 0, 0), (1, 1, 1), 1.5)


def test_brightness__white():
    assert m.brightness((255, 255, 255)) == 255


def test_brightness__pure_green():
    assert m.brightness((0, 255, 0)) == 150


def test_brightness__black():
    assert m.brightness((0, 0, 0)) == 0
