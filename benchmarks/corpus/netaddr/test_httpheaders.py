import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.netaddr.httpheaders"))

import pytest


def test_parse_content_type__param_name_lowered_value_kept():
    assert m.parse_content_type("a/b; Boundary=AbC") == ("a/b", {"boundary": "AbC"})


def test_parse_content_type__param_without_equals_skipped():
    assert m.parse_content_type("a/b; flag; x=1") == ("a/b", {"x": "1"})


def test_parse_content_type__last_duplicate_wins():
    assert m.parse_content_type("a/b; x=1; x=2")[1] == {"x": "2"}


def test_parse_accept__q_ordering():
    assert m.parse_accept("a/a;q=0.3, b/b;q=0.8, c/c") == ["c/c", "b/b", "a/a"]


def test_parse_accept__ties_keep_input_order():
    assert m.parse_accept("z/z, a/a, m/m") == ["z/z", "a/a", "m/m"]


def test_parse_accept__zero_weight_left_out():
    assert m.parse_accept("a/a;q=0, b/b;q=0.1") == ["b/b"]


def test_parse_accept__bad_weight_left_out():
    assert m.parse_accept("a/a;q=high, b/b") == ["b/b"]


def test_cache_max_age__case_insensitive_name():
    assert m.cache_max_age("Max-Age=60") == 60


def test_cache_max_age__s_maxage_ignored():
    assert m.cache_max_age("s-maxage=10, max-age=20") == 20


def test_cache_max_age__bad_number_is_none():
    assert m.cache_max_age("max-age=abc") is None


def test_cache_max_age__quoted_number():
    assert m.cache_max_age('max-age="30"') == 30


def test_parse_byte_range__open_ended():
    assert m.parse_byte_range("bytes=900-", 1000) == (900, 999)


def test_parse_byte_range__end_is_clamped():
    assert m.parse_byte_range("bytes=900-5000", 1000) == (900, 999)


def test_parse_byte_range__suffix_larger_than_size():
    assert m.parse_byte_range("bytes=-5000", 1000) == (0, 999)


def test_parse_byte_range__start_past_end_raises():
    with pytest.raises(ValueError):
        m.parse_byte_range("bytes=1000-1100", 1000)


def test_parse_byte_range__other_unit_raises():
    with pytest.raises(ValueError):
        m.parse_byte_range("items=0-1", 1000)
