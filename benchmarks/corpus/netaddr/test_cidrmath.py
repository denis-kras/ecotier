import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.netaddr.cidrmath"))

import pytest


def test_parse_cidr__clears_host_bits():
    assert m.parse_cidr("192.168.1.77/24") == (3232235776, 24)


def test_parse_cidr__slash_zero():
    assert m.parse_cidr("10.1.2.3/0") == (0, 0)


def test_parse_cidr__missing_slash_raises():
    with pytest.raises(ValueError):
        m.parse_cidr("10.0.0.0")


def test_parse_cidr__prefix_too_big_raises():
    with pytest.raises(ValueError):
        m.parse_cidr("10.0.0.0/33")


def test_usable_hosts__slash_24():
    assert m.usable_hosts(24) == 254


def test_usable_hosts__slash_31_point_to_point():
    assert m.usable_hosts(31) == 2


def test_usable_hosts__slash_32_single_host():
    assert m.usable_hosts(32) == 1


def test_usable_hosts__slash_0():
    assert m.usable_hosts(0) == 4294967294


def test_hosts_to_prefix__hundred():
    assert m.hosts_to_prefix(100) == 25


def test_hosts_to_prefix__exactly_full_block():
    assert m.hosts_to_prefix(254) == 24


def test_hosts_to_prefix__one_over_needs_larger_block():
    assert m.hosts_to_prefix(255) == 23


def test_hosts_to_prefix__three_hosts_need_slash_29():
    assert m.hosts_to_prefix(3) == 29


def test_hosts_to_prefix__zero_raises():
    with pytest.raises(ValueError):
        m.hosts_to_prefix(0)


def test_cidr_overlap__contained():
    assert m.cidr_overlap("10.5.0.0/16", "10.0.0.0/8") is True


def test_cidr_overlap__adjacent_blocks():
    assert m.cidr_overlap("192.168.0.0/25", "192.168.0.128/25") is False


def test_cidr_overlap__same_block():
    assert m.cidr_overlap("172.16.0.0/12", "172.16.0.0/12") is True


def test_cidr_overlap__bad_text_raises():
    with pytest.raises(ValueError):
        m.cidr_overlap("10.0.0.0", "10.0.0.0/8")
