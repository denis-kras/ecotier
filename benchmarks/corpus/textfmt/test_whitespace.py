import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.textfmt.whitespace"))

import pytest


def test_collapse_spaces__runs_and_tabs():
    assert m.collapse_spaces("a  \t b") == "a b"


def test_collapse_spaces__line_edges():
    assert m.collapse_spaces("  a  \n  b ") == "a\nb"


def test_collapse_spaces__keeps_line_count():
    assert m.collapse_spaces("a\n\n  \nb") == "a\n\n\nb"


def test_strip_blank_edges__both_ends():
    assert m.strip_blank_edges("\n \nx\ny\n\n") == "x\ny"


def test_strip_blank_edges__inner_blank_lines_kept():
    assert m.strip_blank_edges("a\n\n\nb") == "a\n\n\nb"


def test_strip_blank_edges__indent_of_first_line_kept():
    assert m.strip_blank_edges("\n  a") == "  a"


def test_strip_blank_edges__only_blank():
    assert m.strip_blank_edges("\n \n\t\n") == ""


def test_expand_tabs_to__tab_at_line_start():
    assert m.expand_tabs_to("\tx", 4) == "    x"


def test_expand_tabs_to__tab_after_text_reaches_stop():
    assert m.expand_tabs_to("ab\tc", 4) == "ab  c"


def test_expand_tabs_to__tab_at_a_stop_takes_full_width():
    assert m.expand_tabs_to("abcd\te", 4) == "abcd    e"


def test_expand_tabs_to__column_resets_after_newline():
    assert m.expand_tabs_to("abc\n\tz", 4) == "abc\n    z"


def test_expand_tabs_to__default_is_four():
    assert m.expand_tabs_to("a\tb") == "a   b"


def test_expand_tabs_to__bad_size_raises():
    with pytest.raises(ValueError):
        m.expand_tabs_to("a\tb", 0)


def test_normalize_newlines__mixed():
    assert m.normalize_newlines("a\r\nb\rc\nd") == "a\nb\nc\nd"


def test_normalize_newlines__custom_ending():
    assert m.normalize_newlines("a\nb", "\r\n") == "a\r\nb"


def test_normalize_newlines__crlf_counts_once():
    assert m.normalize_newlines("a\r\n\r\nb") == "a\n\nb"


def test_normalize_newlines__no_endings():
    assert m.normalize_newlines("abc") == "abc"
