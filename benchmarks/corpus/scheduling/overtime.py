"""Overtime accounting for hourly staff, in whole minutes and whole cents.

Worked time is counted in minutes and money in cents. The functions hold no
state and know nothing about the calendar.
"""


def split_week(worked_minutes, regular_limit=2400):
    """Split a week's worked time into regular time and overtime.

    Regular time is the worked time up to regular_limit, and overtime is
    whatever is above it. Working exactly regular_limit minutes gives no
    overtime. The two parts always add up to the worked time.

    Args:
        worked_minutes: Minutes worked in the week, not negative.
        regular_limit: Regular minutes per week. Defaults to 2400 (40 hours).

    Returns:
        A (regular, overtime) tuple of ints.

    Raises:
        ValueError: If worked_minutes is negative.

    >>> split_week(2700)
    (2400, 300)
    >>> split_week(2400)
    (2400, 0)
    """
    if worked_minutes < 0:
        raise ValueError("worked_minutes must not be negative")
    regular = min(worked_minutes, regular_limit)
    return regular, worked_minutes - regular


def daily_excess(day_minutes, daily_limit=480):
    """Add up the minutes by which single days exceed the daily limit.

    Each day contributes the minutes above daily_limit, or 0 when it is at or
    below the limit. A short day never cancels out a long one.

    Args:
        day_minutes: A list of worked minutes, one entry per day, possibly
            empty.
        daily_limit: Regular minutes per day. Defaults to 480 (8 hours).

    Returns:
        The total excess in minutes as an int.

    >>> daily_excess([540, 480, 420, 600])
    180
    >>> daily_excess([])
    0
    """
    return sum(max(0, minutes - daily_limit) for minutes in day_minutes)


def overtime_pay_cents(overtime_minutes, hourly_cents, multiplier_percent=150):
    """Return the pay for overtime in cents.

    The hourly rate is multiplied by multiplier_percent / 100 and paid pro
    rata for every minute. A fraction of a cent is dropped, so the amount is
    rounded down to a whole cent.

    Args:
        overtime_minutes: Paid overtime in minutes, not negative.
        hourly_cents: Normal hourly rate in cents, not negative.
        multiplier_percent: Overtime rate as a percentage of the normal rate.
            Defaults to 150.

    Returns:
        The pay in cents as an int.

    >>> overtime_pay_cents(60, 2000)
    3000
    >>> overtime_pay_cents(30, 1000, 200)
    1000
    """
    return overtime_minutes * hourly_cents * multiplier_percent // 6000


def paid_overtime(overtime_minutes, cap_minutes=None):
    """Return how many overtime minutes will be paid.

    When cap_minutes is None there is no cap and all overtime is paid.
    Otherwise the result never exceeds cap_minutes: overtime above the cap is
    not paid.

    Args:
        overtime_minutes: Overtime worked in minutes, not negative.
        cap_minutes: Most overtime minutes that may be paid, or None.

    Returns:
        The paid overtime in minutes as an int.

    Raises:
        ValueError: If overtime_minutes is negative.

    >>> paid_overtime(90)
    90
    >>> paid_overtime(90, 120)
    90
    """
    if overtime_minutes < 0:
        raise ValueError("overtime_minutes must not be negative")
    if cap_minutes is None:
        return overtime_minutes
    return min(overtime_minutes, cap_minutes)
