import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.codes.isbn"))

import pytest


def test_isbn10_check_digit__digit_result():
    assert m.isbn10_check_digit("030640615") == "2"


def test_isbn10_check_digit__x_result():
    assert m.isbn10_check_digit("080442957") == "X"


def test_isbn10_check_digit__multiple_of_eleven_gives_zero():
    assert m.isbn10_check_digit("000000000") == "0"


def test_isbn10_check_digit__wrong_length_raises():
    with pytest.raises(ValueError):
        m.isbn10_check_digit("12345678")


def test_isbn10_check_digit__non_digit_raises():
    with pytest.raises(ValueError):
        m.isbn10_check_digit("12345678X")


def test_isbn10_valid__hyphenated():
    assert m.isbn10_valid("0-306-40615-2") is True


def test_isbn10_valid__capital_x():
    assert m.isbn10_valid("080442957X") is True


def test_isbn10_valid__lowercase_x():
    assert m.isbn10_valid("080442957x") is True


def test_isbn10_valid__bad_check_character():
    assert m.isbn10_valid("0306406153") is False


def test_isbn10_valid__wrong_length_and_letters_are_false():
    assert m.isbn10_valid("030640615") is False
    assert m.isbn10_valid("03064A6152") is False


def test_isbn10_to_13__plain():
    assert m.isbn10_to_13("0306406152") == "9780306406157"


def test_isbn10_to_13__strips_layout():
    assert m.isbn10_to_13("0 306 40615 2") == "9780306406157"


def test_isbn10_to_13__x_stem():
    assert m.isbn10_to_13("080443039X") == "9780804430395"


def test_isbn10_to_13__invalid_raises():
    with pytest.raises(ValueError):
        m.isbn10_to_13("0306406153")


def test_ean13_check_digit__book_prefix():
    assert m.ean13_check_digit("978030640615") == 7


def test_ean13_check_digit__weight_order_first_digit_is_one():
    assert m.ean13_check_digit("400638133393") == 1


def test_ean13_check_digit__second_example_for_weights():
    assert m.ean13_check_digit("978316148410") == 0


def test_ean13_check_digit__sum_multiple_of_ten_gives_zero():
    assert m.ean13_check_digit("501234567890") == 0


def test_ean13_check_digit__bad_length_raises():
    with pytest.raises(ValueError):
        m.ean13_check_digit("97803064061")

def test_isbn10_valid__non_ascii_digit_gives_false_not_error():
    assert m.isbn10_valid("12345678\u00b2X") is False
