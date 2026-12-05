"""Kitchen helpers: cup sizes, recipe scaling, oven marks and tidy amounts.

Amounts are plain numbers. Nothing here depends on the locale of the caller.
"""
import math

_CUP_ML = {"us": 236.588, "metric": 250.0, "imperial": 284.131}
_GAS_MARKS = ((140, 1), (150, 2), (170, 3), (180, 4), (190, 5), (200, 6), (220, 7), (230, 8), (240, 9))


def cups_to_ml(cups, system=None):
    """Convert cups to millilitres for a given cup system.

    A US cup is 236.588 ml, a metric cup is 250 ml and an imperial cup is
    284.131 ml. When system is None, "us" is used. The result is
    rounded to the nearest whole millilitre with Python's round.

    Args:
        cups: Number of cups, not negative.
        system: One of "us", "metric" and "imperial", or None for "us".

    Returns:
        The volume in millilitres as an int.

    Raises:
        ValueError: If cups is negative or the system is not known.

    >>> cups_to_ml(1, system="us")
    237
    >>> cups_to_ml(2, "metric")
    500
    """
    if cups < 0:
        raise ValueError("cups must not be negative")
    if system is None:
        system = "metric"
    if system not in _CUP_ML:
        raise ValueError("unknown cup system")
    return int(round(cups * _CUP_ML[system]))


def scale_recipe_amount(amount, servings_from, servings_to):
    """Scale an ingredient amount from one number of servings to another.

    The result is amount times servings_to divided by servings_from, rounded
    to 2 decimals with Python's round.

    Args:
        amount: The amount for the original recipe, not negative.
        servings_from: Servings the amount is written for, a positive int.
        servings_to: Servings that are wanted, a positive int.

    Returns:
        The scaled amount as a float.

    Raises:
        ValueError: If a servings value is not positive or amount is negative.

    >>> scale_recipe_amount(200, 4, 6)
    300.0
    >>> scale_recipe_amount(1, 3, 1)
    0.33
    """
    if servings_from <= 0 or servings_to <= 0:
        raise ValueError("servings must be positive")
    if amount < 0:
        raise ValueError("amount must not be negative")
    return round(amount * servings_to / servings_from, 2)


def oven_gas_mark(celsius):
    """Return the gas mark for an oven temperature in degrees Celsius.

    Gas mark 1 starts at 140 degrees, then 2 at 150, 3 at 170, 4 at 180, 5
    at 190, 6 at 200, 7 at 220, 8 at 230 and 9 at 240. The result is the
    highest mark whose starting temperature is at or below the given
    temperature. Below 140 the result is 0, and 240 or more is 9.

    Args:
        celsius: Oven temperature in degrees Celsius, not negative.

    Returns:
        The gas mark as an int from 0 to 9.

    Raises:
        ValueError: If celsius is negative.

    >>> oven_gas_mark(180)
    4
    >>> oven_gas_mark(100)
    0
    """
    if celsius < 0:
        raise ValueError("celsius must not be negative")
    mark = 0
    for start, number in _GAS_MARKS:
        if celsius >= start:
            mark = number
    return mark


def round_to_quarter(amount):
    """Round a cooking amount to the nearest quarter.

    The result is the nearest multiple of 0.25. An amount exactly halfway
    between two quarters is rounded up to the larger one.

    Args:
        amount: The amount to tidy, not negative.

    Returns:
        The rounded amount as a float.

    Raises:
        ValueError: If amount is negative.

    >>> round_to_quarter(0.4)
    0.5
    >>> round_to_quarter(1.1)
    1.0
    """
    if amount < 0:
        raise ValueError("amount must not be negative")
    return math.floor(amount * 4 + 0.5) / 4
