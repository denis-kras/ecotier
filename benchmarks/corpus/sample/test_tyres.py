import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.sample.tyres"))

import pytest


def test_parse_tyre__plain():
    assert m.parse_tyre("195/65R15") == (195, 65, 15)


def test_parse_tyre__lower_case_r():
    assert m.parse_tyre("205/55r16") == (205, 55, 16)


def test_parse_tyre__surrounding_whitespace():
    assert m.parse_tyre("\t225/45R17\n") == (225, 45, 17)


def test_parse_tyre__bad_shape_raises():
    with pytest.raises(ValueError):
        m.parse_tyre("205/55R1")


def test_sidewall_mm__below_half():
    assert m.sidewall_mm(225, 45) == 101


def test_sidewall_mm__above_half():
    assert m.sidewall_mm(205, 55) == 113


def test_sidewall_mm__exactly_half_rounds_up():
    assert m.sidewall_mm(210, 55) == 116


def test_sidewall_mm__exact_value():
    assert m.sidewall_mm(200, 50) == 100


def test_overall_diameter_mm__typical():
    assert m.overall_diameter_mm(205, 55, 16) == 632


def test_overall_diameter_mm__half_rounds_up():
    assert m.overall_diameter_mm(195, 65, 15) == 635


def test_overall_diameter_mm__larger_rim():
    assert m.overall_diameter_mm(225, 45, 17) == 634


def test_max_speed_kmh__known_letter():
    assert m.max_speed_kmh("H") == 210


def test_max_speed_kmh__lower_case():
    assert m.max_speed_kmh("v") == 240


def test_max_speed_kmh__whitespace():
    assert m.max_speed_kmh(" T ") == 190


def test_max_speed_kmh__unknown_is_none():
    assert m.max_speed_kmh("Z") is None
