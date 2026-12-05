"""Depreciation of equipment for a small business, in dollars.

The depreciable base of an asset is its cost minus its salvage value, the
amount it is expected to be worth at the end of its useful life.
"""


def straight_line_annual(cost, salvage, life_years):
    """Return the yearly depreciation charge under the straight-line method.

    The charge is the depreciable base (cost minus salvage) divided by the
    useful life in years, rounded to 2 decimals. The salvage value is always
    deducted before dividing, so an asset with salvage equal to cost has a
    charge of 0.0.

    Args:
        cost: Purchase cost, not negative.
        salvage: Expected value at the end of life, from 0 up to cost.
        life_years: Useful life in years, a positive number.

    Returns:
        The yearly charge as a float rounded to 2 decimals.

    Raises:
        ValueError: If life_years is not positive or salvage is above cost.

    >>> straight_line_annual(12000, 0, 4)
    3000.0
    """
    if life_years <= 0 or salvage > cost:
        raise ValueError("life_years must be positive and salvage at most cost")
    return round((cost - salvage) / life_years, 2)


def book_value_after(cost, salvage, life_years, years_elapsed):
    """Return the book value of an asset after some time, straight line.

    The value falls evenly from cost to salvage over life_years. Part years
    count, so 2.5 years is allowed. After the end of the life the value stays
    at salvage and never goes below it. The result is rounded to 2 decimals.

    Args:
        cost: Purchase cost, not negative.
        salvage: Value at the end of life, from 0 up to cost.
        life_years: Useful life in years, a positive number.
        years_elapsed: Time since purchase in years, not negative.

    Returns:
        The book value as a float rounded to 2 decimals.

    >>> book_value_after(10000, 1000, 5, 2)
    6400.0
    >>> book_value_after(10000, 1000, 5, 9)
    1000.0
    """
    used = min(years_elapsed, life_years) / life_years
    return round(cost - (cost - salvage) * used, 2)


def sum_of_years_schedule(cost, salvage, life_years):
    """Return the yearly charges under the sum-of-the-years'-digits method.

    Year 1 has the largest charge and each later year has a smaller one. The
    weights are life_years, life_years - 1, down to 1, and a year's charge is
    its share of the depreciable base. Each charge is rounded to 2 decimals
    and the last one absorbs the rounding so that the charges add up to the
    depreciable base.

    Args:
        cost: Purchase cost, not negative.
        salvage: Value at the end of life, from 0 up to cost.
        life_years: Useful life in whole years, a positive int.

    Returns:
        A list of life_years floats, the first year first.

    >>> sum_of_years_schedule(1000, 1000, 3)
    [0.0, 0.0, 0.0]
    >>> sum_of_years_schedule(5000, 1000, 1)
    [4000.0]
    """
    base = cost - salvage
    weights = range(life_years, 0, -1)
    total = sum(weights)
    charges = [round(base * w / total, 2) for w in weights]
    charges[-1] = round(float(base) - sum(charges[:-1]), 2)
    return charges


def units_of_production_charge(cost, salvage, total_units, units_used):
    """Return the charge for a period under the units-of-production method.

    The depreciable base is spread over the lifetime output total_units, so
    the charge is the base times units_used / total_units, rounded to 2
    decimals. Using no units gives a charge of 0.0.

    Args:
        cost: Purchase cost, not negative.
        salvage: Value at the end of life, from 0 up to cost.
        total_units: Lifetime output of the asset, a positive number.
        units_used: Output in this period, from 0 up to total_units.

    Returns:
        The charge as a float rounded to 2 decimals.

    Raises:
        ValueError: If units_used is negative or above total_units.

    >>> units_of_production_charge(20000, 2000, 90000, 15000)
    3000.0
    """
    if units_used < 0 or units_used > total_units:
        raise ValueError("units_used must be between 0 and total_units")
    return round((cost - salvage) * units_used / total_units, 2)
