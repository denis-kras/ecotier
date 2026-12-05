import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.sample.grading"))

import pytest


def test_percentage__exact():
    assert m.percentage(17, 20) == 85


def test_percentage__rounds_down_below_half():
    assert m.percentage(1, 3) == 33


def test_percentage__halfway_rounds_up():
    assert m.percentage(1, 8) == 13


def test_percentage__zero_max_raises():
    with pytest.raises(ValueError):
        m.percentage(0, 0)


def test_percentage__points_above_max_raise():
    with pytest.raises(ValueError):
        m.percentage(21, 20)


def test_letter_grade__a_boundary():
    assert m.letter_grade(90) == "A"


def test_letter_grade__just_below_b():
    assert m.letter_grade(79) == "C"


def test_letter_grade__d_and_f_boundary():
    assert (m.letter_grade(60), m.letter_grade(59)) == ("D", "F")


def test_letter_grade__full_marks_and_zero():
    assert (m.letter_grade(100), m.letter_grade(0)) == ("A", "F")


def test_passed__default_mark_boundary():
    assert m.passed(50) is True


def test_passed__above_default_but_below_55():
    assert m.passed(52) is True


def test_passed__just_below_default():
    assert m.passed(49) is False


def test_passed__custom_mark_boundary():
    assert m.passed(60, pass_mark=60) is True


def test_passed__custom_mark_fail():
    assert m.passed(59, pass_mark=60) is False


def test_rank_scores__ties_share_rank():
    assert m.rank_scores([90, 80, 80, 70]) == [1, 2, 2, 4]


def test_rank_scores__keeps_input_order():
    assert m.rank_scores([70, 90, 80]) == [3, 1, 2]


def test_rank_scores__empty():
    assert m.rank_scores([]) == []
