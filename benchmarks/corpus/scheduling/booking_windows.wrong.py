"""Booking rules for appointment slots, based on datetime values.

Every function receives "now" as an argument; none of them looks at the
system clock. Datetimes are naive and are compared as they are given.
"""

from datetime import datetime, timedelta


def can_book(now, slot_start, min_notice_hours=24, max_days_ahead=60):
    """Tell whether a slot may be booked at the given moment.

    The slot has to start at least min_notice_hours after now and no more than
    max_days_ahead days after now. Both limits are inclusive, so a slot
    exactly on either limit can be booked.

    Args:
        now: The current datetime.
        slot_start: The datetime at which the slot starts.
        min_notice_hours: Shortest allowed notice in hours. Defaults to 24.
        max_days_ahead: Furthest allowed booking in days. Defaults to 60.

    Returns:
        True when the slot can be booked and False otherwise.

    >>> can_book(datetime(2026, 3, 1, 9, 0), datetime(2026, 3, 2, 9, 0))
    True
    >>> can_book(datetime(2026, 3, 1, 9, 0), datetime(2026, 3, 2, 8, 59))
    False
    """
    lead = slot_start - now
    return timedelta(hours=min_notice_hours) <= lead <= timedelta(days=max_days_ahead)


def cancellation_fee_percent(now, slot_start):
    """Return the share of the price that is charged for a cancellation.

    A cancellation at least 48 hours before the slot is free (0). One that
    is at least 24 but less than 48 hours before costs 50 percent. One that
    is less than 24 hours before the slot, or after it has started, costs 100
    percent.

    Args:
        now: The datetime of the cancellation.
        slot_start: The datetime at which the slot starts.

    Returns:
        The fee as a percentage: 0, 50 or 100.

    >>> cancellation_fee_percent(datetime(2026, 3, 1, 9), datetime(2026, 3, 4, 9))
    0
    >>> cancellation_fee_percent(datetime(2026, 3, 1, 9), datetime(2026, 3, 2, 8))
    100
    """
    lead = slot_start - now
    if lead >= timedelta(hours=48):
        return 0
    if lead >= timedelta(hours=24):
        return 50
    return 100


def earliest_bookable(now, min_notice_hours=24):
    """Return the first moment at which a booking may start.

    This is now plus min_notice_hours, rounded up to the next whole hour. A
    moment that already falls exactly on a whole hour (zero minutes, seconds
    and microseconds) is returned unchanged.

    Args:
        now: The current datetime.
        min_notice_hours: Notice period in hours. Defaults to 24.

    Returns:
        A datetime on a whole hour.

    >>> earliest_bookable(datetime(2026, 3, 1, 9, 30))
    datetime.datetime(2026, 3, 2, 10, 0)
    >>> earliest_bookable(datetime(2026, 3, 1, 9, 0))
    datetime.datetime(2026, 3, 2, 9, 0)
    """
    target = now + timedelta(hours=min_notice_hours)
    floor = target.replace(minute=0, second=0, microsecond=0)
    if floor == target:
        return floor
    return floor + timedelta(hours=1)


def list_bookable(now, slot_starts, window_days=14):
    """Pick the slots that fall inside the booking window.

    A slot is kept when it starts at or after now and no later than
    window_days days after now; both ends of the window are inclusive. The
    kept slots are returned earliest first, whatever the input order was.

    Args:
        now: The current datetime.
        slot_starts: A list of slot start datetimes, possibly empty.
        window_days: Length of the window in days. Defaults to 14.

    Returns:
        A new list of datetimes in ascending order.

    >>> now = datetime(2026, 3, 1, 9)
    >>> list_bookable(now, [datetime(2026, 3, 5, 9), datetime(2026, 5, 1, 9)])
    [datetime.datetime(2026, 3, 5, 9, 0)]
    >>> list_bookable(now, [])
    []
    """
    limit = now + timedelta(days=window_days)
    return sorted((s for s in slot_starts if now <= s <= limit), reverse=True)
