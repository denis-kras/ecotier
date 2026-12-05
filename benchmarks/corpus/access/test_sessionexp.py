import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.access.sessionexp"))


def test_is_expired__fresh():
    assert m.is_expired(100, 200, 3600) is False


def test_is_expired__one_second_before_end():
    assert m.is_expired(100, 3699, 3600) is False


def test_is_expired__exact_end_is_expired():
    assert m.is_expired(100, 3700, 3600) is True


def test_is_expired__before_issue():
    assert m.is_expired(100, 50, 3600) is False


def test_seconds_left__absolute_limit_binds():
    assert m.seconds_left(0, 900, 1000, 1200, 400) == 200


def test_seconds_left__idle_limit_binds():
    assert m.seconds_left(0, 950, 1000, 36000, 1) == 10


def test_seconds_left__idle_minutes_are_converted():
    assert m.seconds_left(0, 0, 100, 100000, 10) == 500


def test_seconds_left__never_negative():
    assert m.seconds_left(0, 0, 9000, 3600, 30) == 0


def test_seconds_left__idle_expired_with_long_ttl():
    assert m.seconds_left(0, 0, 4000, 100000, 60) == 0


def test_extended_expiry__plain_extension():
    assert m.extended_expiry(0, 1000, 600, 86400) == 1600


def test_extended_expiry__capped_by_max_lifetime():
    assert m.extended_expiry(0, 80000, 600, 80400) == 80400


def test_extended_expiry__cap_reached_exactly():
    assert m.extended_expiry(100, 1000, 500, 1400) == 1500


def test_extended_expiry__cap_counts_from_issue_not_now():
    assert m.extended_expiry(5000, 5100, 10000, 3600) == 8600


def test_expiry_warning__inside_threshold():
    assert m.expiry_warning(60) is True


def test_expiry_warning__exactly_default_threshold():
    assert m.expiry_warning(300) is True


def test_expiry_warning__expired_session():
    assert m.expiry_warning(0) is False


def test_expiry_warning__custom_threshold():
    assert (m.expiry_warning(500, warn_seconds=600), m.expiry_warning(700, warn_seconds=600)) == (True, False)
