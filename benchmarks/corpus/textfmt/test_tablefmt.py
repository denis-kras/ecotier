import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.textfmt.tablefmt"))

import pytest


def test_align_cell__left_by_default():
    assert m.align_cell("ab", 4) == "ab  "


def test_align_cell__right():
    assert m.align_cell("ab", 4, "right") == "  ab"


def test_align_cell__center_even():
    assert m.align_cell("ab", 6, "center") == "  ab  "


def test_align_cell__center_odd_extra_on_left():
    assert m.align_cell("ab", 5, "center") == "  ab "


def test_align_cell__too_long_unchanged():
    assert m.align_cell("abcdef", 3, "right") == "abcdef"


def test_align_cell__unknown_alignment_raises():
    with pytest.raises(ValueError):
        m.align_cell("a", 3, "middle")


def test_column_widths__mixed_cells():
    assert m.column_widths([["id", "name"], [100, "Bo"]]) == [3, 4]


def test_column_widths__ragged_rows():
    assert m.column_widths([["a"], ["bb", "c", "dddd"]]) == [2, 1, 4]


def test_column_widths__no_rows():
    assert m.column_widths([]) == []


def test_render_rows__right_and_left():
    assert m.render_rows([["id", "name"], ["7", "Bo"]], ["right"]) == "id  name\n 7  Bo"


def test_render_rows__trailing_spaces_removed():
    assert m.render_rows([["a", "b"], ["ccc", ""]]) == "a    b\nccc"


def test_render_rows__short_row_filled():
    assert m.render_rows([["a", "b"], ["c"]], gap=1) == "a b\nc"


def test_render_rows__no_rows():
    assert m.render_rows([]) == ""


def test_rule_line__two_columns():
    assert m.rule_line([2, 4]) == "--  ----"


def test_rule_line__custom_char_and_gap():
    assert m.rule_line([1, 2], gap=1, char="=") == "= =="


def test_rule_line__no_columns():
    assert m.rule_line([]) == ""


def test_rule_line__bad_char_raises():
    with pytest.raises(ValueError):
        m.rule_line([2], char="--")
