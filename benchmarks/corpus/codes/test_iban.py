import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.codes.iban"))

import pytest


def test_iban_expected_length__known_countries():
    assert (m.iban_expected_length("DE"), m.iban_expected_length("BE"), m.iban_expected_length("FR")) == (22, 16, 27)


def test_iban_expected_length__lower_case():
    assert m.iban_expected_length("nl") == 18


def test_iban_expected_length__unknown_is_none():
    assert m.iban_expected_length("US") is None


def test_iban_check_digits__gb_example():
    assert m.iban_check_digits("GB", "WEST12345698765432") == "82"


def test_iban_check_digits__de_example_lower_case_country():
    assert m.iban_check_digits("de", "370400440532013000") == "89"


def test_iban_check_digits__value_below_ten_has_leading_zero():
    assert m.iban_check_digits("DE", "WEST12345698765432") == "03"


def test_iban_check_digits__result_is_always_two_characters():
    assert len(m.iban_check_digits("DE", "WEST12345698765432")) == 2


def test_iban_check_digits__bad_input_raises():
    with pytest.raises(ValueError):
        m.iban_check_digits("GBR", "12345")
    with pytest.raises(ValueError):
        m.iban_check_digits("GB", "")
    with pytest.raises(ValueError):
        m.iban_check_digits("GB", "12 34")


def test_iban_valid__spaced_gb():
    assert m.iban_valid("GB82 WEST 1234 5698 7654 32") is True


def test_iban_valid__lower_case_and_other_countries():
    assert m.iban_valid("nl91abna0417164300") is True
    assert m.iban_valid("BE68539007547034") is True
    assert m.iban_valid("CH9300762011623852957") is True


def test_iban_valid__bad_check_digits():
    assert m.iban_valid("GB83WEST12345698765432") is False


def test_iban_valid__wrong_length_for_country():
    assert m.iban_valid("GB82WEST1234569876543") is False


def test_iban_valid__unknown_country_and_junk_are_false():
    assert m.iban_valid("US64SVBKUS6S3300958879") is False
    assert m.iban_valid("") is False
    assert m.iban_valid("GB82-WEST-1234-5698-7654-32") is False


def test_iban_format__blocks_and_case():
    assert m.iban_format("gb82west12345698765432") == "GB82 WEST 1234 5698 7654 32"


def test_iban_format__already_formatted_is_stable():
    assert m.iban_format("DE89 3704 0044 0532 0130 00") == "DE89 3704 0044 0532 0130 00"


def test_iban_format__short_last_block_and_empty():
    assert m.iban_format("BE68539007547034") == "BE68 5390 0754 7034"
    assert m.iban_format("abcde") == "ABCD E"
    assert m.iban_format("") == ""
