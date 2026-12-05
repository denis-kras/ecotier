import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scoring.league_table"))

import pytest


def test_table_points__default_win_value():
    assert m.table_points(3, 2) == 11


def test_table_points__no_games():
    assert m.table_points(0, 0) == 0


def test_table_points__draws_only():
    assert m.table_points(0, 7, win_value=3) == 7


def test_table_points__negative_raises():
    with pytest.raises(ValueError):
        m.table_points(-1, 0)


def test_points_after_deduction__normal():
    assert m.points_after_deduction(20, 6) == 14


def test_points_after_deduction__floor_at_zero():
    assert m.points_after_deduction(3, 10) == 0


def test_points_after_deduction__exactly_all():
    assert m.points_after_deduction(6, 6) == 0


def test_points_after_deduction__zero_deduction():
    assert m.points_after_deduction(6, 0) == 6


def test_standings_order__points_first():
    rows = [("A", 10, 9, 9), ("B", 12, -4, 2)]
    assert m.standings_order(rows) == ["B", "A"]


def test_standings_order__goals_for_third():
    rows = [("A", 10, 3, 8), ("B", 10, 3, 11)]
    assert m.standings_order(rows) == ["B", "A"]


def test_standings_order__name_breaks_final_tie():
    rows = [("Zeta", 10, 3, 8), ("Alpha", 10, 3, 8), ("Mid", 10, 3, 8)]
    assert m.standings_order(rows) == ["Alpha", "Mid", "Zeta"]


def test_standings_order__input_unchanged():
    rows = [("B", 1, 0, 0), ("A", 2, 0, 0)]
    m.standings_order(rows)
    assert rows[0][0] == "B"


def test_in_relegation_zone__first_relegated_place():
    assert m.in_relegation_zone(18, 20) is True


def test_in_relegation_zone__last_safe_place():
    assert m.in_relegation_zone(17, 20) is False


def test_in_relegation_zone__custom_spots():
    assert m.in_relegation_zone(19, 20, spots=2) is True


def test_in_relegation_zone__bad_position_raises():
    with pytest.raises(ValueError):
        m.in_relegation_zone(21, 20)
