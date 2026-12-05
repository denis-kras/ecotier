"""Business-day arithmetic over Monday-to-Friday weeks with optional holidays.

A business day is a weekday (Monday to Friday) that is not in the holiday
collection the caller supplies. Dates are datetime.date values.
"""

from datetime import date, timedelta


def _is_open(day, holidays):
    return day.weekday() < 5 and day not in holidays


def is_business_day(day, holidays=()):
    """Tell whether a date is a business day.

    A date is a business day when it falls on Monday to Friday and is not
    listed in holidays. Saturdays and Sundays are never business days.

    Args:
        day: The date to test.
        holidays: A collection of dates that count as closed. Defaults to
            an empty tuple.

    Returns:
        True for a business day and False otherwise.

    >>> is_business_day(date(2024, 1, 5))
    True
    >>> is_business_day(date(2024, 1, 6))
    False
    """
    return _is_open(day, holidays)


def add_business_days(start, n, holidays=()):
    """Move a date by a number of business days.

    A positive n moves forward and a negative n moves backward. Weekends and
    every date in holidays are skipped and never counted. An n of 0 returns
    start unchanged, even when start itself is not a business day. The start
    date is not counted as one of the n steps.

    Args:
        start: The date to move from.
        n: The number of business days to move, a positive, negative or zero
            int.
        holidays: A collection of dates that count as closed. Defaults to
            an empty tuple.

    Returns:
        The resulting date.

    >>> add_business_days(date(2024, 1, 5), 1)
    datetime.date(2024, 1, 8)
    >>> add_business_days(date(2024, 1, 8), -1)
    datetime.date(2024, 1, 5)
    """
    step = 1 if n > 0 else -1
    remaining = abs(n)
    current = start
    while remaining:
        current += timedelta(days=step)
        if _is_open(current, holidays):
            remaining -= 1
    return current


def count_business_days(start, end, holidays=()):
    """Count the business days from start up to, but not including, end.

    The start date is counted when it is a business day and the end date is
    never counted. When end is the same as start or earlier than start, the
    result is 0.

    Args:
        start: The first date that may be counted.
        end: The date at which counting stops (excluded).
        holidays: A collection of dates that count as closed. Defaults to
            an empty tuple.

    Returns:
        The number of business days as an int, 0 or more.

    >>> count_business_days(date(2024, 1, 1), date(2024, 1, 6))
    5
    >>> count_business_days(date(2024, 1, 8), date(2024, 1, 1))
    0
    """
    total = 0
    current = start
    while current < end:
        if _is_open(current, holidays):
            total += 1
        current += timedelta(days=1)
    return total


def roll_forward(day, holidays=()):
    """Return the first business day that is on or after a date.

    When the date is already a business day it is returned itself. Otherwise
    the date is moved later one day at a time, past weekends and holidays,
    until a business day is found.

    Args:
        day: The date to start from.
        holidays: A collection of dates that count as closed. Defaults to
            an empty tuple.

    Returns:
        A date that is a business day and is not earlier than day.

    >>> roll_forward(date(2024, 1, 6))
    datetime.date(2024, 1, 8)
    >>> roll_forward(date(2024, 1, 9))
    datetime.date(2024, 1, 9)
    """
    while not _is_open(day, holidays):
        day += timedelta(days=1)
    return day
