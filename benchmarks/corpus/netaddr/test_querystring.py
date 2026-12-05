import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.netaddr.querystring"))


def test_percent_decode__plus_is_space():
    assert m.percent_decode("a+b") == "a b"


def test_percent_decode__utf8_sequence():
    assert m.percent_decode("caf%C3%A9") == "café"


def test_percent_decode__lowercase_hex():
    assert m.percent_decode("%2f%2F") == "//"


def test_percent_decode__bad_escape_kept():
    assert m.percent_decode("%zz%4") == "%zz%4"


def test_parse_query__leading_question_mark_only_once():
    assert m.parse_query("??a=1") == [("?a", "1")]


def test_parse_query__value_keeps_later_equals():
    assert m.parse_query("a=b=c") == [("a", "b=c")]


def test_parse_query__empty_pieces_skipped():
    assert m.parse_query("&&a=1&") == [("a", "1")]


def test_parse_query__repeated_keys_kept_in_order():
    assert m.parse_query("k=1&k=2") == [("k", "1"), ("k", "2")]


def test_query_get__first_of_repeated():
    assert m.query_get([("k", "1"), ("k", "2")], "k") == "1"


def test_query_get__missing_default_none():
    assert m.query_get([("a", "1")], "b") is None


def test_query_get__case_sensitive():
    assert m.query_get([("A", "1")], "a", "no") == "no"


def test_query_get__third_of_three():
    assert m.query_get([("x", "1"), ("y", "2"), ("k", "3"), ("k", "4")], "k") == "3"


def test_build_query__reserved_characters():
    assert m.build_query([("a&b", "c=d")]) == "a%26b=c%3Dd"


def test_build_query__unreserved_untouched():
    assert m.build_query([("A-z_0.~", "9")]) == "A-z_0.~=9"


def test_build_query__roundtrip():
    pairs = [("k", "v w"), ("x", "ü+")]
    assert m.parse_query(m.build_query(pairs)) == pairs
