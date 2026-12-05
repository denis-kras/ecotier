import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.textfmt.numfmt"))

import pytest


def test_group_digits__millions():
    assert m.group_digits(1234567) == "1,234,567"


def test_group_digits__exact_thousand():
    assert m.group_digits(1000, ".") == "1.000"


def test_group_digits__negative():
    assert m.group_digits(-1234) == "-1,234"


def test_group_digits__small():
    assert m.group_digits(0) == "0"


def test_format_decimal__half_rounds_up():
    assert m.format_decimal(2.675, 2) == "2.68"


def test_format_decimal__negative_half_away_from_zero():
    assert m.format_decimal(-2.5, 0) == "-3"


def test_format_decimal__pads_decimals():
    assert m.format_decimal(7, 2) == "7.00"


def test_format_decimal__negative_zero_has_no_sign():
    assert m.format_decimal(-0.004, 2) == "0.00"


def test_format_decimal__negative_places_raises():
    with pytest.raises(ValueError):
        m.format_decimal(1, -1)


def test_human_size__bytes():
    assert m.human_size(512) == "512 B"


def test_human_size__thousand_bytes_is_still_bytes():
    assert m.human_size(1000) == "1000 B"


def test_human_size__largest_byte_value():
    assert m.human_size(1023) == "1023 B"


def test_human_size__kilobytes():
    assert m.human_size(1536) == "1.5 KB"


def test_human_size__megabytes():
    assert m.human_size(3 * 1024 * 1024) == "3.0 MB"


def test_human_size__terabyte_is_last_unit():
    assert m.human_size(2048 * 1024 ** 4) == "2048.0 TB"


def test_human_size__negative_raises():
    with pytest.raises(ValueError):
        m.human_size(-1)


def test_percent_text__half():
    assert m.percent_text(1, 8) == "12.5%"


def test_percent_text__rounded():
    assert m.percent_text(2, 3, 0) == "67%"


def test_percent_text__over_hundred():
    assert m.percent_text(3, 2) == "150.0%"


def test_percent_text__zero_total_raises():
    with pytest.raises(ValueError):
        m.percent_text(1, 0)
