import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.textfmt.nameparse"))

import pytest


def test_split_name__three_words():
    assert m.split_name("Ada Augusta Lovelace") == ("Ada", "Augusta", "Lovelace")


def test_split_name__several_middle_names():
    assert m.split_name("A B C D") == ("A", "B C", "D")


def test_split_name__comma_form():
    assert m.split_name("Hopper, Grace Brewster") == ("Grace", "Brewster", "Hopper")


def test_split_name__single_word():
    assert m.split_name("  Plato ") == ("Plato", "", "")


def test_split_name__empty_raises():
    with pytest.raises(ValueError):
        m.split_name("   ")


def test_initials__default_limit_caps_at_three():
    assert m.initials("anna beth carla dora") == "ABC"


def test_initials__exactly_limit():
    assert m.initials("anna beth carla") == "ABC"


def test_initials__custom_limit():
    assert m.initials("anna beth carla", 2) == "AB"


def test_initials__fewer_words_than_limit():
    assert m.initials("  grace hopper ") == "GH"


def test_initials__empty_name():
    assert m.initials("") == ""


def test_initials__bad_limit_raises():
    with pytest.raises(ValueError):
        m.initials("a b", 0)


def test_format_name__default_natural_order():
    assert m.format_name("Grace Brewster Hopper") == "Grace Brewster Hopper"


def test_format_name__last_first():
    assert m.format_name("Grace Brewster Hopper", "last_first") == "Hopper, Grace Brewster"


def test_format_name__short():
    assert m.format_name("Grace Brewster Hopper", "short") == "G. Hopper"


def test_format_name__one_word():
    assert m.format_name("Plato", "last_first") == "Plato"


def test_format_name__bad_style_raises():
    with pytest.raises(ValueError):
        m.format_name("A B", "weird")


def test_strip_title__with_dot():
    assert m.strip_title("Dr. Grace Hopper") == "Grace Hopper"


def test_strip_title__case_insensitive():
    assert m.strip_title("MRS Jones") == "Jones"


def test_strip_title__only_first_word():
    assert m.strip_title("Grace Dr Hopper") == "Grace Dr Hopper"


def test_strip_title__only_honorific():
    assert m.strip_title("Prof.") == ""
