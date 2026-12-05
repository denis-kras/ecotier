import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.textfmt.templating"))

import pytest


def test_render_template__fills_values():
    assert m.render_template("{a}-{b}", {"a": 1, "b": "x"}) == "1-x"


def test_render_template__unknown_left_unchanged():
    assert m.render_template("hi {who}!", {}) == "hi {who}!"


def test_render_template__mixed_known_and_unknown():
    assert m.render_template("{a} {b}", {"a": "1"}) == "1 {b}"


def test_render_template__escaped_braces():
    assert m.render_template("{{a}}", {"a": "x"}) == "{a}"


def test_render_template__repeated_name():
    assert m.render_template("{a}{a}", {"a": 2}) == "22"


def test_render_template__none_value_is_text():
    assert m.render_template("{a}", {"a": None}) == "None"


def test_placeholders__first_appearance_order():
    assert m.placeholders("{b} {a} {b}") == ["b", "a"]


def test_placeholders__escaped_ignored():
    assert m.placeholders("{{a}} {b}") == ["b"]


def test_placeholders__none():
    assert m.placeholders("plain text") == []


def test_missing_values__sorted():
    assert m.missing_values("{z} {a} {m}", {"m": 1}) == ["a", "z"]


def test_missing_values__none_value_not_missing():
    assert m.missing_values("{a}", {"a": None}) == []


def test_missing_values__duplicates_once():
    assert m.missing_values("{a}{a}", {}) == ["a"]


def test_fill_defaults__values_win():
    assert m.fill_defaults({"a": 1}, {"a": 9, "b": 2}) == {"a": 1, "b": 2}


def test_fill_defaults__none_uses_default():
    assert m.fill_defaults({"a": None}, {"a": 5}) == {"a": 5}


def test_fill_defaults__none_without_default_stays():
    assert m.fill_defaults({"a": None}, {}) == {"a": None}


def test_fill_defaults__inputs_not_modified():
    values, defaults = {"a": 1}, {"b": 2}
    m.fill_defaults(values, defaults)
    assert values == {"a": 1} and defaults == {"b": 2}
