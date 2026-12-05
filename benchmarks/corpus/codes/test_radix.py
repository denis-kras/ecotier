import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.codes.radix"))

import pytest


def test_to_base__binary_and_hex():
    assert (m.to_base(10, 2), m.to_base(255, 16)) == ("1010", "ff")


def test_to_base__zero():
    assert m.to_base(0, 7) == "0"


def test_to_base__negative_and_top_digit():
    assert (m.to_base(-35, 36), m.to_base(-5, 2)) == ("-z", "-101")


def test_to_base__bad_base_raises():
    for bad in (1, 37, 0):
        with pytest.raises(ValueError):
            m.to_base(10, bad)


def test_from_base__upper_case_hex():
    assert m.from_base("FF", 16) == 255


def test_from_base__signs():
    assert (m.from_base("-101", 2), m.from_base("+7", 8)) == (-5, 7)


def test_from_base__digit_out_of_range_raises():
    with pytest.raises(ValueError):
        m.from_base("12", 2)


def test_from_base__empty_and_sign_only_raise():
    for bad in ("", "-", "+"):
        with pytest.raises(ValueError):
            m.from_base(bad, 10)


def test_from_base__prefix_and_spaces_rejected():
    for bad in ("0xff", " 1", "1_0"):
        with pytest.raises(ValueError):
            m.from_base(bad, 16)


def test_digital_root__explicit_base_ten():
    assert m.digital_root(9875, base=10) == 2


def test_digital_root__hex():
    assert m.digital_root(255, base=16) == 15


def test_digital_root__default_base_is_ten():
    assert m.digital_root(942) == 6


def test_digital_root__default_base_larger_number():
    assert m.digital_root(9875) == 2


def test_digital_root__zero_and_single_digit():
    assert (m.digital_root(0), m.digital_root(7)) == (0, 7)


def test_digital_root__negative_raises():
    with pytest.raises(ValueError):
        m.digital_root(-1)


def test_to_byte_groups__single_byte():
    assert m.to_byte_groups(5) == "00000101"


def test_to_byte_groups__zero():
    assert m.to_byte_groups(0) == "00000000"


def test_to_byte_groups__two_bytes():
    assert m.to_byte_groups(300) == "00000001 00101100"


def test_to_byte_groups__exact_boundary():
    assert (m.to_byte_groups(255), m.to_byte_groups(256)) == ("11111111", "00000001 00000000")


def test_to_byte_groups__negative_raises():
    with pytest.raises(ValueError):
        m.to_byte_groups(-1)
