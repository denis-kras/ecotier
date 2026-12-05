"""Age, birthday and anniversary rules based on a start date.

Everything is computed from dates passed in by the caller. A person or
contract whose start date is 29 February has the anniversary on 1 March in
years that are not leap years.
"""

import calendar
from datetime import date


def _occurrence(start, year):
    if start.month == 2 and start.day == 29 and not calendar.isleap(year):
        return date(year, 3, 1)
    return date(year, start.month, start.day)


def age_in_years(birth, on):
    """Return the number of birthdays that a person has completed.

    The birthday of a year counts on the day itself: on the birthday the age
    has already increased. A birth date of 29 February reaches the birthday
    on 1 March in years that are not leap years.

    Args:
        birth: The date of birth.
        on: The date on which the age is wanted.

    Returns:
        The age in whole years as an int, 0 or more.

    Raises:
        ValueError: If on is earlier than birth.

    >>> age_in_years(date(2000, 5, 17), date(2024, 5, 16))
    23
    >>> age_in_years(date(2000, 5, 17), date(2024, 5, 17))
    24
    """
    if on < birth:
        raise ValueError("on must not be earlier than birth")
    years = on.year - birth.year
    if _occurrence(birth, on.year) > on:
        years -= 1
    return years


def next_birthday(birth, on):
    """Return the date of the next birthday, counting today.

    When the birthday falls on the date on itself, that date is returned
    rather than the following year's. A birth date of 29 February falls on 1
    March in years that are not leap years.

    Args:
        birth: The date of birth.
        on: The reference date.

    Returns:
        The earliest birthday date that is on or after on.

    >>> next_birthday(date(2000, 5, 17), date(2024, 5, 17))
    datetime.date(2024, 5, 17)
    >>> next_birthday(date(2000, 5, 17), date(2024, 5, 18))
    datetime.date(2025, 5, 17)
    """
    for year in (on.year, on.year + 1):
        if birth.month == 2 and birth.day == 29 and not calendar.isleap(year):
            candidate = date(year, 2, 28)
        else:
            candidate = _occurrence(birth, year)
        if candidate >= on:
            return candidate


def days_until_birthday(birth, on):
    """Return how many days remain until the next birthday.

    The count is 0 on the birthday itself. A birth date of 29 February is
    treated as 1 March in years that are not leap years. The result is never
    negative.

    Args:
        birth: The date of birth.
        on: The reference date.

    Returns:
        The number of days as an int.

    >>> days_until_birthday(date(2000, 5, 17), date(2024, 5, 10))
    7
    >>> days_until_birthday(date(2000, 5, 17), date(2024, 5, 17))
    0
    """
    upcoming = _occurrence(birth, on.year)
    if upcoming < on:
        upcoming = _occurrence(birth, on.year + 1)
    return (upcoming - on).days


def is_milestone_anniversary(start, on, step=5):
    """Tell whether a date is a milestone anniversary of a start date.

    A milestone is an anniversary whose number of completed years is a
    positive multiple of step. The start date itself (zero years) is not a
    milestone. The date must be the anniversary day exactly.

    Args:
        start: The start date, for example a hire date.
        on: The date to test.
        step: The spacing of milestones in years, a positive int. Defaults
            to 5.

    Returns:
        True when on is a milestone anniversary and False otherwise.

    Raises:
        ValueError: If step is less than 1.

    >>> is_milestone_anniversary(date(2015, 6, 1), date(2025, 6, 1))
    True
    >>> is_milestone_anniversary(date(2015, 6, 1), date(2024, 6, 1))
    False
    """
    if step < 1:
        raise ValueError("step must be at least 1")
    years = on.year - start.year
    return years > 0 and years % step == 0 and _occurrence(start, on.year) == on
