import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.geometry.screenfit"))

import pytest


def test_dp_to_px__double_density():
    assert m.dp_to_px(48, 320) == 96


def test_dp_to_px__baseline_default():
    assert m.dp_to_px(10) == 10


def test_dp_to_px__rounds_half_up():
    assert m.dp_to_px(1, 240) == 2
    assert m.dp_to_px(1, 400) == 3


def test_dp_to_px__rounds_down_below_half():
    assert m.dp_to_px(1, 200) == 1


def test_dp_to_px__bad_input_raises():
    with pytest.raises(ValueError):
        m.dp_to_px(-1)
    with pytest.raises(ValueError):
        m.dp_to_px(5, 0)


def test_center_offset__even_room():
    assert m.center_offset(100, 50, 40, 20) == (30, 15)


def test_center_offset__odd_room_rounds_down():
    assert m.center_offset(11, 11, 4, 4) == (3, 3)


def test_center_offset__larger_inner_is_negative():
    assert m.center_offset(10, 10, 14, 10) == (-2, 0)


def test_split_evenly__exact():
    assert m.split_evenly(12, 4) == [3, 3, 3, 3]


def test_split_evenly__leftover_goes_to_first():
    assert m.split_evenly(10, 3) == [4, 3, 3]


def test_split_evenly__two_leftover():
    assert m.split_evenly(11, 3) == [4, 4, 3]


def test_split_evenly__zero_total():
    assert m.split_evenly(0, 3) == [0, 0, 0]


def test_split_evenly__zero_count_raises():
    with pytest.raises(ValueError):
        m.split_evenly(5, 0)


def test_breakpoint_name__compact():
    assert m.breakpoint_name(599) == "compact"


def test_breakpoint_name__medium_lower_end():
    assert m.breakpoint_name(600) == "medium"


def test_breakpoint_name__expanded_lower_end():
    assert m.breakpoint_name(840) == "expanded"
    assert m.breakpoint_name(839) == "medium"


def test_breakpoint_name__negative_raises():
    with pytest.raises(ValueError):
        m.breakpoint_name(-1)
