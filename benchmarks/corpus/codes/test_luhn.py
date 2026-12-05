import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.codes.luhn"))

import pytest


def test_luhn_check_digit__known_payload():
    assert m.luhn_check_digit("7992739871") == 3


def test_luhn_check_digit__single_digit_payload():
    assert m.luhn_check_digit("5") == 9


def test_luhn_check_digit__sum_multiple_of_ten_gives_zero():
    assert m.luhn_check_digit("0") == 0


def test_luhn_check_digit__zero_for_longer_payload():
    assert m.luhn_check_digit("19") == 0


def test_luhn_check_digit__empty_raises():
    with pytest.raises(ValueError):
        m.luhn_check_digit("")


def test_luhn_check_digit__non_digit_raises():
    with pytest.raises(ValueError):
        m.luhn_check_digit("12a4")


def test_luhn_valid__known_good():
    assert m.luhn_valid("79927398713") is True


def test_luhn_valid__spaces_and_hyphens_ignored():
    assert m.luhn_valid("4539-1488 0343-6467") is True


def test_luhn_valid__bad_check_digit():
    assert m.luhn_valid("79927398710") is False


def test_luhn_valid__single_digit_and_empty_are_false():
    assert (m.luhn_valid("0"), m.luhn_valid("")) == (False, False)


def test_luhn_valid__letters_give_false_not_error():
    assert m.luhn_valid("7992739871x") is False


def test_luhn_mask__default_keeps_four():
    assert m.luhn_mask("4539 1488 0343 6467") == "**** **** **** 6467"


def test_luhn_mask__keep_zero_masks_all_digits():
    assert m.luhn_mask("12-34", keep=0) == "**-**"


def test_luhn_mask__keep_exceeds_length_unchanged():
    assert m.luhn_mask("123", keep=5) == "123"


def test_luhn_mask__negative_keep_raises():
    with pytest.raises(ValueError):
        m.luhn_mask("1234", keep=-1)


def test_luhn_group__default_size():
    assert m.luhn_group("4539148803436467") == "4539 1488 0343 6467"


def test_luhn_group__short_last_block():
    assert m.luhn_group("1234567", size=3) == "123 456 7"


def test_luhn_group__drops_existing_separators():
    assert m.luhn_group("12-34 56") == "1234 56"


def test_luhn_group__empty_and_bad_size():
    assert m.luhn_group("") == ""
    with pytest.raises(ValueError):
        m.luhn_group("1234", size=0)

def test_luhn_valid__non_ascii_digit_gives_false_not_error():
    assert m.luhn_valid("7\u00b2") is False
