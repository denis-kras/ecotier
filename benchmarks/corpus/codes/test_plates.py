import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.codes.plates"))

import pytest


def test_classify_plate__current_ignores_case_and_space():
    assert m.classify_plate("ab12 cde") == "current"


def test_classify_plate__prefix_with_one_two_and_three_digits():
    assert [m.classify_plate(p) for p in ("A1 BCD", "A12 BCD", "A123 BCD")] == ["prefix"] * 3


def test_classify_plate__unknown_shapes():
    assert [m.classify_plate(p) for p in ("", "AB1 CDE", "A1234 BCD", "AB12CD")] == ["unknown"] * 4


def test_classify_plate__hyphen_ignored():
    assert m.classify_plate("AB-12-CDE") == "current"


def test_normalize_plate__current():
    assert m.normalize_plate("ab12-cde") == "AB12 CDE"


def test_normalize_plate__prefix():
    assert m.normalize_plate("a 123 bcd") == "A123 BCD"


def test_normalize_plate__short_prefix():
    assert m.normalize_plate("a1bcd") == "A1 BCD"


def test_normalize_plate__unknown_is_compact_upper_case():
    assert m.normalize_plate("xx 9 yy") == "XX9YY"


def test_plate_year__march_numbers():
    assert (m.plate_year("AB12 CDE"), m.plate_year("AB00 CDE")) == (2012, 2000)


def test_plate_year__september_numbers():
    assert (m.plate_year("xy62zzz"), m.plate_year("AB99 CDE")) == (2012, 2049)


def test_plate_year__number_49_is_march_series():
    assert m.plate_year("AB49 CDE") == 2049


def test_plate_year__number_50_starts_the_september_series():
    assert m.plate_year("AB50 CDE") == 2000


def test_plate_year__not_current_raises():
    with pytest.raises(ValueError):
        m.plate_year("A123 BCD")


def test_next_serial__simple_increment():
    assert m.next_serial("AB19") == "AB20"


def test_next_serial__carry_across_letter_and_digits():
    assert m.next_serial("AZ99") == "BA00"


def test_next_serial__letter_in_last_place():
    assert (m.next_serial("7A"), m.next_serial("7Z")) == ("7B", "8A")


def test_next_serial__overflow_raises():
    with pytest.raises(OverflowError):
        m.next_serial("Z9")


def test_next_serial__bad_input_raises():
    for bad in ("", "ab12", "A-1"):
        with pytest.raises(ValueError):
            m.next_serial(bad)
