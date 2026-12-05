import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.sample.postal"))

import pytest


def test_is_valid_postcode__with_space():
    assert m.is_valid_postcode("1012 AB") is True


def test_is_valid_postcode__leading_zero():
    assert m.is_valid_postcode("0123 AB") is False


def test_is_valid_postcode__reserved_letters():
    assert m.is_valid_postcode("1012 SS") is False


def test_is_valid_postcode__surrounding_whitespace():
    assert m.is_valid_postcode("  1012ab ") is True


def test_normalize_postcode__no_space():
    assert m.normalize_postcode("2511cv") == "2511 CV"


def test_normalize_postcode__leading_whitespace():
    assert m.normalize_postcode(" 2511 cv\n") == "2511 CV"


def test_normalize_postcode__already_standard():
    assert m.normalize_postcode("9999 ZZ") == "9999 ZZ"


def test_normalize_postcode__invalid_raises():
    with pytest.raises(ValueError):
        m.normalize_postcode("0123 AB")


def test_region_of__west_and_centre():
    assert (m.region_of("1012 AB"), m.region_of("4000 AA")) == ("west", "centre")


def test_region_of__south():
    assert m.region_of("6211 AB") == "south"


def test_region_of__whitespace_ignored():
    assert m.region_of(" 7001 AB ") == "north-east"


def test_region_of__invalid_raises():
    with pytest.raises(ValueError):
        m.region_of("hello")


def test_zone_distance__same_digits():
    assert m.zone_distance("2511 CV", "2511 AB") == 0


def test_zone_distance__last_digit_differs():
    assert m.zone_distance("2511 CV", "2512 CV") == 1


def test_zone_distance__middle_digits_differ():
    assert (m.zone_distance("2511 CV", "2531 CV"), m.zone_distance("2511 CV", "2611 CV")) == (2, 3)


def test_zone_distance__invalid_raises():
    with pytest.raises(ValueError):
        m.zone_distance("2511 CV", "xx")
