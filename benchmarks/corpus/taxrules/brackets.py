"""Progressive income tax over a table of brackets.

Money is in whole cents. A bracket table is a list of (upper_limit, rate)
pairs in ascending order of upper_limit. The rate is a whole percent. The
last pair has an upper_limit of None, which means no upper limit.
"""

DEFAULT_TABLE = [(1000000, 10), (4000000, 20), (None, 30)]


def tax_on_income(income, brackets):
    """Return the progressive tax on an income.

    Each slice of the income is taxed at the rate of the bracket that it falls
    in. A bracket covers the income above the previous upper limit, up to and
    including its own upper limit. The total over all slices is rounded half
    up to a whole cent, once, at the end.

    Args:
        income: The taxable income in cents, an int that is not negative.
        brackets: The bracket table, as described in the module docstring.

    Returns:
        The tax in cents as an int.

    Raises:
        ValueError: If income is negative.

    >>> tax_on_income(2000000, [(1000000, 10), (None, 20)])
    300000
    >>> tax_on_income(0, DEFAULT_TABLE)
    0
    """
    if income < 0:
        raise ValueError("income must not be negative")
    total = 0
    lower = 0
    for upper, rate in brackets:
        top = income if upper is None else min(income, upper)
        if top > lower:
            total += (top - lower) * rate
        if upper is None or income <= upper:
            break
        lower = upper
    return (total + 50) // 100


def marginal_rate(income, brackets):
    """Return the rate that applies to the next cent earned.

    An income that is exactly equal to the upper limit of a bracket is taxed
    in that bracket, so the rate of that bracket is returned for it. An income
    above every upper limit gets the rate of the last bracket.

    Args:
        income: The income in cents, an int that is not negative.
        brackets: The bracket table, as described in the module docstring.

    Returns:
        The rate as a whole percent.

    Raises:
        ValueError: If income is negative.

    >>> marginal_rate(500000, DEFAULT_TABLE)
    10
    >>> marginal_rate(5000000, DEFAULT_TABLE)
    30
    """
    if income < 0:
        raise ValueError("income must not be negative")
    for upper, rate in brackets:
        if upper is None or income <= upper:
            return rate
    return brackets[-1][1]


def effective_rate_bp(income, brackets):
    """Return the average tax rate in basis points.

    A basis point is one hundredth of a percent. The rate is the tax divided
    by the income, times 10000, rounded half up to a whole basis point. An
    income of 0 has an effective rate of 0.

    Args:
        income: The income in cents, an int that is not negative.
        brackets: The bracket table, as described in the module docstring.

    Returns:
        The effective rate in basis points as an int.

    >>> effective_rate_bp(2000000, [(1000000, 10), (None, 20)])
    1500
    >>> effective_rate_bp(0, DEFAULT_TABLE)
    0
    """
    if income == 0:
        return 0
    tax = tax_on_income(income, brackets)
    return (tax * 20000 + income) // (2 * income)


def bracket_headroom(income, brackets):
    """Return how much more income fits in the current bracket.

    The headroom is the upper limit of the bracket that the income falls in,
    minus the income, in cents. An income exactly at an upper limit is still
    in that bracket and has a headroom of 0. In the last bracket, which has
    no upper limit, the result is None.

    Args:
        income: The income in cents, an int that is not negative.
        brackets: The bracket table, as described in the module docstring.

    Returns:
        The headroom in cents as an int, or None for the last bracket.

    >>> bracket_headroom(400000, [(1000000, 10), (None, 20)])
    600000
    >>> bracket_headroom(5000000, DEFAULT_TABLE) is None
    True
    """
    for upper, _rate in brackets:
        if upper is None:
            return None
        if income <= upper:
            return upper - income
    return None
