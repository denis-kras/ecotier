import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.taxrules.allowances"))

import pytest


def test_personal_allowance__below_taper():
    assert m.personal_allowance(8000000, 1000000, 10000000, 20) == 1000000


def test_personal_allowance__at_taper_start():
    assert m.personal_allowance(10000000, 1000000, 10000000, 20) == 1000000


def test_personal_allowance__partial_reduction():
    assert m.personal_allowance(12000000, 1000000, 10000000, 20) == 600000


def test_personal_allowance__never_negative():
    assert m.personal_allowance(50000000, 1000000, 10000000, 20) == 0


def test_personal_allowance__reduction_rounds_down():
    assert m.personal_allowance(1003, 100, 1000, 50) == 99


def test_taxable_income__plain():
    assert m.taxable_income(2000000, 500000) == 1500000


def test_taxable_income__equal_is_zero():
    assert m.taxable_income(700000, 700000) == 0


def test_taxable_income__allowance_larger():
    assert m.taxable_income(100, 99999) == 0


def test_taxable_income__negative_raises():
    with pytest.raises(ValueError):
        m.taxable_income(-1, 0)


def test_child_allowance__few_children():
    assert m.child_allowance(3, 50000) == 150000


def test_child_allowance__default_limit_reached():
    assert m.child_allowance(4, 50000) == 200000


def test_child_allowance__default_limit_caps_extra_children():
    assert m.child_allowance(7, 50000) == 200000


def test_child_allowance__explicit_limit():
    assert m.child_allowance(5, 50000, max_children=2) == 100000


def test_child_allowance__negative_raises():
    with pytest.raises(ValueError):
        m.child_allowance(-1, 50000)


def test_age_supplement__exact_age_qualifies():
    assert m.age_supplement(65, 90000) == 90000


def test_age_supplement__one_year_younger():
    assert m.age_supplement(64, 90000) == 0


def test_age_supplement__custom_age():
    assert m.age_supplement(75, 90000, from_age=80) == 0
    assert m.age_supplement(80, 90000, from_age=80) == 90000
