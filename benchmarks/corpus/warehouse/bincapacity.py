"""Capacity checks for storage bins: how much fits, how many bins, how full.

Volumes are in litres and weights in kilograms. Only whole units are ever
stored, so counts are whole numbers.
"""

import math


def units_per_bin(bin_volume, unit_volume, fill_factor=None):
    """Return how many units fit into one bin.

    Only the share of the bin given by fill_factor is usable, because stock
    cannot be packed to the brim. The usable volume is divided by the volume of
    one unit and the result is rounded down to a whole unit.

    Args:
        bin_volume: Volume of the bin in litres, a positive number.
        unit_volume: Volume of one unit in litres, a positive number.
        fill_factor: Usable share of the bin, above 0 and at most 1, or None
            for the default of 0.85.

    Returns:
        The number of units as an int.

    Raises:
        ValueError: If a volume is not positive or fill_factor is outside the
            range above 0 to 1.

    >>> units_per_bin(100, 2, 0.5)
    25
    >>> units_per_bin(60, 7, 1)
    8
    """
    if bin_volume <= 0 or unit_volume <= 0:
        raise ValueError("volumes must be positive")
    if fill_factor is None:
        fill_factor = 0.85
    if not 0 < fill_factor <= 1:
        raise ValueError("fill_factor must be above 0 and at most 1")
    return int(bin_volume * fill_factor // unit_volume)


def bins_needed(quantity, per_bin):
    """Return the number of bins required to hold a quantity of units.

    Every bin is filled up to per_bin units before the next bin is opened, and
    a partly filled last bin counts as a whole bin. A quantity of 0 needs no
    bins.

    Args:
        quantity: Units to store, an int that is not negative.
        per_bin: Units that one bin holds, an int of at least 1.

    Returns:
        The number of bins as an int.

    Raises:
        ValueError: If quantity is negative or per_bin is below 1.

    >>> bins_needed(25, 10)
    3
    >>> bins_needed(0, 10)
    0
    """
    if quantity < 0 or per_bin < 1:
        raise ValueError("quantity must not be negative and per_bin at least 1")
    return math.ceil(quantity / per_bin)


def fits_weight(unit_weights, max_kg):
    """Tell whether a set of units stays within the weight limit of a shelf.

    The units fit when their combined weight is at most max_kg, so a total
    exactly equal to the limit still fits. An empty set always fits.

    Args:
        unit_weights: A list of unit weights in kilograms, possibly empty.
        max_kg: The weight limit in kilograms, a number that is not negative.

    Returns:
        True when the load is within the limit and False otherwise.

    >>> fits_weight([10, 15.5, 4.5], 30)
    True
    >>> fits_weight([20, 20], 30)
    False
    """
    return sum(unit_weights) <= max_kg


def free_percent(bin_volume, used_volume):
    """Return the free space of a bin as a whole percentage.

    The free share is the unused volume divided by the bin volume, times 100,
    rounded down to a whole percent, so a bin that is 99.9 percent free reports
    99.

    Args:
        bin_volume: Volume of the bin in litres, a positive int.
        used_volume: Volume in use in litres, an int from 0 to bin_volume.

    Returns:
        The free percentage as an int from 0 to 100.

    Raises:
        ValueError: If bin_volume is not positive or used_volume is outside 0
            to bin_volume.

    >>> free_percent(200, 50)
    75
    >>> free_percent(300, 100)
    66
    """
    if bin_volume <= 0 or not 0 <= used_volume <= bin_volume:
        raise ValueError("used_volume must be from 0 to a positive bin_volume")
    return (bin_volume - used_volume) * 100 // bin_volume
