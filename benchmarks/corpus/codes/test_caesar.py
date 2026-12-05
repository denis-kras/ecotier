import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.codes.caesar"))

import pytest


def test_caesar_shift__forward_keeps_case_and_punctuation():
    assert m.caesar_shift("Hello, World", 3) == "Khoor, Zruog"


def test_caesar_shift__wraps_past_z():
    assert m.caesar_shift("xyz", 29) == "abc"


def test_caesar_shift__negative_moves_backwards():
    assert m.caesar_shift("abc", -1) == "zab"


def test_caesar_shift__negative_undoes_positive():
    assert m.caesar_shift(m.caesar_shift("Round Trip", 7), -7) == "Round Trip"


def test_caesar_shift__full_turn_and_zero_change_nothing():
    assert (m.caesar_shift("Ab", 26), m.caesar_shift("Ab", 0), m.caesar_shift("Ab", -52)) == ("Ab", "Ab", "Ab")


def test_caesar_shift__non_ascii_letters_untouched():
    assert m.caesar_shift("caf\u00e9 1", 1) == "dbg\u00e9 1"


def test_shift_between__simple():
    assert m.shift_between("c", "f") == 3


def test_shift_between__wraps_and_ignores_case():
    assert m.shift_between("Y", "b") == 3


def test_shift_between__same_letter_is_zero():
    assert m.shift_between("q", "Q") == 0


def test_shift_between__not_a_single_letter_raises():
    for first, second in (("ab", "c"), ("a", ""), ("1", "a")):
        with pytest.raises(ValueError):
            m.shift_between(first, second)


def test_atbash__mixed_case():
    assert m.atbash("Hello") == "Svool"


def test_atbash__ends_swap_and_other_characters_stay():
    assert m.atbash("a-Z!") == "z-A!"


def test_atbash__twice_is_identity():
    text = "The Quick Brown Fox, 42"
    assert m.atbash(m.atbash(text)) == text


def test_vigenere_encode__classic_example():
    assert m.vigenere_encode("attack at dawn", "lemon") == "lxfopv ef rnhr"


def test_vigenere_encode__case_kept_and_upper_key():
    assert m.vigenere_encode("Go!", "B") == "Hp!"


def test_vigenere_encode__key_not_used_up_by_punctuation():
    assert m.vigenere_encode("a b", "ab") == "a c"


def test_vigenere_encode__key_a_changes_nothing():
    assert m.vigenere_encode("Same text", "a") == "Same text"


def test_vigenere_encode__bad_key_raises():
    for bad in ("", "k3y", "a b"):
        with pytest.raises(ValueError):
            m.vigenere_encode("text", bad)
