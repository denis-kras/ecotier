import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.taxrules.depreciation"))

import pytest


def test_straight_line__even_split():
    assert m.straight_line(1200, 0, 4) == [300, 300, 300, 300]


def test_straight_line__remainder_goes_to_first_year():
    assert m.straight_line(100, 0, 3) == [34, 33, 33]


def test_straight_line__two_extra_cents_go_to_first_two_years():
    assert m.straight_line(1002, 0, 5) == [201, 201, 200, 200, 200]


def test_straight_line__single_year():
    assert m.straight_line(999, 99, 1) == [900]


def test_straight_line__bad_years_raises():
    with pytest.raises(ValueError):
        m.straight_line(100, 0, 0)


def test_declining_balance_schedule__two_years():
    assert m.declining_balance_schedule(100000, 10000, 2, 50) == [50000, 40000]


def test_declining_balance_schedule__salvage_floor_applies():
    assert m.declining_balance_schedule(1000, 800, 3, 50) == [200, 0, 0]


def test_declining_balance_schedule__rounds_down_and_last_year_takes_rest():
    assert m.declining_balance_schedule(1000, 0, 3, 33) == [330, 221, 449]


def test_book_value__mid_schedule():
    assert m.book_value(1000, [400, 300, 300], 1) == 600


def test_book_value__beyond_schedule():
    assert m.book_value(1000, [400, 300, 300], 9) == 0


def test_book_value__negative_year_raises():
    with pytest.raises(ValueError):
        m.book_value(1000, [500], -1)


def test_first_year_prorata__rounds_down():
    assert m.first_year_prorata(1000, 7) == 583


def test_first_year_prorata__one_month():
    assert m.first_year_prorata(12000, 1) == 1000


def test_first_year_prorata__bad_months_raises():
    with pytest.raises(ValueError):
        m.first_year_prorata(1000, 13)
