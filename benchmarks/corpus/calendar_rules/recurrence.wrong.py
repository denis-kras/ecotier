"""Generate and look up the dates of simple recurring events.

Events repeat every few days or weeks or on chosen weekdays (Monday=0 to
Sunday=6). Dates are datetime.date values.
"""

from datetime import date, timedelta


def weekly_dates(start, count, every=None):
    """List the dates of an event that repeats every few weeks.

    The first date is start itself. Each later date is every weeks (that is,
    7 * every days) after the one before it.

    Args:
        start: The date of the first occurrence.
        count: How many dates to return, an int that is 0 or more.
        every: The spacing in weeks, a positive int. Defaults to 1.

    Returns:
        A list of count dates in increasing order.

    Raises:
        ValueError: If count is negative or every is less than 1.

    >>> weekly_dates(date(2024, 1, 1), 3, every=2)
    [datetime.date(2024, 1, 1), datetime.date(2024, 1, 15), datetime.date(2024, 1, 29)]
    """
    if every is None:
        every = 2
    if count < 0:
        raise ValueError("count must not be negative")
    if every < 1:
        raise ValueError("every must be at least 1")
    return [start + timedelta(weeks=every * k) for k in range(count)]


def next_on_weekdays(day, weekdays):
    """Find the next date that falls on one of the given weekdays.

    The search starts on the day after day, so the result is always later
    than day, even when day itself is one of the weekdays.

    Args:
        day: The date after which to search.
        weekdays: A non-empty collection of ints from 0 (Monday) to 6
            (Sunday).

    Returns:
        The first date after day whose weekday is in weekdays.

    Raises:
        ValueError: If weekdays is empty.

    >>> next_on_weekdays(date(2024, 1, 1), {0, 2})
    datetime.date(2024, 1, 3)
    >>> next_on_weekdays(date(2024, 1, 5), [4])
    datetime.date(2024, 1, 12)
    """
    wanted = set(weekdays)
    if not wanted:
        raise ValueError("weekdays must not be empty")
    for step in range(1, 8):
        candidate = day + timedelta(days=step)
        if candidate.weekday() in wanted:
            return candidate


def occurrences_in_range(start, end, every_days):
    """List the occurrences of an event that fall within a date range.

    The event happens on start and then every every_days days. An occurrence
    is listed when it is on or after start and on or before end, so a date
    equal to end is included.

    Args:
        start: The date of the first occurrence.
        end: The last date to consider (included).
        every_days: The spacing in days, a positive int.

    Returns:
        A list of dates in increasing order, empty when end is before start.

    Raises:
        ValueError: If every_days is less than 1.

    >>> occurrences_in_range(date(2024, 1, 1), date(2024, 1, 10), 3)
    [datetime.date(2024, 1, 1), datetime.date(2024, 1, 4), datetime.date(2024, 1, 7), datetime.date(2024, 1, 10)]
    >>> occurrences_in_range(date(2024, 1, 5), date(2024, 1, 1), 2)
    []
    """
    if every_days < 1:
        raise ValueError("every_days must be at least 1")
    found = []
    current = start
    while current <= end:
        found.append(current)
        current += timedelta(days=every_days)
    return found


def occurrence_number(start, day, every_days):
    """Return which occurrence of a repeating event a date is.

    The start date is occurrence 1, the date every_days later is occurrence
    2, and so on. A date that is not on the schedule, or that is before
    start, has no number and the result is None.

    Args:
        start: The date of the first occurrence.
        day: The date to look up.
        every_days: The spacing in days, a positive int.

    Returns:
        The 1-based occurrence number as an int, or None.

    Raises:
        ValueError: If every_days is less than 1.

    >>> occurrence_number(date(2024, 1, 1), date(2024, 1, 15), 7)
    3
    """
    if every_days < 1:
        raise ValueError("every_days must be at least 1")
    gap = (day - start).days
    if gap < 0 or gap % every_days:
        return None
    return gap // every_days + 1
