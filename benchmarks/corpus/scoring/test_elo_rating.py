import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scoring.elo_rating"))

import pytest


def test_expected_score__equal():
    assert m.expected_score(1800, 1800) == 0.5


def test_expected_score__underdog():
    assert m.expected_score(1500, 1900) == 0.091


def test_expected_score__sum_is_one():
    assert abs(m.expected_score(1600, 1400) + m.expected_score(1400, 1600) - 1) < 0.002


def test_k_factor__new_player_high_rating():
    assert m.k_factor(29, 2600) == 40


def test_k_factor__established_master():
    assert m.k_factor(30, 2400) == 10


def test_k_factor__established_regular():
    assert m.k_factor(30, 2399) == 20


def test_k_factor__newcomer():
    assert m.k_factor(0, 1200) == 40


def test_k_factor__negative_games_raise():
    with pytest.raises(ValueError):
        m.k_factor(-1, 1500)


def test_rating_change__win():
    assert m.rating_change(0.64, 1, 32) == 11


def test_rating_change__loss_truncates_toward_zero():
    assert m.rating_change(0.64, 0, 32) == -20


def test_rating_change__small_loss_truncates():
    assert m.rating_change(0.64, 0.5, 32) == -4


def test_rating_change__small_gain():
    assert m.rating_change(0.36, 0.5, 32) == 4


def test_performance_rating__perfect_score():
    assert m.performance_rating([1500, 1700], 2) == 2000


def test_performance_rating__half_rounds_up():
    assert m.performance_rating([1500], 0.5) == 1500


def test_performance_rating__empty_raises():
    with pytest.raises(ValueError):
        m.performance_rating([], 0)


def test_performance_rating__points_too_high_raise():
    with pytest.raises(ValueError):
        m.performance_rating([1500], 2)
