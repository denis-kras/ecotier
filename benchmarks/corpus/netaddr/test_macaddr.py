import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.netaddr.macaddr"))

import pytest


def test_normalize_mac__bare_digits():
    assert m.normalize_mac("AABBCCDDEEFF") == "aa:bb:cc:dd:ee:ff"


def test_normalize_mac__cisco_dots():
    assert m.normalize_mac("aabb.ccdd.eeff") == "aa:bb:cc:dd:ee:ff"


def test_normalize_mac__too_short_raises():
    with pytest.raises(ValueError):
        m.normalize_mac("aa:bb:cc:dd:ee")


def test_normalize_mac__non_hex_raises():
    with pytest.raises(ValueError):
        m.normalize_mac("gg:bb:cc:dd:ee:ff")


def test_mac_to_int__zero():
    assert m.mac_to_int("00:00:00:00:00:00") == 0


def test_mac_to_int__first_byte_is_high():
    assert m.mac_to_int("01:00:00:00:00:00") == 1 << 40


def test_mac_to_int__dash_notation():
    assert m.mac_to_int("00-00-00-00-00-0A") == 10


def test_mac_flags__broadcast_is_multicast_and_local():
    assert m.mac_flags("ff:ff:ff:ff:ff:ff") == (True, True)


def test_mac_flags__plain_unicast():
    assert m.mac_flags("00:1a:2b:3c:4d:5e") == (False, False)


def test_mac_flags__only_first_octet_counts():
    assert m.mac_flags("00:01:02:03:04:05") == (False, False)


def test_mac_increment__default_step():
    assert m.mac_increment("00:00:00:00:00:09") == "00:00:00:00:00:0a"


def test_mac_increment__wraps_forward():
    assert m.mac_increment("ff:ff:ff:ff:ff:ff") == "00:00:00:00:00:00"


def test_mac_increment__wraps_backward():
    assert m.mac_increment("00:00:00:00:00:00", -1) == "ff:ff:ff:ff:ff:ff"


def test_mac_increment__large_step_carries():
    assert m.mac_increment("00:00:00:00:00:00", 65536) == "00:00:00:01:00:00"
