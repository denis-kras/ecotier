import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scoring.win_streaks"))

import pytest


def test_current_streak__losses():
    assert m.current_streak("WWLL") == ("L", 2)


def test_current_streak__single_game():
    assert m.current_streak("D") == ("D", 1)


def test_current_streak__whole_string():
    assert m.current_streak("WWWW") == ("W", 4)


def test_current_streak__bad_letter_raises():
    with pytest.raises(ValueError):
        m.current_streak("WX")


def test_longest_win_streak__draw_breaks_run():
    assert m.longest_win_streak("WWDWW") == 2


def test_longest_win_streak__earlier_run_is_longest():
    assert m.longest_win_streak("WWWLW") == 3


def test_longest_win_streak__empty():
    assert m.longest_win_streak("") == 0


def test_unbeaten_run__draws_continue():
    assert m.unbeaten_run("LDDW") == 3


def test_unbeaten_run__never_lost():
    assert m.unbeaten_run("WDW") == 3


def test_unbeaten_run__empty():
    assert m.unbeaten_run("") == 0


def test_streak_bonus__three_wins():
    assert m.streak_bonus(3) == 10


def test_streak_bonus__four_wins_custom_step():
    assert m.streak_bonus(4, step=15) == 30


def test_streak_bonus__capped():
    assert m.streak_bonus(20) == 50


def test_streak_bonus__custom_cap():
    assert m.streak_bonus(8, 10, 30) == 30


def test_streak_bonus__short_streak():
    assert m.streak_bonus(1) == 0
