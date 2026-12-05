import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.access.ipaccess"))

import pytest


def test_ip_to_int__low_values():
    assert (m.ip_to_int("0.0.0.0"), m.ip_to_int("0.0.1.0")) == (0, 256)


def test_ip_to_int__top_value():
    assert m.ip_to_int("255.255.255.255") == 4294967295


def test_ip_to_int__too_few_parts():
    with pytest.raises(ValueError):
        m.ip_to_int("1.2.3")


def test_ip_to_int__part_too_large():
    with pytest.raises(ValueError):
        m.ip_to_int("1.2.3.256")


def test_ip_to_int__not_digits():
    with pytest.raises(ValueError):
        m.ip_to_int("1.2.x.4")


def test_in_cidr__inside():
    assert m.in_cidr("192.168.1.77", "192.168.1.0/24") is True


def test_in_cidr__outside():
    assert m.in_cidr("192.168.2.1", "192.168.1.0/24") is False


def test_in_cidr__prefix_zero_matches_all():
    assert m.in_cidr("8.8.4.4", "0.0.0.0/0") is True


def test_in_cidr__prefix_32_single_address():
    assert (m.in_cidr("1.2.3.4", "1.2.3.4/32"), m.in_cidr("1.2.3.5", "1.2.3.4/32")) == (True, False)


def test_in_cidr__host_bits_ignored():
    assert m.in_cidr("10.0.0.200", "10.0.0.99/24") is True


def test_in_cidr__bad_prefix_raises():
    with pytest.raises(ValueError):
        m.in_cidr("1.2.3.4", "1.2.3.0/33")


def test_is_ip_allowed__in_allow_list():
    assert m.is_ip_allowed("10.1.2.3", ["10.0.0.0/8"], []) is True


def test_is_ip_allowed__deny_beats_allow():
    assert m.is_ip_allowed("10.1.2.3", ["10.0.0.0/8"], ["10.1.0.0/16"]) is False


def test_is_ip_allowed__empty_allow_accepts_others():
    assert m.is_ip_allowed("9.9.9.9", [], ["10.0.0.0/8"]) is True


def test_is_ip_allowed__not_in_allow_list():
    assert m.is_ip_allowed("9.9.9.9", ["10.0.0.0/8"], []) is False


def test_best_match__longest_prefix():
    assert m.best_match("10.1.2.3", ["10.0.0.0/8", "10.1.0.0/16", "10.1.2.0/24"]) == "10.1.2.0/24"


def test_best_match__no_match():
    assert m.best_match("8.8.8.8", ["10.0.0.0/8"]) is None


def test_best_match__tie_goes_to_first():
    assert m.best_match("10.0.0.5", ["10.0.0.0/24", "10.0.0.5/24"]) == "10.0.0.0/24"


def test_best_match__empty_list():
    assert m.best_match("10.0.0.5", []) is None
