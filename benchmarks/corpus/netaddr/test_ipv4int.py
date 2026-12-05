import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.netaddr.ipv4int"))

import pytest


def test_dotted_to_int__basic():
    assert m.dotted_to_int("192.168.0.1") == 3232235521


def test_dotted_to_int__whitespace_and_leading_zeros():
    assert m.dotted_to_int("  010.0.0.001 ") == 167772161


def test_dotted_to_int__too_few_octets():
    with pytest.raises(ValueError):
        m.dotted_to_int("1.2.3")


def test_dotted_to_int__octet_too_large():
    with pytest.raises(ValueError):
        m.dotted_to_int("1.2.3.256")


def test_int_to_dotted__max():
    assert m.int_to_dotted(4294967295) == "255.255.255.255"


def test_int_to_dotted__roundtrip():
    assert m.int_to_dotted(m.dotted_to_int("172.16.254.3")) == "172.16.254.3"


def test_int_to_dotted__too_large_raises():
    with pytest.raises(ValueError):
        m.int_to_dotted(4294967296)


def test_int_to_dotted__negative_raises():
    with pytest.raises(ValueError):
        m.int_to_dotted(-1)


def test_prefix_to_mask__slash_32():
    assert m.prefix_to_mask(32) == 4294967295


def test_prefix_to_mask__slash_8():
    assert m.prefix_to_mask(8) == 0xFF000000


def test_prefix_to_mask__out_of_range():
    with pytest.raises(ValueError):
        m.prefix_to_mask(33)


def test_mask_to_prefix__slash_24():
    assert m.mask_to_prefix("255.255.255.0") == 24


def test_mask_to_prefix__all_zero():
    assert m.mask_to_prefix("0.0.0.0") == 0


def test_mask_to_prefix__all_ones():
    assert m.mask_to_prefix("255.255.255.255") == 32


def test_mask_to_prefix__gap_in_middle_raises():
    with pytest.raises(ValueError):
        m.mask_to_prefix("255.0.255.0")


def test_mask_to_prefix__zero_then_one_raises():
    with pytest.raises(ValueError):
        m.mask_to_prefix("0.0.0.1")
