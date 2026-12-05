import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.access.permbits"))

import pytest


def test_encode_perms__single_bits():
    assert [m.encode_perms([n]) for n in ("read", "write", "delete", "share", "admin")] == [1, 2, 4, 8, 16]


def test_encode_perms__combined():
    assert m.encode_perms(["write", "admin"]) == 18


def test_encode_perms__repeated_names_do_not_add_up():
    assert m.encode_perms(["read", "read", "write"]) == 3


def test_encode_perms__unknown_raises():
    with pytest.raises(ValueError):
        m.encode_perms(["read", "execute"])


def test_decode_perms__ascending_order():
    assert m.decode_perms(26) == ["write", "share", "admin"]


def test_decode_perms__empty():
    assert m.decode_perms(0) == []


def test_decode_perms__high_bits_ignored():
    assert m.decode_perms(32 + 1) == ["read"]


def test_effective_mask__delete_implies_write_and_read():
    assert m.effective_mask(4) == 7


def test_effective_mask__write_implies_read():
    assert m.effective_mask(2) == 3


def test_effective_mask__share_implies_read():
    assert m.effective_mask(8) == 9


def test_effective_mask__admin_implies_all():
    assert m.effective_mask(16) == 31


def test_effective_mask__high_bits_dropped():
    assert m.effective_mask(64 + 1) == 1


def test_has_all__implied_permission_counts():
    assert m.has_all(4, 1) is True


def test_has_all__missing_permission():
    assert m.has_all(1, 3) is False


def test_has_all__empty_requirement():
    assert m.has_all(0, 0) is True


def test_has_all__admin_satisfies_all():
    assert m.has_all(16, 31) is True
