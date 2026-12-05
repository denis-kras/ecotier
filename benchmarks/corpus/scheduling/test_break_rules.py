import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scheduling.break_rules"))

import pytest


def test_required_break__short_shift():
    assert m.required_break(240) == 0


def test_required_break__boundary_300():
    assert m.required_break(300) == 0


def test_required_break__just_over_300():
    assert m.required_break(301) == 30


def test_required_break__boundary_480():
    assert m.required_break(480) == 30


def test_required_break__long_shift():
    assert m.required_break(481) == 45


def test_required_break__negative_raises():
    with pytest.raises(ValueError):
        m.required_break(-1)


def test_break_is_compliant__middle():
    assert m.break_is_compliant(480, 1020, 720, 750) is True


def test_break_is_compliant__too_early():
    assert m.break_is_compliant(480, 1020, 500, 530) is False


def test_break_is_compliant__exactly_margin_both_ends():
    assert m.break_is_compliant(480, 1020, 540, 960) is True


def test_break_is_compliant__too_late_custom_margin():
    assert m.break_is_compliant(480, 1020, 900, 930, margin=120) is False


def test_break_is_compliant__zero_length_break():
    assert m.break_is_compliant(480, 1020, 700, 700) is False


def test_break_is_compliant__bad_shift_raises():
    with pytest.raises(ValueError):
        m.break_is_compliant(600, 600, 610, 620)


def test_paid_minutes__short_break_paid():
    assert m.paid_minutes(480, 15) == 480


def test_paid_minutes__boundary_free_limit():
    assert m.paid_minutes(480, 20) == 480


def test_paid_minutes__long_break_deducted_in_full():
    assert m.paid_minutes(480, 30) == 450


def test_paid_minutes__custom_limit():
    assert m.paid_minutes(480, 45, free_limit=30) == 435


def test_paid_minutes__never_negative():
    assert m.paid_minutes(20, 60) == 0


def test_longest_stretch__no_breaks():
    assert m.longest_stretch(480, 600, []) == 120


def test_longest_stretch__one_break():
    assert m.longest_stretch(480, 1020, [(720, 750)]) == 270


def test_longest_stretch__unsorted_breaks():
    assert m.longest_stretch(480, 1020, [(900, 920), (600, 630)]) == 270


def test_longest_stretch__first_piece_longest():
    assert m.longest_stretch(480, 700, [(660, 680)]) == 180
