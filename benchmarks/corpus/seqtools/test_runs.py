import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.seqtools.runs"))

import pytest


def test_rle_encode__separate_runs_of_same_item():
    assert m.rle_encode([1, 1, 2, 1]) == [(1, 2), (2, 1), (1, 1)]


def test_rle_encode__single_item():
    assert m.rle_encode(["z"]) == [("z", 1)]


def test_rle_encode__empty():
    assert m.rle_encode([]) == []


def test_rle_decode__round_trip():
    data = ["a", "a", "b", "c", "c", "c"]
    assert m.rle_decode(m.rle_encode(data)) == data


def test_rle_decode__zero_count_skipped():
    assert m.rle_decode([("a", 0), ("b", 2)]) == ["b", "b"]


def test_rle_decode__negative_count_raises():
    with pytest.raises(ValueError):
        m.rle_decode([("a", -1)])


def test_longest_run__clear_winner():
    assert m.longest_run(["a", "b", "b", "b", "a", "a"]) == ("b", 3)


def test_longest_run__tie_reports_earliest():
    assert m.longest_run([1, 1, 2, 2, 3]) == (1, 2)


def test_longest_run__tie_at_end_ignored():
    assert m.longest_run([5, 5, 6, 7, 7]) == (5, 2)


def test_longest_run__empty_is_none():
    assert m.longest_run([]) is None


def test_longest_run__single_item():
    assert m.longest_run([9]) == (9, 1)


def test_rle_text__basic():
    assert m.rle_text("wwwwbb") == "4w2b"


def test_rle_text__ten_or_more():
    assert m.rle_text("a" * 12) == "12a"


def test_rle_text__digit_raises():
    with pytest.raises(ValueError):
        m.rle_text("a1")
