import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scheduling.shift_overlap"))

import pytest


def test_overlap_minutes__partial():
    assert m.overlap_minutes(480, 720, 600, 840) == 120


def test_overlap_minutes__touching_is_zero():
    assert m.overlap_minutes(480, 600, 600, 720) == 0


def test_overlap_minutes__contained():
    assert m.overlap_minutes(480, 1020, 600, 660) == 60


def test_overlap_minutes__far_apart_not_negative():
    assert m.overlap_minutes(0, 60, 500, 560) == 0


def test_overlap_minutes__bad_shift_raises():
    with pytest.raises(ValueError):
        m.overlap_minutes(600, 600, 500, 700)


def test_shifts_clash__overlap():
    assert m.shifts_clash(480, 600, 590, 700) is True


def test_shifts_clash__touching_default_ok():
    assert m.shifts_clash(480, 600, 600, 720) is False


def test_shifts_clash__gap_equal_to_min_gap_ok():
    assert m.shifts_clash(480, 600, 615, 720, min_gap=15) is False


def test_shifts_clash__gap_below_min_gap():
    assert m.shifts_clash(480, 600, 610, 720, min_gap=15) is True


def test_shifts_clash__order_does_not_matter():
    assert m.shifts_clash(610, 720, 480, 600, min_gap=15) is True


def test_merge_shifts__overlapping():
    assert m.merge_shifts([(600, 720), (480, 660)]) == [(480, 720)]


def test_merge_shifts__touching_are_joined():
    assert m.merge_shifts([(480, 600), (600, 720)]) == [(480, 720)]


def test_merge_shifts__disjoint_sorted():
    assert m.merge_shifts([(900, 960), (480, 540)]) == [(480, 540), (900, 960)]


def test_merge_shifts__empty():
    assert m.merge_shifts([]) == []


def test_merge_shifts__input_not_modified():
    data = [(600, 720), (480, 660)]
    m.merge_shifts(data)
    assert data == [(600, 720), (480, 660)]


def test_merge_shifts__contained_shift():
    assert m.merge_shifts([(480, 1020), (600, 660)]) == [(480, 1020)]


def test_total_cover__overlap_counted_once():
    assert m.total_cover([(480, 600), (540, 660)]) == 180


def test_total_cover__disjoint_adds():
    assert m.total_cover([(480, 540), (600, 660)]) == 120


def test_total_cover__empty():
    assert m.total_cover([]) == 0


def test_total_cover__touching():
    assert m.total_cover([(480, 540), (540, 600)]) == 120
