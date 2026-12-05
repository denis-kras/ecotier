"""Quantiles and percentile ranks for plain lists of numbers.

Inputs are never modified and need not be sorted. Every function raises
ValueError when it is given an empty list.
"""

import math


def _ordered(values):
    if not values:
        raise ValueError("values must not be empty")
    return sorted(values)


def linear_quantile(values, q):
    """Return the quantile q of the values by linear interpolation.

    The values are sorted and the position is q * (n - 1), counted from 0.
    When the position falls between two sorted values the result is
    interpolated linearly between them. q = 0 gives the smallest value and
    q = 1 gives the largest value.

    Args:
        values: A non-empty list of numbers, in any order.
        q: The quantile, a number from 0 to 1 inclusive.

    Returns:
        The quantile as a float.

    Raises:
        ValueError: If values is empty or q is outside 0 to 1.

    >>> linear_quantile([1, 2, 3, 4], 0.5)
    2.5
    >>> linear_quantile([10, 20, 30], 1)
    30.0
    """
    data = _ordered(values)
    if not 0 <= q <= 1:
        raise ValueError("q must be between 0 and 1")
    pos = q * (len(data) - 1)
    low = math.floor(pos)
    high = min(low + 1, len(data) - 1)
    return float(data[low] + (data[high] - data[low]) * (pos - low))


def nearest_rank(values, percent):
    """Return the nearest-rank percentile of the values.

    The rank is percent / 100 * n rounded up to a whole number, and the
    result is the sorted value at that rank, where rank 1 is the smallest.
    A percent of 0 returns the smallest value. The result is always one of
    the input values and is never interpolated.

    Args:
        values: A non-empty list of numbers, in any order.
        percent: The percentile, a number from 0 to 100 inclusive.

    Returns:
        One of the values.

    Raises:
        ValueError: If values is empty or percent is outside 0 to 100.

    >>> nearest_rank([15, 20, 35, 40, 50], 40)
    20
    >>> nearest_rank([3, 1, 2], 100)
    3
    """
    data = _ordered(values)
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    rank = max(1, math.ceil(percent * len(data) / 100))
    return data[rank - 1]


def percentile_of_score(values, score):
    """Return the percentage of the values that are at or below a score.

    A value equal to the score counts as being at or below it. The result
    is 100 times the count divided by the number of values, rounded to one
    decimal place with Python's round.

    Args:
        values: A non-empty list of numbers, in any order.
        score: The number to compare with.

    Returns:
        The percentage as a float from 0.0 to 100.0.

    Raises:
        ValueError: If values is empty.

    >>> percentile_of_score([1, 2, 3, 4], 2.5)
    50.0
    >>> percentile_of_score([5, 6], 1)
    0.0
    """
    data = _ordered(values)
    count = sum(1 for v in data if v <= score)
    return round(100.0 * count / len(data), 1)


def iqr_spread(values):
    """Return the interquartile range of the values.

    The range is the 0.75 quantile minus the 0.25 quantile, both computed
    by linear interpolation between the sorted values at position
    q * (n - 1). At least two values are required.

    Args:
        values: A list of at least two numbers, in any order.

    Returns:
        The spread as a float that is not negative.

    Raises:
        ValueError: If there are fewer than two values.

    >>> iqr_spread([1, 2, 3, 4, 5])
    2.0
    >>> iqr_spread([1, 2, 3, 4])
    1.5
    """
    data = _ordered(values)
    if len(data) < 2:
        raise ValueError("at least two values are required")
    return linear_quantile(data, 0.75) - linear_quantile(data, 0.25)
