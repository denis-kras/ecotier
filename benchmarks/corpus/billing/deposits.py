"""Deposits: what to ask for up front, what is left, refunds and schedules.

Money is an int number of cents and notice periods are whole days.
"""


def deposit_due(total_cents, percent, minimum_cents=0):
    """Return the deposit to ask for on an order.

    The deposit is the percent of the total rounded up to a whole cent, but
    not less than minimum_cents, which defaults to 0. It is never more than
    the total itself, even when the minimum is larger than the total.

    Args:
        total_cents: Order total in cents, an int that is not negative.
        percent: Deposit in whole percent, an int from 0 to 100.
        minimum_cents: Smallest deposit in cents. Defaults to 0.

    Returns:
        The deposit in cents as an int.

    >>> deposit_due(100000, 25)
    25000
    >>> deposit_due(1000, 50, 100)
    500
    """
    wanted = -(-total_cents * percent // 100)
    return min(total_cents, max(wanted, minimum_cents))


def deposit_balance(total_cents, deposit_paid_cents):
    """Return what is left to pay once the deposit has been received.

    The balance is the total minus the deposit paid. A deposit equal to the
    total leaves a balance of 0.

    Args:
        total_cents: Order total in cents, an int that is not negative.
        deposit_paid_cents: Deposit received in cents, an int, not negative.

    Returns:
        The balance in cents as an int.

    Raises:
        ValueError: If the deposit is larger than the total.

    >>> deposit_balance(50000, 12500)
    37500
    >>> deposit_balance(800, 800)
    0
    """
    if deposit_paid_cents > total_cents:
        raise ValueError("deposit is larger than the total")
    return total_cents - deposit_paid_cents


def deposit_refund(deposit_cents, days_before):
    """Return the refund of a deposit for a cancellation.

    Cancelling 30 or more days before the event refunds the whole deposit.
    Cancelling 14 to 29 days before refunds half of it, rounded down to a
    whole cent. Cancelling fewer than 14 days before refunds nothing.

    Args:
        deposit_cents: Deposit that was paid, in cents, an int, not negative.
        days_before: Days between the cancellation and the event, an int.

    Returns:
        The refund in cents as an int.

    >>> deposit_refund(20000, 45)
    20000
    >>> deposit_refund(20000, 3)
    0
    """
    if days_before >= 30:
        return deposit_cents
    if days_before >= 14:
        return deposit_cents // 2
    return 0


def deposit_schedule(total_cents, deposit_cents, instalments):
    """Plan the payments for an order: the deposit, then equal instalments.

    The first item is the deposit. The rest of the total is divided into the
    given number of instalments, each rounded down to a whole cent, and the
    cents that are left over are added to the last instalment. The items add
    up to total_cents exactly.

    Args:
        total_cents: Order total in cents, an int that is not negative.
        deposit_cents: Deposit in cents, from 0 to total_cents.
        instalments: Number of instalments, an int of at least 1.

    Returns:
        A list of ints with the deposit first, then the instalments.

    Raises:
        ValueError: If instalments is below 1 or the deposit is above the
            total.

    >>> deposit_schedule(1000, 400, 3)
    [400, 200, 200, 200]
    >>> deposit_schedule(1000, 0, 3)
    [0, 333, 333, 334]
    """
    if instalments < 1 or deposit_cents > total_cents:
        raise ValueError("need instalments >= 1 and deposit <= total")
    rest = total_cents - deposit_cents
    share = rest // instalments
    parts = [share] * instalments
    parts[-1] += rest - share * instalments
    return [deposit_cents] + parts
