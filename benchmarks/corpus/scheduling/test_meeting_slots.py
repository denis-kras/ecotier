import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scheduling.meeting_slots"))

import pytest


def test_candidate_starts__explicit_step():
    assert m.candidate_starts(540, 660, 60, 30) == [540, 570, 600]


def test_candidate_starts__default_step_is_30():
    assert m.candidate_starts(540, 660, 30) == [540, 570, 600, 630]


def test_candidate_starts__too_short_day():
    assert m.candidate_starts(540, 570, 60, 15) == []


def test_candidate_starts__ends_exactly_at_day_end():
    assert m.candidate_starts(540, 600, 60, 20) == [540]


def test_candidate_starts__bad_duration_raises():
    with pytest.raises(ValueError):
        m.candidate_starts(540, 660, 0, 30)


def test_slot_fits__empty_busy():
    assert m.slot_fits([], 600, 30) is True


def test_slot_fits__touching_is_fine():
    assert m.slot_fits([(600, 660)], 660, 30) is True


def test_slot_fits__overlap():
    assert m.slot_fits([(600, 660)], 650, 30) is False


def test_slot_fits__buffer_blocks():
    assert m.slot_fits([(600, 660)], 660, 30, buffer=10) is False


def test_slot_fits__buffer_exactly_met():
    assert m.slot_fits([(600, 660)], 670, 30, buffer=10) is True


def test_first_common_slot__two_people():
    assert m.first_common_slot([[(540, 600)], [(600, 660)]], 540, 720, 60) == 660


def test_first_common_slot__nobody_busy():
    assert m.first_common_slot([[], []], 540, 720, 60) == 540


def test_first_common_slot__none_available():
    assert m.first_common_slot([[(540, 720)]], 540, 720, 60) is None


def test_first_common_slot__custom_step():
    assert m.first_common_slot([[(540, 560)]], 540, 720, 30, step=10) == 560


def test_free_people__sorted_names():
    busy = {"cy": [], "al": [(0, 10)], "bo": [(600, 700)]}
    assert m.free_people(busy, 650, 30) == ["al", "cy"]


def test_free_people__touching_is_free():
    assert m.free_people({"bo": [(600, 650)]}, 650, 30) == ["bo"]


def test_free_people__nobody_free():
    assert m.free_people({"bo": [(600, 700)]}, 650, 30) == []
