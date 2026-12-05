import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.access.lockout"))


def test_register_failure__counts_up():
    assert m.register_failure(2, 100, 160, 900) == 3


def test_register_failure__first_ever():
    assert m.register_failure(0, None, 50, 900) == 1


def test_register_failure__reset_at_exact_gap():
    assert m.register_failure(4, 100, 1000, 900) == 1


def test_register_failure__just_inside_gap():
    assert m.register_failure(4, 100, 999, 900) == 5


def test_lock_duration__below_threshold():
    assert m.lock_duration(4) == 0


def test_lock_duration__fifth_failure_is_base():
    assert m.lock_duration(5) == 30


def test_lock_duration__doubles():
    assert [m.lock_duration(n) for n in (6, 7, 8)] == [60, 120, 240]


def test_lock_duration__capped():
    assert m.lock_duration(40) == 3600


def test_lock_duration__custom_base_and_cap():
    assert (m.lock_duration(6, base_seconds=10), m.lock_duration(9, base_seconds=10, max_seconds=100)) == (20, 100)


def test_is_locked__before_end():
    assert m.is_locked(500, 499) is True


def test_is_locked__at_end_is_free():
    assert m.is_locked(500, 500) is False


def test_is_locked__never_locked():
    assert m.is_locked(None, 0) is False


def test_remaining_attempts__default_is_five():
    assert m.remaining_attempts(0) == 5


def test_remaining_attempts__partway_default():
    assert m.remaining_attempts(3) == 2


def test_remaining_attempts__floor_zero():
    assert m.remaining_attempts(12) == 0


def test_remaining_attempts__custom_limit():
    assert m.remaining_attempts(1, max_attempts=3) == 2
