import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scoring.bowling_frames"))

import pytest


def test_classify_frame__strike_ignores_second():
    assert m.classify_frame(10, 5) == "strike"


def test_classify_frame__spare():
    assert m.classify_frame(0, 10) == "spare"


def test_classify_frame__open():
    assert m.classify_frame(4, 5) == "open"


def test_classify_frame__too_many_pins_raises():
    with pytest.raises(ValueError):
        m.classify_frame(6, 6)


def test_score_frame__strike_bonus():
    assert m.score_frame(10, 0, [10, 10]) == 30


def test_score_frame__spare_uses_one_roll():
    assert m.score_frame(5, 5, [3, 9]) == 13


def test_score_frame__open_no_bonus():
    assert m.score_frame(3, 4, [10, 10]) == 7


def test_score_frame__missing_rolls_count_zero():
    assert m.score_frame(10, 0, []) == 10


def test_tenth_frame_rolls__strike():
    assert m.tenth_frame_rolls(10, 10) == 3


def test_tenth_frame_rolls__spare():
    assert m.tenth_frame_rolls(6, 4) == 3


def test_tenth_frame_rolls__open():
    assert m.tenth_frame_rolls(6, 3) == 2


def test_tenth_frame_rolls__zero_zero():
    assert m.tenth_frame_rolls(0, 0) == 2


def test_tenth_frame_rolls__spare_from_zero():
    assert m.tenth_frame_rolls(0, 10) == 3


def test_running_total__basic():
    assert m.running_total([10, 5, 8]) == [10, 15, 23]


def test_running_total__empty():
    assert m.running_total([]) == []


def test_running_total__single():
    assert m.running_total([7]) == [7]
