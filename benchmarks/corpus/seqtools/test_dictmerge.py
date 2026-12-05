import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.seqtools.dictmerge"))

import pytest


def test_deep_merge__nested_values_merge():
    assert m.deep_merge({"a": {"x": 1, "y": 2}}, {"a": {"y": 9, "z": 3}}) == {"a": {"x": 1, "y": 9, "z": 3}}


def test_deep_merge__none_overrides():
    assert m.deep_merge({"a": 1}, {"a": None}) == {"a": None}


def test_deep_merge__inputs_unchanged():
    base = {"a": {"x": 1}}
    m.deep_merge(base, {"a": {"x": 2}})
    assert base == {"a": {"x": 1}}


def test_deep_merge__key_order():
    assert list(m.deep_merge({"b": 1, "a": 2}, {"c": 3, "a": 4})) == ["b", "a", "c"]


def test_diff_dicts__all_three_kinds():
    result = m.diff_dicts({"a": 1, "b": 2, "c": 3}, {"b": 2, "c": 4, "d": 5})
    assert result == {"added": {"d": 5}, "removed": {"a": 1}, "changed": {"c": (3, 4)}}


def test_diff_dicts__equal_dicts():
    assert m.diff_dicts({"a": 1}, {"a": 1}) == {"added": {}, "removed": {}, "changed": {}}


def test_diff_dicts__from_empty():
    assert m.diff_dicts({}, {"a": 1})["added"] == {"a": 1}


def test_pick_keys__follows_key_order():
    assert list(m.pick_keys({"a": 1, "b": 2, "c": 3}, ["c", "a"])) == ["c", "a"]


def test_pick_keys__missing_skipped():
    assert m.pick_keys({"a": 1}, ["a", "q"]) == {"a": 1}


def test_pick_keys__duplicate_keys_once():
    assert m.pick_keys({"a": 1}, ["a", "a"]) == {"a": 1}


def test_invert_dict__simple():
    assert m.invert_dict({"a": 1, "b": 2}) == {1: "a", 2: "b"}


def test_invert_dict__shared_value_keeps_first():
    assert m.invert_dict({"a": 1, "b": 1, "c": 2}) == {1: "a", 2: "c"}


def test_invert_dict__three_way_tie():
    assert m.invert_dict({"x": "v", "y": "v", "z": "v"}) == {"v": "x"}


def test_invert_dict__empty():
    assert m.invert_dict({}) == {}
