import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.textfmt.linewrap"))

import pytest


def test_wrap_words__greedy_fill():
    assert m.wrap_words("aaa bbb ccc ddd", 7) == ["aaa bbb", "ccc ddd"]


def test_wrap_words__exact_width_fits():
    assert m.wrap_words("abc def", 7) == ["abc def"]


def test_wrap_words__long_word_not_split():
    assert m.wrap_words("a extraordinary b", 5) == ["a", "extraordinary", "b"]


def test_wrap_words__blank_text():
    assert m.wrap_words(" \n\t ") == []


def test_wrap_words__width_zero_raises():
    with pytest.raises(ValueError):
        m.wrap_words("abc", 0)


def test_indent_block__every_line():
    assert m.indent_block("a\nb\nc", "  ") == "  a\n  b\n  c"


def test_indent_block__empty_line_stays_empty():
    assert m.indent_block("a\n\nb", ">") == ">a\n\n>b"


def test_indent_block__space_only_line_gets_prefix():
    assert m.indent_block("a\n \nb", "#") == "#a\n# \n#b"


def test_indent_block__skip_first():
    assert m.indent_block("a\nb", "- ", skip_first=True) == "a\n- b"


def test_indent_block__default_is_four_spaces():
    assert m.indent_block("x") == "    x"


def test_center_line__even_padding():
    assert m.center_line("ab", 6) == "  ab  "


def test_center_line__odd_padding_extra_on_right():
    assert m.center_line("ab", 5, "*") == "*ab**"


def test_center_line__odd_padding_single_gap():
    assert m.center_line("abc", 4) == "abc "


def test_center_line__too_long_unchanged():
    assert m.center_line("abcdef", 3) == "abcdef"


def test_center_line__exact_width_unchanged():
    assert m.center_line("abc", 3, "-") == "abc"


def test_center_line__bad_fill_raises():
    with pytest.raises(ValueError):
        m.center_line("a", 5, "ab")


def test_fits_width__exactly_width():
    assert m.fits_width("abc", 3) is True


def test_fits_width__one_line_too_long():
    assert m.fits_width("ab\nabcd", 3) is False


def test_fits_width__empty_text():
    assert m.fits_width("", 0) is True
