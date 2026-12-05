import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.statskit.sampling"))

import pytest


def test_every_nth__from_start():
    assert m.every_nth([10, 20, 30, 40, 50], 2) == [10, 30, 50]


def test_every_nth__with_offset():
    assert m.every_nth([10, 20, 30, 40, 50], 2, 1) == [20, 40]


def test_every_nth__step_one_is_copy():
    assert m.every_nth([1, 2, 3], 1) == [1, 2, 3]


def test_every_nth__offset_past_end():
    assert m.every_nth([1, 2, 3], 2, 5) == []


def test_every_nth__zero_step_raises():
    with pytest.raises(ValueError):
        m.every_nth([1, 2], 0)


def test_systematic_sample__spread():
    assert m.systematic_sample(list(range(10)), 4) == [0, 2, 5, 7]


def test_systematic_sample__take_all():
    assert m.systematic_sample(["x", "y"], 2) == ["x", "y"]


def test_systematic_sample__zero():
    assert m.systematic_sample([1, 2, 3], 0) == []


def test_systematic_sample__too_many_raises():
    with pytest.raises(ValueError):
        m.systematic_sample([1], 2)


def test_stratified_take__two_groups():
    assert m.stratified_take([1, 2, 3, 4, 5], "aabab", 2) == [1, 2, 3, 5]


def test_stratified_take__zero_per_group():
    assert m.stratified_take([1, 2], "aa", 0) == []


def test_stratified_take__small_group_keeps_all():
    assert m.stratified_take([1, 2, 3], "abb", 5) == [1, 2, 3]


def test_stratified_take__length_difference_raises():
    with pytest.raises(ValueError):
        m.stratified_take([1, 2], "a", 1)


def test_head_tail_sample__even():
    assert m.head_tail_sample(list(range(10)), 4) == [0, 1, 8, 9]


def test_head_tail_sample__odd_extra_from_start():
    assert m.head_tail_sample(list(range(10)), 5) == [0, 1, 2, 8, 9]


def test_head_tail_sample__larger_than_list():
    assert m.head_tail_sample([1, 2, 3], 5) == [1, 2, 3]


def test_head_tail_sample__one_item():
    assert m.head_tail_sample([4, 5, 6], 1) == [4]
