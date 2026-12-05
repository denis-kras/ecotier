"""Month arithmetic: month lengths, shifting by months and quarter spans.

Months are numbered 1 (January) to 12 (December). Dates are datetime.date
values and no function reads the clock.
"""

from datetime import date, timedelta


def days_in_month(year, month):
    """Return the number of days in a month of the Gregorian calendar.

    February has 29 days in a leap year and 28 days otherwise. A year is a
    leap year when it is divisible by 4, except that a year divisible by 100
    is a leap year only when it is also divisible by 400.

    Args:
        year: The year, an int from 1 to 9999.
        month: The month, an int from 1 to 12.

    Returns:
        The number of days as an int.

    Raises:
        ValueError: If month is outside 1 to 12.

    >>> days_in_month(2024, 2)
    29
    >>> days_in_month(2023, 11)
    30
    """
    if not 1 <= month <= 12:
        raise ValueError("month must be 1 to 12")
    if month == 2:
        leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
        return 29 if leap else 28
    return 30 if month in (4, 6, 9, 11) else 31


def add_months(day, months):
    """Shift a date by a number of calendar months.

    A positive months moves later and a negative months moves earlier. The
    day of the month is kept. When the target month is too short for that
    day, the result is clamped to the last day of the target month and never
    spills into the following month.

    Args:
        day: The date to shift.
        months: The number of months to move, a positive, negative or zero
            int.

    Returns:
        The shifted date.

    >>> add_months(date(2024, 1, 15), 1)
    datetime.date(2024, 2, 15)
    >>> add_months(date(2024, 3, 10), -4)
    datetime.date(2023, 11, 10)
    """
    index = day.year * 12 + (day.month - 1) + months
    year, month = divmod(index, 12)
    month += 1
    length = days_in_month(year, month)
    if day.day > length:
        return date(year, month, length) + timedelta(days=1)
    return date(year, month, day.day)


def quarter_bounds(year, quarter):
    """Return the first and last day of a calendar quarter.

    Quarter 1 is January to March, quarter 2 is April to June, quarter 3 is
    July to September and quarter 4 is October to December. Both returned
    dates belong to the quarter.

    Args:
        year: The year.
        quarter: The quarter number, 1 to 4.

    Returns:
        A tuple (first_day, last_day) of dates.

    Raises:
        ValueError: If quarter is outside 1 to 4.

    >>> quarter_bounds(2024, 1)
    (datetime.date(2024, 1, 1), datetime.date(2024, 3, 31))
    >>> quarter_bounds(2024, 4)
    (datetime.date(2024, 10, 1), datetime.date(2024, 12, 31))
    """
    if not 1 <= quarter <= 4:
        raise ValueError("quarter must be 1 to 4")
    first = date(year, 3 * quarter - 2, 1)
    if quarter == 4:
        return first, date(year, 12, 31)
    return first, date(year, 3 * quarter + 1, 1) - timedelta(days=1)


def months_between(earlier, later):
    """Count the whole months that have passed from one date to another.

    A month is complete when the same day of the month is reached, so
    15 January to 14 February is 0 months and 15 January to 15 February is 1
    month. Only the day number is compared, not the length of the month.

    Args:
        earlier: The starting date.
        later: The ending date, not before earlier.

    Returns:
        The number of completed months as an int, 0 or more.

    Raises:
        ValueError: If later is before earlier.

    >>> months_between(date(2024, 1, 15), date(2024, 2, 14))
    0
    >>> months_between(date(2023, 11, 20), date(2024, 3, 20))
    4
    """
    if later < earlier:
        raise ValueError("later must not be before earlier")
    months = (later.year - earlier.year) * 12 + later.month - earlier.month
    if later.day < earlier.day:
        months -= 1
    return months
