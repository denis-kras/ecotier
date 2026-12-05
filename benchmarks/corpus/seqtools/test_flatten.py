import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.seqtools.flatten"))

import pytest


def test_flatten_list__tuples_are_opened():
    assert m.flatten_list([1, (2, [3])]) == [1, 2, 3]


def test_flatten_list__depth_zero_is_copy():
    assert m.flatten_list([1, [2]], depth=0) == [1, [2]]


def test_flatten_list__depth_two():
    assert m.flatten_list([1, [2, [3, [4]]]], depth=2) == [1, 2, 3, [4]]


def test_flatten_list__strings_kept_whole():
    assert m.flatten_list(["ab", ["cd"]]) == ["ab", "cd"]


def test_flatten_list__negative_depth_raises():
    with pytest.raises(ValueError):
        m.flatten_list([1], depth=-1)


def test_flatten_dict__empty_dict_kept_as_leaf():
    assert m.flatten_dict({"a": {}, "b": 1}) == {"a": {}, "b": 1}


def test_flatten_dict__nested_empty_dict_kept():
    assert m.flatten_dict({"a": {"b": {}}}) == {"a.b": {}}


def test_flatten_dict__custom_separator():
    assert m.flatten_dict({"a": {"b": {"c": 1}}}, sep="::") == {"a::b::c": 1}


def test_flatten_dict__non_string_keys():
    assert m.flatten_dict({1: {2: "x"}}) == {"1.2": "x"}


def test_unflatten_dict__basic():
    assert m.unflatten_dict({"a.b.c": 1, "a.d": 2}) == {"a": {"b": {"c": 1}, "d": 2}}


def test_unflatten_dict__round_trip():
    data = {"a": {"b": 1, "c": {"d": 2}}, "e": 3}
    assert m.unflatten_dict(m.flatten_dict(data)) == data


def test_unflatten_dict__empty_separator_raises():
    with pytest.raises(ValueError):
        m.unflatten_dict({"a": 1}, sep="")


def test_count_leaves__strings_and_none_count():
    assert m.count_leaves(["ab", None, [1]]) == 3


def test_count_leaves__empty_containers_add_zero():
    assert m.count_leaves([[], [[], [1]]]) == 1


def test_count_leaves__tuples():
    assert m.count_leaves((1, (2, 3))) == 3
