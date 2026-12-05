"""Invoice line items: tax, line totals and invoice subtotals in whole cents.

Money is an int number of cents and tax rates are whole percents. Nothing
here keeps state or reads the clock.
"""


def tax_amount(net_cents, rate_percent):
    """Return the tax due on a net amount.

    The tax is net_cents times rate_percent divided by 100, rounded half up
    to a whole cent: a value exactly halfway between two cents goes to the
    higher one. A rate of 0 gives a tax of 0.

    Args:
        net_cents: Net amount in cents, an int that is not negative.
        rate_percent: Tax rate in whole percent, an int that is not negative.

    Returns:
        The tax in cents as an int.

    Raises:
        ValueError: If net_cents or rate_percent is negative.

    >>> tax_amount(1000, 20)
    200
    >>> tax_amount(1000, 5)
    50
    """
    if net_cents < 0 or rate_percent < 0:
        raise ValueError("net_cents and rate_percent must not be negative")
    return (net_cents * rate_percent * 2 + 100) // 200


def line_total(quantity, unit_cents, rate_percent=0):
    """Return the gross total of one invoice line.

    The net amount is quantity times unit_cents. The result is the net amount
    plus the tax on it, where the tax is worked out once for the whole line
    (not per unit) at rate_percent, which defaults to 0.

    Args:
        quantity: Number of units, an int that is at least 1.
        unit_cents: Price of one unit in cents, an int that is not negative.
        rate_percent: Tax rate in whole percent. Defaults to 0.

    Returns:
        The gross line total in cents as an int.

    Raises:
        ValueError: If quantity is less than 1.

    >>> line_total(3, 250)
    750
    >>> line_total(4, 500, 20)
    2400
    """
    if quantity < 1:
        raise ValueError("quantity must be at least 1")
    net = quantity * unit_cents
    return net + tax_amount(net, rate_percent)


def split_gross(gross_cents, rate_percent):
    """Split a tax-inclusive price into its net part and its tax part.

    The net part is gross_cents times 100 divided by (100 plus rate_percent),
    rounded to the nearest cent with halves rounded up. The tax part is
    whatever remains, so the two parts always add up to gross_cents exactly.

    Args:
        gross_cents: Tax-inclusive amount in cents, an int, not negative.
        rate_percent: Tax rate in whole percent, an int, not negative.

    Returns:
        A tuple (net_cents, tax_cents) of ints.

    >>> split_gross(1200, 20)
    (1000, 200)
    >>> split_gross(500, 0)
    (500, 0)
    """
    divisor = 100 + rate_percent
    net = (gross_cents * 200 + divisor) // (2 * divisor)
    return net, gross_cents - net


def invoice_subtotal(lines):
    """Add up the net amounts of invoice lines.

    Each line is a pair (quantity, unit_cents). A line adds quantity times
    unit_cents, so a line with a negative quantity is a return and subtracts
    from the subtotal. An empty list gives 0. The subtotal may be negative.

    Args:
        lines: A list of (quantity, unit_cents) pairs of ints.

    Returns:
        The subtotal in cents as an int.

    >>> invoice_subtotal([(2, 150), (1, 400)])
    700
    >>> invoice_subtotal([])
    0
    """
    return sum(quantity * unit for quantity, unit in lines)
