"""Compound growth of savings and investments, in dollars.

Rates are annual percentages (5 means 5 percent a year). Results are floats
rounded as each function states.
"""

import math


def compound_value(principal, annual_rate_pct, years, periods_per_year=None):
    """Return what a deposit grows to with periodic compounding.

    Interest is compounded periods_per_year times a year, each period earning
    the annual rate divided by periods_per_year. When periods_per_year is None
    it defaults to 12 (monthly). The result is rounded to 2 decimals.

    Args:
        principal: Starting amount, not negative.
        annual_rate_pct: Annual rate in percent, not negative.
        years: Time in years, a number that is not negative.
        periods_per_year: Compounding periods in a year, a positive int, or
            None for the default of 12.

    Returns:
        The final amount as a float rounded to 2 decimals.

    Raises:
        ValueError: If periods_per_year is given and is not positive.

    >>> compound_value(1000, 5, 1, periods_per_year=1)
    1050.0
    >>> compound_value(500, 0, 10)
    500.0
    """
    if periods_per_year is None:
        periods_per_year = 12
    if periods_per_year <= 0:
        raise ValueError("periods_per_year must be positive")
    growth = (1 + annual_rate_pct / 100 / periods_per_year) ** (years * periods_per_year)
    return round(principal * growth, 2)


def effective_annual_rate(nominal_pct, periods_per_year):
    """Return the yearly rate that a nominal rate really delivers.

    The nominal rate is split evenly over the compounding periods and the
    growth over one year is converted back to a percentage. The result is
    rounded to 3 decimals, and with one period a year it equals the nominal
    rate.

    Args:
        nominal_pct: Nominal annual rate in percent, not negative.
        periods_per_year: Compounding periods in a year, a positive int.

    Returns:
        The effective annual rate in percent as a float.

    Raises:
        ValueError: If periods_per_year is not positive.

    >>> effective_annual_rate(12, 12)
    12.683
    >>> effective_annual_rate(6, 1)
    6.0
    """
    if periods_per_year < 1:
        raise ValueError("periods_per_year must be at least 1")
    growth = (1 + nominal_pct / 100 / periods_per_year) ** periods_per_year
    return round((growth - 1) * 100, 3)


def years_to_double(annual_rate_pct):
    """Return how many years it takes money to double at a yearly rate.

    Interest compounds once a year. The answer is the exact logarithmic
    figure, rounded to 1 decimal, not the rule of 72 approximation.

    Args:
        annual_rate_pct: Annual rate in percent, greater than 0.

    Returns:
        The number of years as a float rounded to 1 decimal.

    Raises:
        ValueError: If the rate is 0 or negative.

    >>> years_to_double(10)
    7.3
    """
    if annual_rate_pct <= 0:
        raise ValueError("rate must be positive")
    return round(math.log(2) / math.log(1 + annual_rate_pct / 100), 1)


def real_return(nominal_pct, inflation_pct):
    """Return an investment return after taking inflation into account.

    The real return is (1 + nominal) / (1 + inflation) - 1 with both rates as
    fractions, which is not the plain difference of the two percentages. The
    result is in percent, rounded to 2 decimals, and may be negative.

    Args:
        nominal_pct: Nominal return in percent.
        inflation_pct: Inflation rate in percent, above -100.

    Returns:
        The real return in percent as a float rounded to 2 decimals.

    Raises:
        ValueError: If inflation_pct is -100 or lower.

    >>> real_return(5, 2)
    2.94
    """
    if inflation_pct <= -100:
        raise ValueError("inflation must be above -100")
    return round(((1 + nominal_pct / 100) / (1 + inflation_pct / 100) - 1) * 100, 2)
