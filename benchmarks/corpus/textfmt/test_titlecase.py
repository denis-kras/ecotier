import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.textfmt.titlecase"))

import pytest


def test_title_case__small_words_inside():
    assert m.title_case("a tale of two cities") == "A Tale of Two Cities"


def test_title_case__last_small_word_capitalised():
    assert m.title_case("what is it for") == "What Is It For"


def test_title_case__first_small_word_capitalised():
    assert m.title_case("the end") == "The End"


def test_title_case__single_small_word():
    assert m.title_case("of") == "Of"


def test_title_case__whitespace_and_case():
    assert m.title_case("  rOCK   and\troll ") == "Rock and Roll"


def test_title_case__empty():
    assert m.title_case("   ") == ""


def test_sentence_case__several_sentences():
    assert m.sentence_case("one. TWO! three? four") == "One. Two! Three? Four"


def test_sentence_case__leading_non_letters():
    assert m.sentence_case("  \"hello\" WORLD") == "  \"Hello\" world"


def test_sentence_case__digits_do_not_start_sentence():
    assert m.sentence_case("ABC 123 def") == "Abc 123 def"


def test_camel_to_words__acronym():
    assert m.camel_to_words("parseHTTPResponse") == "parse http response"


def test_camel_to_words__digit_before_capital():
    assert m.camel_to_words("userName2Go") == "user name2 go"


def test_camel_to_words__plain_word():
    assert m.camel_to_words("simple") == "simple"


def test_camel_to_words__leading_capital():
    assert m.camel_to_words("FooBar") == "foo bar"


def test_snake_case__punctuation():
    assert m.snake_case("Hello, Big World!") == "hello_big_world"


def test_snake_case__digits_kept():
    assert m.snake_case("Route 66 -- Map") == "route_66_map"


def test_snake_case__no_words():
    assert m.snake_case(" - ") == ""
