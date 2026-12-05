"""Threshold rules: registration limits, relief phase-outs and filing dates.

Money is in whole cents. Months are numbered 1 (January) to 12 (December).
"""


def registration_required(turnover, threshold):
    """Tell whether a business must register for VAT.

    Registration is required once the twelve-month turnover reaches the
    threshold. A turnover exactly equal to the threshold already requires it,
    and a turnover below the threshold does not.

    Args:
        turnover: The turnover of the last twelve months, in cents.
        threshold: The registration threshold in cents.

    Returns:
        True when registration is required and False otherwise.

    >>> registration_required(9000000, 8500000)
    True
    >>> registration_required(100000, 8500000)
    False
    """
    return turnover >= threshold


def cliff_relief(income, lower, upper, relief):
    """Return a tax relief that is phased out between two incomes.

    At or below lower the full relief is given. At or above upper the relief
    is 0. In between it falls in a straight line from the full relief to 0 and
    the result is rounded down to a whole cent.

    Args:
        income: The income in cents.
        lower: The highest income that still gets the full relief.
        upper: The lowest income that gets no relief, above lower.
        relief: The full relief in cents.

    Returns:
        The relief in cents as an int.

    Raises:
        ValueError: If upper is not above lower.

    >>> cliff_relief(50, 100, 200, 1000)
    1000
    >>> cliff_relief(150, 100, 200, 1000)
    500
    """
    if upper <= lower:
        raise ValueError("upper must be above lower")
    if income <= lower:
        return relief
    if income >= upper:
        return 0
    return relief * (upper - income) // (upper - lower)


def filing_due_month(period_end_month, lag_months=1):
    """Return the month in which a return for a period is due.

    The due month is lag_months after the month in which the period ends. The
    count wraps past December back to January, so a period that ends in month
    11 with a lag of 2 is due in month 1. The default lag is 1 month.

    Args:
        period_end_month: The month in which the period ends, from 1 to 12.
        lag_months: The number of months allowed for filing, from 0 to 12.
            Defaults to 1.

    Returns:
        The due month as an int from 1 to 12.

    Raises:
        ValueError: If a month or the lag is outside its range.

    >>> filing_due_month(3)
    4
    >>> filing_due_month(6, 2)
    8
    """
    if not 1 <= period_end_month <= 12 or not 0 <= lag_months <= 12:
        raise ValueError("month must be 1 to 12 and lag 0 to 12")
    return (period_end_month - 1 + lag_months) % 12 + 1


def exceeds_by_percent(amount, threshold):
    """Return by how many whole percent an amount is over a threshold.

    The excess is amount minus threshold, divided by the threshold and
    expressed in percent, rounded down. An amount that is not above the
    threshold, including one exactly equal to it, exceeds it by 0 percent.

    Args:
        amount: The amount in cents.
        threshold: The threshold in cents, a positive int.

    Returns:
        The excess in whole percent as an int.

    Raises:
        ValueError: If threshold is not positive.

    >>> exceeds_by_percent(90, 100)
    0
    >>> exceeds_by_percent(100, 100)
    0
    """
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    if amount <= threshold:
        return 0
    return (amount - threshold) * 1000 // threshold
