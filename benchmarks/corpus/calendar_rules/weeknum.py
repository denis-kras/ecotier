"""Week numbering helpers for the ISO scheme and the US Sunday-first scheme.

Dates are datetime.date values. ISO weeks start on Monday; the US numbering
used here starts its weeks on Sunday.
"""

from datetime import date, timedelta


def iso_week_label(day):
    """Format a date as its ISO year and ISO week, such as "2024-W11".

    The year is the ISO week-numbering year, which can differ from the
    calendar year around New Year. The week number is always written with
    two digits, so week 3 is "W03".

    Args:
        day: The date to label.

    Returns:
        A string of the form "YYYY-Www".

    >>> iso_week_label(date(2024, 3, 15))
    '2024-W11'
    >>> iso_week_label(date(2023, 11, 30))
    '2023-W48'
    """
    iso_year, week, _ = day.isocalendar()
    return f"{iso_year}-W{week:02d}"


def weeks_in_iso_year(year):
    """Return the number of ISO weeks in a year, either 52 or 53.

    A year has 53 weeks when 1 January is a Thursday, and also when the year
    is a leap year whose 1 January is a Wednesday. Every other year has 52
    weeks.

    Args:
        year: The ISO week-numbering year, an int from 1 to 9998.

    Returns:
        52 or 53.

    >>> weeks_in_iso_year(2015)
    53
    >>> weeks_in_iso_year(2023)
    52
    """
    first = date(year, 1, 1).weekday()
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    if first == 3 or (leap and first == 2):
        return 53
    return 52


def us_week_number(day):
    """Return the US-style week number of a date within its calendar year.

    Weeks run from Sunday to Saturday. Week 1 is the week that contains 1
    January, even when it is only a single day long, so the first Sunday of
    the year starts week 2 unless 1 January is itself a Sunday.

    Args:
        day: The date to number.

    Returns:
        The week number as an int from 1 to 54.

    >>> us_week_number(date(2024, 1, 1))
    1
    >>> us_week_number(date(2024, 1, 7))
    2
    """
    jan_first = date(day.year, 1, 1)
    days_since_sunday = (jan_first.weekday() + 1) % 7
    ordinal = (day - jan_first).days
    return (ordinal + days_since_sunday) // 7 + 1


def week_start(day, first_weekday=0):
    """Return the first day of the week that contains a date.

    The result is the latest date that is on or before day and falls on
    first_weekday. A date that already falls on first_weekday is returned
    unchanged.

    Args:
        day: The date inside the week.
        first_weekday: The weekday on which weeks start, an int from 0
            (Monday) to 6 (Sunday). Defaults to 0.

    Returns:
        The date on which that week starts.

    Raises:
        ValueError: If first_weekday is outside 0 to 6.

    >>> week_start(date(2024, 3, 15))
    datetime.date(2024, 3, 11)
    >>> week_start(date(2024, 3, 15), first_weekday=6)
    datetime.date(2024, 3, 10)
    """
    if not 0 <= first_weekday <= 6:
        raise ValueError("first_weekday must be 0 to 6")
    back = (day.weekday() - first_weekday) % 7
    return day - timedelta(days=back)
