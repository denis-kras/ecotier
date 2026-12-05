"""Safety stock sizing from demand variability and a target service level.

Demand figures are units per day. The service level is a fraction between 0
and 1. The functions are pure and use only the standard library.
"""

import math

_Z_TABLE = ((0.90, 1.28), (0.95, 1.65), (0.99, 2.33))


def service_z(service_level):
    """Return the z-score for a cycle service level.

    The table is 0.90 for 1.28, 0.95 for 1.65 and 0.99 for 2.33. A level that
    is not in the table takes the z-score of the next higher table level, so
    0.92 gives 1.65 and any level up to 0.90 gives 1.28.

    Args:
        service_level: Target service level, a number above 0 and at most
            0.99.

    Returns:
        The z-score as a float.

    Raises:
        ValueError: If service_level is not above 0 or is above 0.99.

    >>> service_z(0.95)
    1.65
    >>> service_z(0.92)
    1.65
    """
    if service_level <= 0 or service_level > 0.99:
        raise ValueError("service_level must be above 0 and at most 0.99")
    for level, z in _Z_TABLE:
        if service_level <= level:
            return z


def demand_std(samples):
    """Return the sample standard deviation of daily demand.

    The variance is the sum of squared deviations from the mean divided by one
    less than the number of samples. The result is rounded to 2 decimals. With
    fewer than 2 samples there is no spread to measure and the result is 0.0.

    Args:
        samples: A list of daily demand figures, possibly empty.

    Returns:
        The standard deviation as a float.

    >>> demand_std([5, 5, 5])
    0.0
    >>> demand_std([4])
    0.0
    """
    n = len(samples)
    if n < 2:
        return 0.0
    mean = sum(samples) / n
    total = sum((x - mean) ** 2 for x in samples)
    return round(math.sqrt(total / (n - 1)), 2)


def safety_stock(z, daily_std, lead_days):
    """Return the safety stock needed to cover demand variation over the lead time.

    The amount is z times daily_std times the square root of lead_days. It is
    rounded up to a whole unit, so any fractional need costs one more unit.

    Args:
        z: The service z-score, a number that is not negative.
        daily_std: Standard deviation of daily demand, not negative.
        lead_days: Lead time in days, not negative.

    Returns:
        The safety stock in whole units, an int.

    Raises:
        ValueError: If z, daily_std or lead_days is negative.

    >>> safety_stock(2.0, 10, 4)
    40
    >>> safety_stock(1.0, 7, 1)
    7
    """
    if z < 0 or daily_std < 0 or lead_days < 0:
        raise ValueError("arguments must not be negative")
    need = z * daily_std * math.sqrt(lead_days)
    return math.ceil(round(need, 9))


def stockout_risk(service_level):
    """Return the chance of a stockout in a cycle, as a percentage.

    The risk is 100 times one minus the service level, rounded to 1 decimal.

    Args:
        service_level: Target service level, a number from 0 to 1.

    Returns:
        The risk in percent as a float.

    Raises:
        ValueError: If service_level is outside 0 to 1.

    >>> stockout_risk(0.9)
    10.0
    >>> stockout_risk(0.975)
    2.5
    """
    if not 0 <= service_level <= 1:
        raise ValueError("service_level must be from 0 to 1")
    return round((1 - service_level) * 100, 1)
