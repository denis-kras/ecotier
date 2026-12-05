"""Employment-tenure rules: leave accrual, probation, seniority and notice.

Dates are passed in by the caller; a month is complete on the same day number.
"""

from datetime import date, timedelta
import math


def _whole_months(start, on):
    months = (on.year - start.year) * 12 + on.month - start.month
    if on.day < start.day:
        months -= 1
    return months


def _shift_month(day, months):
    year, month = divmod(day.year * 12 + day.month - 1 + months, 12)
    month += 1
    last = (date(year + month // 12, month % 12 + 1, 1) - timedelta(days=1)).day
    return date(year, month, min(day.day, last))


def leave_accrued(start, on, days_per_month=1.75):
    """Return the leave days earned since a start date.

    Leave is earned for each completed month of service at days_per_month.
    The total is rounded down to a multiple of half a day, so a partial half
    day is never granted.

    Args:
        start: The first day of employment.
        on: The date on which the balance is wanted.
        days_per_month: Leave days earned per completed month. Defaults to
            1.75.

    Returns:
        The accrued leave in days as a float that is a multiple of 0.5.

    Raises:
        ValueError: If on is earlier than start.

    >>> leave_accrued(date(2024, 1, 10), date(2024, 5, 10))
    7.0
    """
    if on < start:
        raise ValueError("on must not be earlier than start")
    raw = _whole_months(start, on) * days_per_month
    return math.floor(raw * 2) / 2


def probation_end(start, months=3):
    """Return the last day of a probation period.

    The period runs for the given number of calendar months from start, so
    its last day is the day before the date that is months later. When the
    month reached is shorter than the start day, that date is clamped to the
    last day of that month before the day is subtracted.

    Args:
        start: The first day of employment.
        months: The length of probation in months, a positive int. Defaults
            to 3.

    Returns:
        The last day of probation as a date.

    Raises:
        ValueError: If months is less than 1.

    >>> probation_end(date(2024, 1, 15))
    datetime.date(2024, 4, 14)
    """
    if months < 1:
        raise ValueError("months must be at least 1")
    return _shift_month(start, months) - timedelta(days=1)


def service_band(start, on):
    """Classify the length of service into a seniority band.

    The band depends on completed years of service. Under 2 years is
    "junior", 2 years up to but not including 5 years is "mid", and 5 years
    or more is "senior". A band begins on the anniversary itself.

    Args:
        start: The first day of employment.
        on: The date on which the band is wanted.

    Returns:
        One of "junior", "mid" and "senior".

    >>> service_band(date(2020, 3, 1), date(2024, 2, 29))
    'mid'
    """
    years = _whole_months(start, on) // 12
    if years >= 5:
        return "senior"
    if years >= 2:
        return "mid"
    return "junior"


def notice_deadline(last_day, notice_weeks=4):
    """Return the latest date on which notice can be handed in.

    The deadline is notice_weeks whole weeks before the last working day.
    When that date is a Saturday or a Sunday, the deadline moves back to the
    Friday before it, so that notice is never due on a weekend.

    Args:
        last_day: The last working day of the employee.
        notice_weeks: The notice period in weeks, a non-negative int.
            Defaults to 4.

    Returns:
        The deadline as a date.

    Raises:
        ValueError: If notice_weeks is negative.

    >>> notice_deadline(date(2024, 6, 28))
    datetime.date(2024, 5, 31)
    """
    if notice_weeks < 0:
        raise ValueError("notice_weeks must not be negative")
    due = last_day - timedelta(weeks=notice_weeks)
    if due.weekday() >= 5:
        due -= timedelta(days=due.weekday() - 4)
    return due
