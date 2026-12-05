import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.netaddr.ipv4scope"))

import pytest


def test_address_class__a_upper_edge():
    assert m.address_class("127.0.0.1") == "A"


def test_address_class__b_edges():
    assert m.address_class("128.0.0.0") == "B"
    assert m.address_class("191.255.255.255") == "B"


def test_address_class__d_and_e():
    assert m.address_class("224.0.0.1") == "D"
    assert m.address_class("240.0.0.1") == "E"


def test_address_class__bad_text_raises():
    with pytest.raises(ValueError):
        m.address_class("1.2.3")


def test_is_rfc1918__ten_block():
    assert m.is_rfc1918("10.255.255.255") is True


def test_is_rfc1918__172_low_edge():
    assert m.is_rfc1918("172.16.0.0") is True
    assert m.is_rfc1918("172.15.255.255") is False


def test_is_rfc1918__172_high_edge():
    assert m.is_rfc1918("172.31.255.255") is True


def test_is_rfc1918__172_just_outside():
    assert m.is_rfc1918("172.32.0.0") is False


def test_is_rfc1918__192_168():
    assert m.is_rfc1918("192.168.200.1") is True
    assert m.is_rfc1918("192.169.0.1") is False


def test_wildcard_mask__zero_prefix():
    assert m.wildcard_mask(0) == "255.255.255.255"


def test_wildcard_mask__host():
    assert m.wildcard_mask(32) == "0.0.0.0"


def test_wildcard_mask__out_of_range():
    with pytest.raises(ValueError):
        m.wildcard_mask(-1)


def test_broadcast_address__slash_30():
    assert m.broadcast_address("10.0.0.5", 30) == "10.0.0.7"


def test_broadcast_address__host_route():
    assert m.broadcast_address("1.2.3.4", 32) == "1.2.3.4"


def test_broadcast_address__everything():
    assert m.broadcast_address("1.2.3.4", 0) == "255.255.255.255"
