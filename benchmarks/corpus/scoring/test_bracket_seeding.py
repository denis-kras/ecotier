import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scoring.bracket_seeding"))

import pytest


def test_bracket_size__just_over_power():
    assert m.bracket_size(17) == 32


def test_bracket_size__exact_power():
    assert m.bracket_size(16) == 16


def test_bracket_size__two():
    assert m.bracket_size(2) == 2


def test_bracket_size__one_raises():
    with pytest.raises(ValueError):
        m.bracket_size(1)


def test_bye_count__odd_field():
    assert m.bye_count(11) == 5


def test_bye_count__full_bracket_has_none():
    assert m.bye_count(8) == 0


def test_bye_count__explicit_size():
    assert m.bye_count(6, size=16) == 10


def test_bye_count__single_entrant_raises():
    with pytest.raises(ValueError):
        m.bye_count(1)


def test_first_round_pairs__eight():
    assert m.first_round_pairs(8) == [(1, 8), (2, 7), (3, 6), (4, 5)]


def test_first_round_pairs__better_seed_first():
    assert all(a < b for a, b in m.first_round_pairs(16))


def test_first_round_pairs__not_power_raises():
    with pytest.raises(ValueError):
        m.first_round_pairs(6)


def test_round_count__two_entrants():
    assert m.round_count(2) == 1


def test_round_count__sixteen():
    assert m.round_count(16) == 4


def test_round_count__seventeen_needs_five():
    assert m.round_count(17) == 5


def test_round_count__nine():
    assert m.round_count(9) == 4
