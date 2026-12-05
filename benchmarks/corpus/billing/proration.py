"""Proration for subscriptions: partial months, plan changes, refunds, metering.

Money is an int number of cents. Nothing here reads the clock.
"""


def prorate_start(monthly_cents, start_day, days_in_month):
    """Return the charge for a subscription that starts part way through a month.

    The customer pays for the days from start_day to the end of the month,
    and start_day itself is included. The charge is the monthly price times
    those days divided by days_in_month, rounded down to a whole cent.

    Args:
        monthly_cents: Full monthly price in cents, an int, not negative.
        start_day: Day of the month on which service starts, an int from 1
            to days_in_month.
        days_in_month: Length of that month in days, an int from 28 to 31.

    Returns:
        The charge in cents as an int.

    Raises:
        ValueError: If start_day is not from 1 to days_in_month.

    >>> prorate_start(3000, 16, 30)
    1500
    >>> prorate_start(3000, 1, 30)
    3000
    """
    if not 1 <= start_day <= days_in_month:
        raise ValueError("start_day must be from 1 to days_in_month")
    days = days_in_month - start_day + 1
    return monthly_cents * days // days_in_month


def upgrade_charge(old_monthly_cents, new_monthly_cents, days_left, days_in_month):
    """Return the extra charge for changing plan part way through a month.

    The amount is the new monthly price minus the old one, times days_left
    divided by days_in_month, rounded to the nearest cent with halves
    rounded up. A cheaper new plan gives a negative amount, which is a credit.

    Args:
        old_monthly_cents: Price of the old plan in cents, an int.
        new_monthly_cents: Price of the new plan in cents, an int.
        days_left: Days of the month still to run, an int from 0 to
            days_in_month.
        days_in_month: Length of the month in days, a positive int.

    Returns:
        The charge in cents as an int, negative for a credit.

    >>> upgrade_charge(1000, 2000, 15, 30)
    500
    >>> upgrade_charge(2000, 1000, 15, 30)
    -500
    """
    difference = (new_monthly_cents - old_monthly_cents) * days_left
    return (difference * 2 + days_in_month) // (2 * days_in_month)


def refund_unused(prepaid_cents, days_total, days_used):
    """Return the refund for the unused part of a prepaid term.

    The refund is the prepaid amount times the unused days divided by
    days_total, rounded down to a whole cent. A term that is fully used
    refunds 0.

    Args:
        prepaid_cents: Amount paid for the term in cents, an int.
        days_total: Length of the term in days, an int of at least 1.
        days_used: Days already used, an int from 0 to days_total.

    Returns:
        The refund in cents as an int.

    Raises:
        ValueError: If days_total is below 1 or days_used is outside the
            range from 0 to days_total.

    >>> refund_unused(36500, 365, 100)
    26500
    >>> refund_unused(1200, 30, 30)
    0
    """
    if days_total < 1 or not 0 <= days_used <= days_total:
        raise ValueError("days must satisfy 0 <= days_used <= days_total")
    return prepaid_cents * (days_total - days_used) // days_total


def hourly_charge(seconds, hourly_cents):
    """Return the charge for metered time billed by the hour.

    The charge is the time in seconds divided by 3600 and multiplied by the
    hourly price, rounded up to the next whole cent. No time costs nothing.

    Args:
        seconds: Time used in seconds, an int that is not negative.
        hourly_cents: Price of one hour in cents, an int, not negative.

    Returns:
        The charge in cents as an int.

    Raises:
        ValueError: If seconds is negative.

    >>> hourly_charge(3600, 500)
    500
    >>> hourly_charge(1800, 500)
    250
    """
    if seconds < 0:
        raise ValueError("seconds must not be negative")
    return -(-seconds * hourly_cents // 3600)
