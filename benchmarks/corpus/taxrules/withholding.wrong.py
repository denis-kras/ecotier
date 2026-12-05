"""Tax withheld at source from payments to contractors and foreign payees.

Money is in whole cents. Rates are in basis points, where one basis point is
one hundredth of a percent, so 1500 means 15 percent.
"""

MAX_RATE_BP = 10000


def withholding_amount(gross, rate_bp, threshold=0):
    """Return the tax to withhold from a payment.

    A payment up to and including the threshold has nothing withheld. A larger
    payment is withheld on its whole amount, not only on the part above the
    threshold. The result is rounded down to a whole cent.

    Args:
        gross: The gross payment in cents, an int that is not negative.
        rate_bp: The withholding rate in basis points, from 0 to 10000.
        threshold: The largest payment in cents that is not withheld on.
            Defaults to 0.

    Returns:
        The amount to withhold in cents as an int.

    Raises:
        ValueError: If gross is negative or rate_bp is outside 0 to 10000.

    >>> withholding_amount(500, 1500, 1000)
    0
    >>> withholding_amount(10000, 1500)
    1500
    """
    if gross < 0:
        raise ValueError("gross must not be negative")
    if not 0 <= rate_bp <= MAX_RATE_BP:
        raise ValueError("rate_bp must be 0 to 10000")
    if gross <= threshold:
        return 0
    return (gross - threshold) * rate_bp // 10000


def net_payment(gross, rate_bp, threshold=0):
    """Return what the payee receives after the withholding.

    This is the gross payment minus the tax withheld under the same rules as
    withholding_amount, so a payment up to and including the threshold is paid
    out in full.

    Args:
        gross: The gross payment in cents, an int that is not negative.
        rate_bp: The withholding rate in basis points, from 0 to 10000.
        threshold: The largest payment in cents that is not withheld on.
            Defaults to 0.

    Returns:
        The amount paid out in cents as an int.

    >>> net_payment(10000, 1500)
    8500
    >>> net_payment(900, 3000, 1000)
    900
    """
    return gross - withholding_amount(gross, rate_bp, threshold)


def gross_up(net, rate_bp):
    """Return the gross payment that leaves a wanted net after withholding.

    The gross is the net divided by one minus the rate, rounded up to a whole
    cent so that the payee never receives less than the wanted net. The
    threshold is not considered.

    Args:
        net: The wanted net amount in cents, an int that is not negative.
        rate_bp: The withholding rate in basis points, from 0 to 9999.

    Returns:
        The gross payment in cents as an int.

    Raises:
        ValueError: If net is negative or rate_bp is outside 0 to 9999.

    >>> gross_up(8500, 1500)
    10000
    >>> gross_up(1000, 0)
    1000
    """
    if net < 0:
        raise ValueError("net must not be negative")
    if not 0 <= rate_bp < MAX_RATE_BP:
        raise ValueError("rate_bp must be 0 to 9999")
    keep = MAX_RATE_BP - rate_bp
    return -(-net * MAX_RATE_BP // keep)


def treaty_rate_bp(standard_bp, treaty_bp=None):
    """Return the withholding rate that applies to a foreign payee.

    When a treaty rate is given and it is lower than the standard rate, the
    treaty rate applies. A treaty rate that is equal to or higher than the
    standard rate is ignored, and so is a missing one (None).

    Args:
        standard_bp: The standard rate in basis points.
        treaty_bp: The treaty rate in basis points, or None. Defaults to None.

    Returns:
        The applicable rate in basis points.

    >>> treaty_rate_bp(2500, 1000)
    1000
    >>> treaty_rate_bp(2500)
    2500
    """
    if treaty_bp is None or treaty_bp >= standard_bp:
        return standard_bp
    return treaty_bp
