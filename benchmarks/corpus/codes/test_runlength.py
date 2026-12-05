import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.codes.runlength"))

import pytest


def test_rle_encode__basic():
    assert m.rle_encode("aaabcc") == "3a1b2c"


def test_rle_encode__empty():
    assert m.rle_encode("") == ""


def test_rle_encode__run_of_exactly_nine():
    assert m.rle_encode("k" * 9) == "9k"


def test_rle_encode__run_above_default_cap_is_split():
    assert m.rle_encode("k" * 12) == "9k3k"


def test_rle_encode__custom_cap_splits_with_short_rest_last():
    assert m.rle_encode("xxxxx", max_run=2) == "2x2x1x"


def test_rle_encode__digit_in_text_raises():
    with pytest.raises(ValueError):
        m.rle_encode("ab1")


def test_rle_encode__bad_cap_raises():
    for bad in (0, 10):
        with pytest.raises(ValueError):
            m.rle_encode("aa", max_run=bad)


def test_rle_decode__basic():
    assert m.rle_decode("3a1b2c") == "aaabcc"


def test_rle_decode__split_runs_join_up():
    assert m.rle_decode("9k3k") == "k" * 12


def test_rle_decode__empty():
    assert m.rle_decode("") == ""


def test_rle_decode__odd_length_raises():
    with pytest.raises(ValueError):
        m.rle_decode("3a1")


def test_rle_decode__zero_count_and_digit_char_raise():
    for bad in ("0a", "a3", "33"):
        with pytest.raises(ValueError):
            m.rle_decode(bad)


def test_longest_run__middle_run():
    assert m.longest_run("aabbbcc") == ("b", 3)


def test_longest_run__tie_goes_to_first():
    assert m.longest_run("xxyyzz") == ("x", 2)


def test_longest_run__empty():
    assert m.longest_run("") == ("", 0)


def test_longest_run__case_sensitive():
    assert m.longest_run("aAaA") == ("a", 1)


def test_encoding_saves_space__long_runs():
    assert m.encoding_saves_space("aaaaab") is True


def test_encoding_saves_space__equal_length_is_false():
    assert m.encoding_saves_space("aabb") is False


def test_encoding_saves_space__no_runs_and_empty():
    assert (m.encoding_saves_space("abc"), m.encoding_saves_space("")) == (False, False)


def test_encoding_saves_space__digit_raises():
    with pytest.raises(ValueError):
        m.encoding_saves_space("a9")
