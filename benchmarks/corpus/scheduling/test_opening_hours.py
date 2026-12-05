import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scheduling.opening_hours"))

H = {0: (540, 1020), 4: (600, 900)}


def test_is_open__at_opening_minute():
    assert m.is_open(H, 0, 540) is True


def test_is_open__at_closing_minute():
    assert m.is_open(H, 0, 1020) is False


def test_is_open__last_open_minute():
    assert m.is_open(H, 0, 1019) is True


def test_is_open__before_opening():
    assert m.is_open(H, 0, 539) is False


def test_is_open__closed_weekday():
    assert m.is_open(H, 3, 700) is False


def test_minutes_until_close__open():
    assert m.minutes_until_close(H, 4, 600) == 300


def test_minutes_until_close__at_closing():
    assert m.minutes_until_close(H, 4, 900) == 0


def test_minutes_until_close__closed_day():
    assert m.minutes_until_close(H, 2, 700) == 0


def test_next_opening__later_this_week():
    assert m.next_opening(H, 0, 1100) == (4, 600)


def test_next_opening__same_day_before_opening():
    assert m.next_opening(H, 0, 500) == (0, 540)


def test_next_opening__exact_minute_does_not_count():
    assert m.next_opening(H, 0, 540) == (4, 600)


def test_next_opening__wraps_to_next_week():
    assert m.next_opening({0: (540, 1020)}, 0, 700) == (0, 540)


def test_next_opening__never_open():
    assert m.next_opening({}, 2, 100) is None


def test_weekly_open_hours__two_days():
    assert m.weekly_open_hours({0: (540, 1020), 1: (540, 1020)}) == 16.0


def test_weekly_open_hours__one_decimal():
    assert m.weekly_open_hours({5: (540, 1040)}) == 8.3


def test_weekly_open_hours__empty():
    assert m.weekly_open_hours({}) == 0.0
