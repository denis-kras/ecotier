import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scoring.penalty_clock"))

import pytest


def test_penalty_minutes__mixed():
    assert m.penalty_minutes(3, 2, 1) == 26


def test_penalty_minutes__none():
    assert m.penalty_minutes(0, 0) == 0


def test_penalty_minutes__negative_raises():
    with pytest.raises(ValueError):
        m.penalty_minutes(1, -1)


def test_penalty_seconds_left__partway():
    assert m.penalty_seconds_left(2, 30) == 90


def test_penalty_seconds_left__major_unaffected_by_goal():
    assert m.penalty_seconds_left(5, 100, goal_against=True) == 200


def test_penalty_seconds_left__minor_ended_by_goal():
    assert m.penalty_seconds_left(2, 10, goal_against=True) == 0


def test_penalty_seconds_left__never_negative():
    assert m.penalty_seconds_left(2, 500) == 0


def test_penalty_seconds_left__full_length_unserved():
    assert m.penalty_seconds_left(5, 0) == 300


def test_fair_play_points__weights():
    assert m.fair_play_points(2, 1, 1) == 9


def test_fair_play_points__only_reds():
    assert m.fair_play_points(0, 0, 3) == 12


def test_fair_play_points__only_second_yellows():
    assert m.fair_play_points(0, 2, 0) == 6


def test_accumulated_bans__exact_threshold():
    assert m.accumulated_bans(5) == 1


def test_accumulated_bans__custom_threshold():
    assert m.accumulated_bans(10, threshold=3) == 3


def test_accumulated_bans__bad_threshold_raises():
    with pytest.raises(ValueError):
        m.accumulated_bans(5, threshold=0)
