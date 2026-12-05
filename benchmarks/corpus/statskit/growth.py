"""Growth rates and projections, with rates written as percent.

A rate of 5 means 5 percent, not 0.05. Money-like results are rounded to
two decimals and nothing here reads the clock.
"""

import math


def percent_change(old, new):
    """Return the percentage change from an old value to a new value.

    The change is (new - old) divided by the absolute value of old, times
    100, rounded to 2 decimals with Python's round. Dividing by the
    absolute value means that going from -50 to -25 is a rise of 50.0.

    Args:
        old: The starting value, a number that is not 0.
        new: The final value.

    Returns:
        The change in percent as a float. A fall is negative.

    Raises:
        ValueError: If old is 0.

    >>> percent_change(80, 100)
    25.0
    >>> percent_change(-50, -25)
    50.0
    """
    if old == 0:
        raise ValueError("old must not be 0")
    return round((new - old) / abs(old) * 100, 2)


def cagr(start, end, years):
    """Return the compound annual growth rate in percent.

    The rate is ((end / start) ** (1 / years) - 1) * 100, rounded to 2
    decimals with Python's round. The number of years may be fractional.

    Args:
        start: The starting value, above 0.
        end: The final value, above 0.
        years: The length of the period in years, above 0.

    Returns:
        The yearly rate in percent as a float. A decline is negative.

    Raises:
        ValueError: If start, end or years is not above 0.

    >>> cagr(100, 121, 2)
    10.0
    >>> cagr(200, 100, 1)
    -50.0
    """
    if start <= 0 or end <= 0 or years <= 0:
        raise ValueError("start, end and years must be above 0")
    return round(((end / start) ** (1 / years) - 1) * 100, 2)


def project_value(start, rate_percent, periods):
    """Return a starting value grown at a fixed rate for some periods.

    The result is start * (1 + rate_percent / 100) ** periods, rounded to
    2 decimals with Python's round. With 0 periods the start is returned
    (rounded). A rate below 0 shrinks the value.

    Args:
        start: The starting value, a number.
        rate_percent: The rate per period in percent, above -100.
        periods: The number of periods, an int that is not negative.

    Returns:
        The projected value as a float.

    Raises:
        ValueError: If rate_percent is -100 or lower or periods is negative.

    >>> project_value(1000, 5, 2)
    1102.5
    >>> project_value(200, -50, 1)
    100.0
    """
    if rate_percent <= -100 or periods < 0:
        raise ValueError("rate must be above -100 and periods not negative")
    return round(start * (1 + rate_percent / 100) ** periods, 2)


def doubling_time(rate_percent):
    """Return the number of periods that it takes to double a value.

    The exact time is ln(2) / ln(1 + rate_percent / 100). The result is
    that time rounded up to a whole number of periods, because a partly
    finished period does not count as reached.

    Args:
        rate_percent: The growth rate per period in percent, above 0.

    Returns:
        The number of periods as an int of at least 1.

    Raises:
        ValueError: If rate_percent is not above 0.

    >>> doubling_time(100)
    1
    >>> doubling_time(50)
    2
    """
    if rate_percent <= 0:
        raise ValueError("rate_percent must be above 0")
    return math.ceil(math.log(2) / math.log(1 + rate_percent / 100))
