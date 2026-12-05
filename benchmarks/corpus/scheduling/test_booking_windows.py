import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scheduling.booking_windows"))

from datetime import datetime, timedelta

NOW = datetime(2026, 3, 1, 9, 0)


def test_can_book__exactly_min_notice():
    assert m.can_book(NOW, datetime(2026, 3, 2, 9, 0)) is True


def test_can_book__one_minute_short():
    assert m.can_book(NOW, datetime(2026, 3, 2, 8, 59)) is False


def test_can_book__exactly_max_ahead():
    assert m.can_book(NOW, NOW + timedelta(days=60)) is True


def test_can_book__beyond_max_ahead():
    assert m.can_book(NOW, NOW + timedelta(days=60, minutes=1)) is False


def test_can_book__custom_limits():
    assert m.can_book(NOW, NOW + timedelta(hours=2), min_notice_hours=2, max_days_ahead=1) is True


def test_cancellation_fee_percent__free():
    assert m.cancellation_fee_percent(NOW, NOW + timedelta(hours=48)) == 0


def test_cancellation_fee_percent__half():
    assert m.cancellation_fee_percent(NOW, NOW + timedelta(hours=47, minutes=59)) == 50


def test_cancellation_fee_percent__half_lower_boundary():
    assert m.cancellation_fee_percent(NOW, NOW + timedelta(hours=24)) == 50


def test_cancellation_fee_percent__late():
    assert m.cancellation_fee_percent(NOW, NOW + timedelta(hours=23)) == 100


def test_cancellation_fee_percent__after_start():
    assert m.cancellation_fee_percent(NOW, NOW - timedelta(hours=1)) == 100


def test_earliest_bookable__rounds_up():
    assert m.earliest_bookable(datetime(2026, 3, 1, 9, 30)) == datetime(2026, 3, 2, 10, 0)


def test_earliest_bookable__on_the_hour_unchanged():
    assert m.earliest_bookable(NOW) == datetime(2026, 3, 2, 9, 0)


def test_earliest_bookable__seconds_round_up():
    assert m.earliest_bookable(datetime(2026, 3, 1, 9, 0, 1)) == datetime(2026, 3, 2, 10, 0)


def test_earliest_bookable__custom_notice():
    assert m.earliest_bookable(datetime(2026, 3, 1, 23, 10), 2) == datetime(2026, 3, 2, 2, 0)


def test_list_bookable__filters_window():
    slots = [NOW + timedelta(days=3), NOW + timedelta(days=30)]
    assert m.list_bookable(NOW, slots) == [NOW + timedelta(days=3)]


def test_list_bookable__earliest_first():
    a, b = NOW + timedelta(days=1), NOW + timedelta(days=5)
    assert m.list_bookable(NOW, [b, a]) == [a, b]


def test_list_bookable__window_ends_inclusive():
    edge = NOW + timedelta(days=14)
    assert m.list_bookable(NOW, [edge]) == [edge]


def test_list_bookable__past_slot_excluded():
    assert m.list_bookable(NOW, [NOW - timedelta(minutes=1)]) == []
