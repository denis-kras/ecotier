"""Late-filing and late-payment charges on tax that is overdue.

Money is in whole cents and periods are whole days. Rates are in basis
points, where 100 basis points are 1 percent.
"""


def late_interest(amount, days_late, annual_rate_bp, grace_days=0):
    """Return the simple interest on an overdue amount.

    Interest runs only for the days beyond the grace period. It is the amount
    times the annual rate times the chargeable days, divided by a year of 365
    days, rounded half up to a whole cent. When the payment is not later than
    the grace period there is no interest.

    Args:
        amount: The overdue amount in cents, an int that is not negative.
        days_late: The number of days after the due date, an int of 0 or more.
        annual_rate_bp: The yearly rate in basis points.
        grace_days: Days at the start that carry no interest. Defaults to 0.

    Returns:
        The interest in cents as an int.

    >>> late_interest(100000, 10, 500, 10)
    0
    >>> late_interest(0, 400, 500)
    0
    """
    chargeable = max(0, days_late - grace_days)
    scale = 10000 * 365
    return (amount * annual_rate_bp * chargeable * 2 + scale) // (2 * scale)


def surcharge(amount, days_late):
    """Return the surcharge for filing late.

    The surcharge is a share of the tax amount that depends on the delay: none
    for 0 days, 5 percent for 1 to 30 days, 10 percent for 31 to 90 days and
    20 percent for more than 90 days. The result is rounded up to a whole cent.

    Args:
        amount: The tax amount in cents, an int that is not negative.
        days_late: The days after the filing date, an int of 0 or more.

    Returns:
        The surcharge in cents as an int.

    >>> surcharge(10000, 0)
    0
    >>> surcharge(10000, 10)
    500
    """
    if days_late <= 0:
        return 0
    if days_late <= 30:
        percent = 5
    elif days_late <= 90:
        percent = 10
    else:
        percent = 20
    return -(-amount * percent // 100)


def penalty_cap(penalty, tax_due, cap_percent=100):
    """Limit a penalty to a share of the tax that is due.

    The penalty may not exceed cap_percent percent of the tax due, with the
    limit rounded down to a whole cent. A penalty below the limit is returned
    unchanged. The default for cap_percent is 100.

    Args:
        penalty: The calculated penalty in cents.
        tax_due: The tax that is due, in cents.
        cap_percent: The cap as a whole percent of tax_due. Defaults to 100.

    Returns:
        The penalty to charge, in cents.

    >>> penalty_cap(500, 1000)
    500
    >>> penalty_cap(5000, 1000)
    1000
    """
    return min(penalty, tax_due * cap_percent // 100)


def amnesty_discount(penalty, days_since_notice, window_days=30):
    """Return the penalty that is still owed under a prompt-payment amnesty.

    A penalty that is paid within window_days days after the notice, the last
    day included, is halved, with the half rounded up to a whole cent. Payment
    after that day pays the full penalty. The default window is 30 days.

    Args:
        penalty: The penalty in cents, an int that is not negative.
        days_since_notice: Days from the notice to the payment, 0 or more.
        window_days: The length of the amnesty window. Defaults to 30.

    Returns:
        The penalty to pay, in cents.

    >>> amnesty_discount(1001, 10)
    501
    >>> amnesty_discount(1000, 45)
    1000
    """
    if days_since_notice <= window_days:
        return (penalty + 1) // 2
    return penalty
