import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.units.pacing"))

import pytest


def test_knots_to_kmh__ten_knots():
    assert m.knots_to_kmh(10) == 18.5


def test_knots_to_kmh__hundred_knots():
    assert m.knots_to_kmh(100) == 185.2


def test_knots_to_kmh__zero():
    assert m.knots_to_kmh(0) == 0.0


def test_knots_to_kmh__fractional():
    assert m.knots_to_kmh(2.5) == 4.6


def test_knots_to_kmh__negative_raises():
    with pytest.raises(ValueError):
        m.knots_to_kmh(-1)


def test_pace_to_speed_kmh__five_minutes():
    assert m.pace_to_speed_kmh("5:00") == 12.0


def test_pace_to_speed_kmh__rounds_two_decimals():
    assert m.pace_to_speed_kmh("6:30") == 9.23


def test_pace_to_speed_kmh__bad_text_raises():
    with pytest.raises(ValueError):
        m.pace_to_speed_kmh("5:5")


def test_pace_to_speed_kmh__sixty_seconds_raises():
    with pytest.raises(ValueError):
        m.pace_to_speed_kmh("4:60")


def test_split_time__mixed():
    assert m.split_time(3725) == "1:02:05"


def test_split_time__under_a_minute():
    assert m.split_time(59) == "0:00:59"


def test_split_time__hours_not_limited():
    assert m.split_time(100000) == "27:46:40"


def test_split_time__negative_raises():
    with pytest.raises(ValueError):
        m.split_time(-1)


def test_race_finish_seconds__ten_km():
    assert m.race_finish_seconds("5:00", 10) == 3000


def test_race_finish_seconds__marathon():
    assert m.race_finish_seconds("4:30", 42.195) == 11393


def test_race_finish_seconds__half_second_rounds_up():
    assert m.race_finish_seconds("5:01", 0.5) == 151


def test_race_finish_seconds__zero_distance_raises():
    with pytest.raises(ValueError):
        m.race_finish_seconds("5:00", 0)
