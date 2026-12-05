import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.warehouse.picklist"))

import pytest


def test_sort_pick_lines__odd_aisles_ascend():
    lines = [(3, 2, "B", 1), (1, 5, "A", 2), (1, 1, "C", 4)]
    assert m.sort_pick_lines(lines) == [(1, 1, "C", 4), (1, 5, "A", 2), (3, 2, "B", 1)]


def test_sort_pick_lines__even_aisle_descends():
    lines = [(2, 1, "A", 1), (2, 7, "B", 1), (2, 4, "C", 1)]
    assert [x[1] for x in m.sort_pick_lines(lines)] == [7, 4, 1]


def test_sort_pick_lines__aisles_in_order():
    lines = [(2, 3, "A", 1), (1, 9, "B", 1), (3, 1, "C", 1)]
    assert [x[0] for x in m.sort_pick_lines(lines)] == [1, 2, 3]


def test_sort_pick_lines__same_bay_keeps_order():
    lines = [(1, 2, "Y", 1), (1, 2, "X", 1)]
    assert [x[2] for x in m.sort_pick_lines(lines)] == ["Y", "X"]


def test_sort_pick_lines__empty():
    assert m.sort_pick_lines([]) == []


def test_merge_lines__adds_quantities():
    assert m.merge_lines([("A", 2), ("B", 1), ("A", 3)]) == [("A", 5), ("B", 1)]


def test_merge_lines__first_appearance_order():
    assert m.merge_lines([("Z", 1), ("A", 1), ("Z", 1)]) == [("Z", 2), ("A", 1)]


def test_merge_lines__empty():
    assert m.merge_lines([]) == []


def test_split_batches__uneven_last():
    assert m.split_batches([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]


def test_split_batches__exact_multiple():
    assert m.split_batches([1, 2, 3, 4], 2) == [[1, 2], [3, 4]]


def test_split_batches__empty():
    assert m.split_batches([], 3) == []


def test_split_batches__zero_raises():
    with pytest.raises(ValueError):
        m.split_batches([1], 0)


def test_short_picks__equal_is_not_short():
    assert m.short_picks([("A", 5), ("B", 2)], {"A": 4, "B": 2}) == ["A"]


def test_short_picks__missing_sku_is_short():
    assert m.short_picks([("Z", 1)], {}) == ["Z"]


def test_short_picks__sorted_and_unique():
    lines = [("C", 5), ("A", 5), ("C", 6)]
    assert m.short_picks(lines, {"A": 1, "C": 1}) == ["A", "C"]
