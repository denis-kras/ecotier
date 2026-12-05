import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.textfmt.truncation"))

import pytest


def test_truncate_end__long_text_cut():
    assert m.truncate_end("abcdefghij", 7) == "abcd..."


def test_truncate_end__exactly_limit_unchanged():
    assert m.truncate_end("abcdefg", 7) == "abcdefg"


def test_truncate_end__one_over_limit_cut():
    assert m.truncate_end("abcdefgh", 7) == "abcd..."


def test_truncate_end__shorter_unchanged():
    assert m.truncate_end("abc", 7) == "abc"


def test_truncate_end__custom_marker():
    assert m.truncate_end("abcdefghij", 6, "~") == "abcde~"


def test_truncate_end__limit_below_marker_raises():
    with pytest.raises(ValueError):
        m.truncate_end("abcdef", 2)


def test_truncate_middle__even_keep():
    assert m.truncate_middle("abcdefghij", 7) == "ab...ij"


def test_truncate_middle__odd_keep_head_gets_more():
    assert m.truncate_middle("abcdefghij", 8) == "abc...ij"


def test_truncate_middle__exact_limit_unchanged():
    assert m.truncate_middle("abcdefg", 7) == "abcdefg"


def test_truncate_middle__limit_equals_marker():
    assert m.truncate_middle("abcdefg", 3) == "..."


def test_truncate_middle__limit_below_marker_raises():
    with pytest.raises(ValueError):
        m.truncate_middle("abcdefg", 1)


def test_shorten_path__fits_unchanged():
    assert m.shorten_path("/a/b/c.txt", 10) == "/a/b/c.txt"


def test_shorten_path__drops_leading_folders():
    assert m.shorten_path("/home/user/projects/app/main.py", 24) == ".../projects/app/main.py"


def test_shorten_path__last_component_kept():
    assert m.shorten_path("/a/b/very_long_file_name.txt", 5) == ".../very_long_file_name.txt"


def test_shorten_path__no_slash_unchanged():
    assert m.shorten_path("very_long_file_name.txt", 5) == "very_long_file_name.txt"


def test_excerpt_words__cut_with_marker():
    assert m.excerpt_words("one two three four", 3) == "one two three ..."


def test_excerpt_words__exact_count_no_marker():
    assert m.excerpt_words("one  two", 2) == "one two"


def test_excerpt_words__custom_marker():
    assert m.excerpt_words("a b c", 1, "[more]") == "a [more]"


def test_excerpt_words__zero_raises():
    with pytest.raises(ValueError):
        m.excerpt_words("a b", 0)
