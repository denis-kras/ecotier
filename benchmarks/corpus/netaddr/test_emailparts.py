import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.netaddr.emailparts"))

import pytest


def test_split_address__last_at_wins():
    assert m.split_address("a@b@example.com") == ("a@b", "example.com")


def test_split_address__no_at_raises():
    with pytest.raises(ValueError):
        m.split_address("example.com")


def test_split_address__empty_local_raises():
    with pytest.raises(ValueError):
        m.split_address("@example.com")


def test_split_address__empty_domain_raises():
    with pytest.raises(ValueError):
        m.split_address("alice@")


def test_strip_plus_tag__only_first_plus_starts_tag():
    assert m.strip_plus_tag("a+b+c@x.org") == "a@x.org"


def test_strip_plus_tag__leading_plus_kept():
    assert m.strip_plus_tag("+tag@x.org") == "+tag@x.org"


def test_strip_plus_tag__domain_plus_untouched():
    assert m.strip_plus_tag("a@x+y.org") == "a@x+y.org"


def test_mask_address__default_keeps_one():
    assert m.mask_address("alice@example.com") == "a****@example.com"


def test_mask_address__keep_zero_hides_all():
    assert m.mask_address("bob@example.com", 0) == "***@example.com"


def test_mask_address__exact_length_unchanged():
    assert m.mask_address("bob@example.com", 3) == "bob@example.com"


def test_mask_address__negative_keep_raises():
    with pytest.raises(ValueError):
        m.mask_address("bob@example.com", -1)


def test_mask_address__domain_case_kept():
    assert m.mask_address("carol@Example.COM", 1) == "c****@Example.COM"


def test_domain_allowed__case_insensitive_list():
    assert m.domain_allowed("a@example.com", ["EXAMPLE.com"]) is True


def test_domain_allowed__invalid_address_is_false():
    assert m.domain_allowed("not-an-address", ["example.com"]) is False


def test_domain_allowed__empty_list():
    assert m.domain_allowed("a@example.com", []) is False
