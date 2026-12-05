import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.textfmt.slugify"))

import pytest


def test_make_slug__basic():
    assert m.make_slug("Hello, World!") == "hello-world"


def test_make_slug__accents_removed():
    assert m.make_slug("Caf\u00e9 cr\u00e8me") == "cafe-creme"


def test_make_slug__runs_collapse():
    assert m.make_slug("  a -- b__c  ") == "a-b-c"


def test_make_slug__cut_to_max_length():
    assert m.make_slug("abcdefghij", 4) == "abcd"


def test_make_slug__hyphen_after_cut_removed():
    assert m.make_slug("abcd efgh", 5) == "abcd"


def test_make_slug__nothing_usable():
    assert m.make_slug("!!!") == ""


def test_make_slug__bad_length_raises():
    with pytest.raises(ValueError):
        m.make_slug("abc", 0)


def test_unique_slug__free_slug_unchanged():
    assert m.unique_slug("a", {"b"}) == "a"


def test_unique_slug__starts_at_two():
    assert m.unique_slug("a", {"a"}) == "a-2"


def test_unique_slug__skips_used_numbers():
    assert m.unique_slug("a", ["a", "a-2", "a-3"]) == "a-4"


def test_slug_to_title__basic():
    assert m.slug_to_title("my-first-post") == "My First Post"


def test_slug_to_title__empty():
    assert m.slug_to_title("") == ""


def test_slug_to_title__ignores_empty_pieces():
    assert m.slug_to_title("--a--b--") == "A B"


def test_is_valid_slug__good():
    assert m.is_valid_slug("abc-123") is True


def test_is_valid_slug__single_character():
    assert m.is_valid_slug("a") is True


def test_is_valid_slug__bad_edges_and_empty():
    assert m.is_valid_slug("") is False
    assert m.is_valid_slug("-a") is False
    assert m.is_valid_slug("a-") is False


def test_is_valid_slug__upper_case_rejected():
    assert m.is_valid_slug("Abc") is False


def test_is_valid_slug__double_hyphen_rejected():
    assert m.is_valid_slug("a--b") is False
