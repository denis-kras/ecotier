"""Rules that place public holidays on the calendar.

Covers weekend shifting, weekday-of-month holidays and Easter. Years are
ints in the Gregorian calendar and dates are datetime.date values.
"""

import calendar
from datetime import date, timedelta


def observed_date(day):
    """Return the day on which a holiday is observed.

    A holiday that falls on a Saturday is observed on the Friday before it.
    A holiday that falls on a Sunday is observed on the Monday after it. A
    holiday on any other weekday is observed on its own date.

    Args:
        day: The calendar date of the holiday.

    Returns:
        The observed date.

    >>> observed_date(date(2024, 7, 4))
    datetime.date(2024, 7, 4)
    >>> observed_date(date(2026, 7, 4))
    datetime.date(2026, 7, 3)
    """
    weekday = day.weekday()
    if weekday == 5:
        return day - timedelta(days=1)
    if weekday == 6:
        return day + timedelta(days=1)
    return day


def nth_weekday_of_month(year, month, weekday, n):
    """Return the date of the n-th given weekday in a month.

    The count starts at 1, so n=1 is the first such weekday of the month and
    may be the 1st of the month itself. A month holds at most five of any
    weekday, and some months hold only four.

    Args:
        year: The year.
        month: The month, 1 to 12.
        weekday: The weekday, 0 for Monday to 6 for Sunday.
        n: Which occurrence is wanted, 1 to 5.

    Returns:
        The date of that occurrence.

    Raises:
        ValueError: If n is outside 1 to 5, or the month has fewer than n
            of that weekday.

    >>> nth_weekday_of_month(2024, 11, 3, 4)
    datetime.date(2024, 11, 28)
    >>> nth_weekday_of_month(2024, 9, 0, 1)
    datetime.date(2024, 9, 2)
    """
    if not 1 <= n <= 5:
        raise ValueError("n must be 1 to 5")
    first = date(year, month, 1)
    offset = (weekday - first.weekday()) % 7
    found = first + timedelta(days=offset + 7 * (n - 1))
    if found.month != month:
        raise ValueError("the month has no such occurrence")
    return found


def last_weekday_of_month(year, month, weekday):
    """Return the date of the final given weekday in a month.

    When the last day of the month is itself that weekday, the last day is
    returned. Otherwise the result is the closest earlier date with that
    weekday.

    Args:
        year: The year.
        month: The month, 1 to 12.
        weekday: The weekday, 0 for Monday to 6 for Sunday.

    Returns:
        The date of the last such weekday in the month.

    >>> last_weekday_of_month(2024, 5, 0)
    datetime.date(2024, 5, 27)
    >>> last_weekday_of_month(2024, 8, 5)
    datetime.date(2024, 8, 31)
    """
    last = calendar.monthrange(year, month)[1]
    end = date(year, month, last)
    return end - timedelta(days=(end.weekday() - weekday) % 7)


def easter_sunday(year):
    """Return the date of Easter Sunday in the Gregorian calendar.

    The date is computed with the anonymous Gregorian algorithm. It is
    defined for the years 1583 and later; Easter always falls between 22
    March and 25 April inclusive.

    Args:
        year: The year, an int that is 1583 or greater.

    Returns:
        The date of Easter Sunday.

    Raises:
        ValueError: If year is before 1583.

    >>> easter_sunday(2024)
    datetime.date(2024, 3, 31)
    >>> easter_sunday(2025)
    datetime.date(2025, 4, 20)
    """
    if year < 1583:
        raise ValueError("year must be 1583 or later")
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    shift = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * shift) // 451
    month, day = divmod(h + shift - 7 * m + 114, 31)
    return date(year, month, day + 1)
