"""Scale recipes between serving sizes and convert ingredient amounts.

Amounts are plain numbers. Ingredient lists are lists of (name, amount) pairs.
"""

_GRAMS = {"g": 1.0, "kg": 1000.0, "oz": 28.35, "lb": 453.6}


def scale_quantity(amount, from_servings, to_servings):
    """Scale an ingredient amount from one number of servings to another.

    The result is amount * to_servings / from_servings, rounded to 2 decimals.
    Both serving counts must be positive: a count of zero or less is an error.

    Args:
        amount: The amount written for from_servings servings, a number.
        from_servings: The serving count that the amount is written for.
        to_servings: The serving count that is wanted.

    Returns:
        The scaled amount as a float.

    Raises:
        ValueError: If from_servings or to_servings is not positive.

    >>> scale_quantity(200, 4, 6)
    300.0
    >>> scale_quantity(1, 3, 1)
    0.33
    """
    if from_servings <= 0 or to_servings <= 0:
        raise ValueError("serving counts must be positive")
    return round(amount * to_servings / from_servings, 2)


def to_grams(amount, unit):
    """Convert an amount in a weight unit to grams.

    The units are g (1 g), kg (1000 g), oz (28.35 g) and lb (453.6 g). The unit
    is case-insensitive and surrounding whitespace is ignored. The result is
    rounded to 1 decimal.

    Args:
        amount: The amount in the given unit, a number.
        unit: One of "g", "kg", "oz" and "lb".

    Returns:
        The weight in grams as a float.

    Raises:
        ValueError: If the unit is not one of the four above.

    >>> to_grams(2, "kg")
    2000.0
    >>> to_grams(4, "oz")
    113.4
    """
    key = unit.strip().lower()
    if key not in _GRAMS:
        raise ValueError("unknown unit: " + repr(unit))
    return round(amount * _GRAMS[key], 1)


def round_to_quarter(teaspoons):
    """Round an amount of teaspoons to the nearest quarter teaspoon.

    The result is a multiple of 0.25. An amount exactly halfway between two
    quarters is rounded up, to the larger one.

    Args:
        teaspoons: The amount in teaspoons, a number that is not negative.

    Returns:
        The rounded amount as a float.

    Raises:
        ValueError: If teaspoons is negative.

    >>> round_to_quarter(1.3)
    1.25
    >>> round_to_quarter(0.9)
    1.0
    """
    if teaspoons < 0:
        raise ValueError("teaspoons must not be negative")
    return int(teaspoons * 4 + 0.5) / 4


def merge_ingredients(items):
    """Combine a list of (name, amount) pairs into one pair per ingredient.

    Names are compared ignoring case and surrounding whitespace, and the names
    in the result are lower case and stripped. The amounts of equal names are
    added up. The result is sorted by name.

    Args:
        items: A list of (name, amount) pairs, possibly empty.

    Returns:
        A new list of (name, amount) tuples, sorted by name.

    >>> merge_ingredients([("Flour", 100), ("sugar", 50), ("flour ", 150)])
    [('flour', 250), ('sugar', 50)]
    >>> merge_ingredients([])
    []
    """
    totals = {}
    for name, amount in items:
        key = name.strip().lower()
        totals[key] = totals.get(key, 0) + amount
    return sorted(totals.items())
