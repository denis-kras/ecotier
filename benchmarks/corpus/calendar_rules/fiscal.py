"""Fiscal-year lookups for organisations whose year starts in any month.

A fiscal year is named for the calendar year in which it ends. The month in
which it starts is passed in as start_month (1 for January to 12 for
December) and defaults to 4, an April start.
"""

from datetime import date, timedelta


def _check_month(start_month):
    if not 1 <= start_month <= 12:
        raise ValueError("start_month must be 1 to 12")


def fiscal_year(day, start_month=4):
    """Return the fiscal year that a date belongs to.

    The fiscal year is named for the calendar year in which it ends. Every
    date from the first day of start_month onward belongs to the fiscal year
    named after the next calendar year, except when start_month is 1, where
    the fiscal year equals the calendar year.

    Args:
        day: The date to classify.
        start_month: First month of the fiscal year, 1 to 12. Defaults to 4.

    Returns:
        The fiscal year as an int.

    Raises:
        ValueError: If start_month is outside 1 to 12.

    >>> fiscal_year(date(2024, 3, 15))
    2024
    >>> fiscal_year(date(2024, 10, 1))
    2025
    """
    _check_month(start_month)
    if start_month > 1 and day.month >= start_month:
        return day.year + 1
    return day.year


def fiscal_quarter(day, start_month=4):
    """Return the fiscal quarter, 1 to 4, that a date falls in.

    Quarter 1 is the three months that begin with start_month, quarter 2 the
    next three months, and so on. Quarters are whole calendar months.

    Args:
        day: The date to classify.
        start_month: First month of the fiscal year, 1 to 12. Defaults to 4.

    Returns:
        The quarter as an int from 1 to 4.

    Raises:
        ValueError: If start_month is outside 1 to 12.

    >>> fiscal_quarter(date(2024, 4, 30))
    1
    >>> fiscal_quarter(date(2024, 1, 1))
    4
    """
    _check_month(start_month)
    return ((day.month - start_month) % 12) // 3 + 1


def fiscal_year_bounds(fy, start_month=4):
    """Return the first and last calendar day of a fiscal year.

    Both returned dates belong to the fiscal year. The first date is the 1st
    of start_month; the last is the day before the 1st of start_month in the
    following calendar year.

    Args:
        fy: The fiscal year, named for the calendar year in which it ends.
        start_month: First month of the fiscal year, 1 to 12. Defaults to 4.

    Returns:
        A tuple (first_day, last_day) of dates.

    Raises:
        ValueError: If start_month is outside 1 to 12.

    >>> fiscal_year_bounds(2025)
    (datetime.date(2024, 4, 1), datetime.date(2025, 3, 31))
    >>> fiscal_year_bounds(2024, start_month=1)
    (datetime.date(2024, 1, 1), datetime.date(2024, 12, 31))
    """
    _check_month(start_month)
    first_year = fy - 1 if start_month > 1 else fy
    first = date(first_year, start_month, 1)
    following = date(first_year + 1, start_month, 1)
    return first, following - timedelta(days=1)


def is_fiscal_year_end(day, start_month=4):
    """Tell whether a date is the last day of a fiscal year.

    That is the case when the next calendar day is the 1st of start_month.
    The test looks only at the date, so it is true in every calendar year.

    Args:
        day: The date to test.
        start_month: First month of the fiscal year, 1 to 12. Defaults to 4.

    Returns:
        True when day closes a fiscal year and False otherwise.

    Raises:
        ValueError: If start_month is outside 1 to 12.

    >>> is_fiscal_year_end(date(2025, 3, 31))
    True
    >>> is_fiscal_year_end(date(2025, 3, 30))
    False
    """
    _check_month(start_month)
    tomorrow = day + timedelta(days=1)
    return tomorrow.day == 1 and tomorrow.month == start_month
