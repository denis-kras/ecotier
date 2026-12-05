"""Dunning: reminder stages, the chase queue and late fees for overdue invoices.

Money is an int number of cents and durations are whole days.
"""


def reminder_stage(days_overdue, schedule=(7, 14, 30)):
    """Return the reminder stage that an overdue invoice has reached.

    The stage is the number of days in the schedule that the invoice has
    reached, and a day equal to a scheduled day counts as reached. An invoice
    that is not overdue (0 days or fewer) is at stage 0. The default schedule
    is 7, 14 and 30 days.

    Args:
        days_overdue: Days past the due date, an int.
        schedule: Scheduled days, positive ints. Defaults to (7, 14, 30).

    Returns:
        The stage as an int from 0 to the length of the schedule.

    >>> reminder_stage(10)
    1
    >>> reminder_stage(30)
    3
    """
    if days_overdue <= 0:
        return 0
    return sum(1 for day in schedule if days_overdue >= day)


def dunning_queue(invoices):
    """List the invoices to chase, the most overdue first.

    Each invoice is a pair (invoice_id, days_overdue). Only invoices that are
    more than 0 days overdue are listed. They are ordered by days overdue
    from the highest to the lowest, and invoices with the same number of days
    are ordered by invoice id from the lowest to the highest.

    Args:
        invoices: A list of (invoice_id, days_overdue) pairs, ids being
            strings.

    Returns:
        A list of invoice ids.

    >>> dunning_queue([("A-1", 5), ("A-2", 0)])
    ['A-1']
    >>> dunning_queue([])
    []
    """
    overdue = [(days, ident) for ident, days in invoices if days > 0]
    overdue.sort(key=lambda pair: (-pair[0], pair[1]))
    return [ident for _, ident in overdue]


def late_fee(balance_cents, percent, minimum_cents=0):
    """Return the fee charged on an overdue balance.

    The fee is the percent of the balance rounded up to a whole cent, but
    never less than minimum_cents, which defaults to 0. A balance of 0 or
    less owes no fee at all, so the result is 0 even with a minimum.

    Args:
        balance_cents: Overdue balance in cents, an int.
        percent: Fee in whole percent, an int that is not negative.
        minimum_cents: Smallest fee in cents. Defaults to 0.

    Returns:
        The fee in cents as an int.

    >>> late_fee(50000, 2, 500)
    1000
    >>> late_fee(0, 2, 500)
    0
    """
    if balance_cents <= 0:
        return 0
    fee = -(-balance_cents * percent // 100)
    return max(fee, minimum_cents)


def next_reminder_day(days_overdue, schedule=(7, 14, 30)):
    """Return the day on which the next reminder is due.

    This is the smallest scheduled day that is strictly greater than
    days_overdue, so a reminder that falls on the current day is already
    past. When no scheduled day is left the result is None.

    Args:
        days_overdue: Days past the due date, an int.
        schedule: Scheduled days, ints. Defaults to (7, 14, 30).

    Returns:
        The next scheduled day as an int, or None.

    >>> next_reminder_day(7)
    14
    >>> next_reminder_day(30)
    """
    later = [day for day in schedule if day > days_overdue]
    return min(later) if later else None
