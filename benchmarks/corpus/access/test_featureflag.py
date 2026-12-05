import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.access.featureflag"))

import pytest


def test_bucket_for__wraps():
    assert m.bucket_for(250) == 50


def test_bucket_for__negative():
    assert m.bucket_for(-101) == 99


def test_bucket_for__custom_bucket_count():
    assert m.bucket_for(17, buckets=10) == 7


def test_bucket_for__zero_buckets_raises():
    with pytest.raises(ValueError):
        m.bucket_for(5, buckets=0)


def test_in_rollout__last_included_bucket():
    assert m.in_rollout(24, 25) is True


def test_in_rollout__first_excluded_bucket():
    assert m.in_rollout(25, 25) is False


def test_in_rollout__zero_percent():
    assert m.in_rollout(0, 0) is False


def test_in_rollout__full_rollout():
    assert m.in_rollout(99, 100) is True


def test_resolve_flag__forced_on_overrides_percent():
    assert m.resolve_flag(90, 10, forced_on=True) is True


def test_resolve_flag__forced_off_overrides_percent():
    assert m.resolve_flag(1, 50, forced_off=True) is False


def test_resolve_flag__off_beats_on():
    assert m.resolve_flag(1, 50, forced_on=True, forced_off=True) is False


def test_resolve_flag__falls_back_to_percent():
    assert (m.resolve_flag(5, 10), m.resolve_flag(15, 10)) == (True, False)


def test_ramp_percent__before_start():
    assert m.ramp_percent(100, 200, 50, 60) == 0


def test_ramp_percent__midway():
    assert m.ramp_percent(0, 100, 50, 40) == 20


def test_ramp_percent__rounds_down():
    assert m.ramp_percent(0, 3, 1, 10) == 3


def test_ramp_percent__after_end():
    assert m.ramp_percent(0, 100, 100, 40) == 40


def test_ramp_percent__bad_range_raises():
    with pytest.raises(ValueError):
        m.ramp_percent(10, 10, 10, 50)
