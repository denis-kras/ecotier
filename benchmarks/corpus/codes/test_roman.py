import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.codes.roman"))

import pytest


def test_to_roman__subtractive_pairs():
    assert (m.to_roman(4), m.to_roman(9), m.to_roman(40), m.to_roman(900)) == ("IV", "IX", "XL", "CM")


def test_to_roman__year():
    assert m.to_roman(1994) == "MCMXCIV"


def test_to_roman__bounds_included():
    assert (m.to_roman(1), m.to_roman(3999)) == ("I", "MMMCMXCIX")


def test_to_roman__out_of_range_raises():
    for bad in (0, 4000, -3):
        with pytest.raises(ValueError):
            m.to_roman(bad)


def test_from_roman__year():
    assert m.from_roman("MCMXCIV") == 1994


def test_from_roman__lower_case():
    assert m.from_roman("xlii") == 42


def test_from_roman__non_canonical_raises():
    for bad in ("IIII", "VX", "IC", "IXI"):
        with pytest.raises(ValueError):
            m.from_roman(bad)


def test_from_roman__empty_and_foreign_letters_raise():
    for bad in ("", "ABC", "X V"):
        with pytest.raises(ValueError):
            m.from_roman(bad)


def test_roman_sum__small():
    assert m.roman_sum(["XIV", "xxvi"]) == "XL"


def test_roman_sum__single_item_normalised_to_upper():
    assert m.roman_sum(["mcm"]) == "MCM"


def test_roman_sum__total_exactly_3999():
    assert m.roman_sum(["MMM", "CMXCIX"]) == "MMMCMXCIX"


def test_roman_sum__total_too_large_raises():
    with pytest.raises(ValueError):
        m.roman_sum(["MMM", "M"])


def test_roman_sum__empty_list_raises():
    with pytest.raises(ValueError):
        m.roman_sum([])


def test_roman_century__middle_of_century():
    assert m.roman_century(1066) == "XI"


def test_roman_century__last_year_belongs_to_century():
    assert (m.roman_century(100), m.roman_century(2000)) == ("I", "XX")


def test_roman_century__first_year_of_next_century():
    assert (m.roman_century(101), m.roman_century(2001)) == ("II", "XXI")


def test_roman_century__year_one():
    assert m.roman_century(1) == "I"


def test_roman_century__zero_raises():
    with pytest.raises(ValueError):
        m.roman_century(0)
