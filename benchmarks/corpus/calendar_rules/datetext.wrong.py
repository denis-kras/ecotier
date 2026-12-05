"""Turn dates into short readable text and read compact date strings.

Output is English and never depends on the locale or the clock. Dates are
datetime.date values and the reference date is always passed in.
"""

import calendar
from datetime import date

_MONTHS = ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"]


def describe_offset(day, today):
    """Describe how far a date is from a reference date in plain words.

    The words are "today", "tomorrow" and "yesterday" for offsets of 0, 1
    and -1 days. Other offsets of less than 14 days are given in days, such
    as "in 3 days" or "5 days ago". An offset of 14 days or more is given
    in whole weeks, rounded down, such as "in 2 weeks" or "3 weeks ago".

    Args:
        day: The date to describe.
        today: The reference date.

    Returns:
        The description as a string.

    >>> describe_offset(date(2024, 3, 18), date(2024, 3, 15))
    'in 3 days'
    >>> describe_offset(date(2024, 3, 1), date(2024, 3, 15))
    '2 weeks ago'
    """
    delta = (day - today).days
    if delta == 0:
        return "today"
    if delta == 1:
        return "tomorrow"
    if delta == -1:
        return "yesterday"
    size = abs(delta)
    if size >= 14:
        text = f"{(size + 3) // 7} weeks"
    else:
        text = f"{size} days"
    return f"in {text}" if delta > 0 else f"{text} ago"


def ordinal_date_text(day):
    """Write a date as the month name and the day with an English ordinal.

    The day ends in "st", "nd" or "rd" for numbers ending in 1, 2 or 3,
    and in "th" for every other number. The numbers 11, 12 and 13 take
    "th". The year is not part of the text.

    Args:
        day: The date to write.

    Returns:
        A string such as "March 3rd".

    >>> ordinal_date_text(date(2024, 3, 3))
    'March 3rd'
    >>> ordinal_date_text(date(2024, 12, 12))
    'December 12th'
    """
    number = day.day
    if number % 100 in (11, 12, 13):
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(number % 10, "th")
    return f"{_MONTHS[day.month - 1]} {number}{suffix}"


def parse_compact_date(text):
    """Read a date written as eight digits in the order year, month, day.

    The text must be exactly eight ASCII digits, such as "20240315". No
    separators and no surrounding spaces are accepted. The date must exist
    in the calendar, so "20230229" is rejected.

    Args:
        text: The compact date string.

    Returns:
        The date that the text names.

    Raises:
        ValueError: If the text is not eight digits or names a date that
            does not exist.

    >>> parse_compact_date("20240315")
    datetime.date(2024, 3, 15)
    >>> parse_compact_date("20240229")
    datetime.date(2024, 2, 29)
    """
    if len(text) != 8 or not all(ch in "0123456789" for ch in text):
        raise ValueError("expected exactly eight digits")
    return date(int(text[:4]), int(text[4:6]), int(text[6:]))


def month_grid(year, month):
    """Lay out a month as rows of weeks that start on Monday.

    Every row has seven entries. Days of the month are written as their day
    numbers and cells that belong to the neighbouring months are 0. The
    first row contains day 1 and the last row contains the final day of the
    month, so there are no empty rows.

    Args:
        year: The year.
        month: The month, 1 to 12.

    Returns:
        A list of rows, each a list of seven ints.

    >>> month_grid(2024, 2)[0]
    [0, 0, 0, 1, 2, 3, 4]
    >>> month_grid(2024, 2)[-1]
    [26, 27, 28, 29, 0, 0, 0]
    """
    offset, length = calendar.monthrange(year, month)
    cells = [0] * offset + list(range(1, length + 1))
    cells += [0] * (-len(cells) % 7)
    return [cells[i:i + 7] for i in range(0, len(cells), 7)]
