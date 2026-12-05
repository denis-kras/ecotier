import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.textfmt.plurals"))

import pytest


def test_pluralise__singular_for_one():
    assert m.pluralise("box", 1) == "box"


def test_pluralise__zero_is_plural():
    assert m.pluralise("cat", 0) == "cats"


def test_pluralise__es_endings():
    assert m.pluralise("bus", 2) == "buses"
    assert m.pluralise("church", 2) == "churches"
    assert m.pluralise("quiz", 2) == "quizes"


def test_pluralise__consonant_y():
    assert m.pluralise("city", 3) == "cities"


def test_pluralise__vowel_y():
    assert m.pluralise("day", 3) == "days"


def test_pluralise__irregular():
    assert m.pluralise("child", 2) == "children"


def test_count_phrase__plain():
    assert m.count_phrase(3, "file") == "3 files"


def test_count_phrase__one():
    assert m.count_phrase(1, "file") == "1 file"


def test_count_phrase__zero_says_no():
    assert m.count_phrase(0, "city") == "no cities"


def test_join_list__empty_and_single():
    assert m.join_list([]) == ""
    assert m.join_list(["a"]) == "a"


def test_join_list__two_items():
    assert m.join_list(["tea", "milk"], "or") == "tea or milk"


def test_join_list__oxford_comma():
    assert m.join_list(["a", "b", "c", "d"]) == "a, b, c, and d"


def test_ordinal__basic_suffixes():
    assert m.ordinal(1) == "1st"
    assert m.ordinal(2) == "2nd"
    assert m.ordinal(3) == "3rd"
    assert m.ordinal(4) == "4th"


def test_ordinal__teens_use_th():
    assert m.ordinal(11) == "11th"


def test_ordinal__twelve_and_thirteen():
    assert m.ordinal(12) == "12th"
    assert m.ordinal(13) == "13th"


def test_ordinal__hundred_teens():
    assert m.ordinal(111) == "111th"


def test_ordinal__twenty_first():
    assert m.ordinal(21) == "21st"


def test_ordinal__negative_raises():
    with pytest.raises(ValueError):
        m.ordinal(-1)
