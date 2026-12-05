import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.netaddr.hostname"))

import pytest


def test_is_valid_hostname__trailing_dot_allowed():
    assert m.is_valid_hostname("example.com.") is True


def test_is_valid_hostname__label_of_63_ok():
    assert m.is_valid_hostname("a" * 63 + ".com") is True


def test_is_valid_hostname__label_of_64_rejected():
    assert m.is_valid_hostname("a" * 64 + ".com") is False


def test_is_valid_hostname__empty_label_rejected():
    assert m.is_valid_hostname("a..b") is False


def test_is_valid_hostname__underscore_rejected():
    assert m.is_valid_hostname("my_host.example.com") is False


def test_is_valid_hostname__total_length_limit():
    ok = ".".join(["a" * 63] * 3 + ["a" * 61])
    assert len(ok) == 253 and m.is_valid_hostname(ok) is True
    assert m.is_valid_hostname(ok + "d") is False


def test_reverse_labels__empty():
    assert m.reverse_labels("") == []


def test_reverse_labels__lowercases():
    assert m.reverse_labels("A.B") == ["b", "a"]


def test_reverse_labels__trailing_dot_ignored():
    assert m.reverse_labels("a.b.") == ["b", "a"]


def test_parent_domain__keeps_case():
    assert m.parent_domain("Www.Example.COM") == "Example.COM"


def test_parent_domain__drops_everything():
    assert m.parent_domain("example.com", 2) == ""


def test_parent_domain__more_levels_than_labels():
    assert m.parent_domain("example.com", 5) == ""


def test_parent_domain__zero_levels_raises():
    with pytest.raises(ValueError):
        m.parent_domain("a.b", 0)


def test_same_domain__equal_names():
    assert m.same_domain("Example.com.", "example.COM") is True


def test_same_domain__suffix_without_dot_is_no_match():
    assert m.same_domain("fooexample.com", "example.com") is False


def test_same_domain__parent_is_not_inside_child():
    assert m.same_domain("example.com", "www.example.com") is False


def test_same_domain__empty_domain():
    assert m.same_domain("example.com", "") is False
