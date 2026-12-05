"""Weighted averages for paired lists of values and weights.

The two lists are parallel: weights[i] belongs to values[i]. Weights are
numbers that are not negative, and their sum must be above zero.
"""

import math


def _check(values, weights):
    if len(values) != len(weights):
        raise ValueError("values and weights must have the same length")
    if any(w < 0 for w in weights):
        raise ValueError("weights must not be negative")
    if sum(weights) <= 0:
        raise ValueError("the weights must add up to more than zero")


def weighted_mean(values, weights):
    """Return the weighted arithmetic mean.

    The result is the sum of value * weight divided by the sum of the
    weights. A value with weight 0 has no influence on the result.

    Args:
        values: A list of numbers.
        weights: A list of non-negative numbers as long as values.

    Returns:
        The mean as a float.

    Raises:
        ValueError: If the lists differ in length, a weight is negative, or
            the weights add up to 0.

    >>> weighted_mean([80, 90], [1, 3])
    87.5
    >>> weighted_mean([5, 100], [2, 0])
    5.0
    """
    _check(values, weights)
    return sum(v * w for v, w in zip(values, weights)) / sum(weights)


def weighted_median(values, weights):
    """Return the weighted median.

    The values are sorted, keeping each weight with its value. The result
    is the first value in that order whose cumulative weight is at least
    half of the total weight, so a cumulative weight of exactly half is
    enough. Ties in value are taken in input order.

    Args:
        values: A list of numbers.
        weights: A list of non-negative numbers as long as values.

    Returns:
        One of the values.

    Raises:
        ValueError: If the lists differ in length, a weight is negative, or
            the weights add up to 0.

    >>> weighted_median([1, 2, 3], [1, 1, 3])
    3
    >>> weighted_median([9, 4], [5, 1])
    9
    """
    _check(values, weights)
    total = sum(weights)
    running = 0
    for v, w in sorted(zip(values, weights), key=lambda p: p[0]):
        running += w
        if running * 2 >= total:
            return v


def weighted_geometric_mean(values, weights):
    """Return the weighted geometric mean, rounded to 6 decimals.

    The result is exp(sum(weight * ln(value)) / sum(weights)). All values
    must be above zero, including those with weight 0.

    Args:
        values: A list of positive numbers.
        weights: A list of non-negative numbers as long as values.

    Returns:
        The mean as a float rounded to 6 decimal places.

    Raises:
        ValueError: If a value is not above 0, the lists differ in length, a
            weight is negative, or the weights add up to 0.

    >>> weighted_geometric_mean([2, 8], [1, 1])
    4.0
    >>> weighted_geometric_mean([5], [3])
    5.0
    """
    _check(values, weights)
    if any(v <= 0 for v in values):
        raise ValueError("values must be above zero")
    logs = sum(w * math.log(v) for v, w in zip(values, weights))
    return round(math.exp(logs / sum(weights)), 6)


def normalize_weights(weights):
    """Scale the weights so that they add up to 1.

    Each weight is divided by the sum of all weights, so the order and the
    ratios between weights are kept. An empty list is an error because it
    has no sum.

    Args:
        weights: A non-empty list of non-negative numbers.

    Returns:
        A list of floats with the same length that adds up to 1.0.

    Raises:
        ValueError: If a weight is negative or the weights add up to 0.

    >>> normalize_weights([1, 1, 2])
    [0.25, 0.25, 0.5]
    >>> normalize_weights([0, 5])
    [0.0, 1.0]
    """
    _check(weights, weights)
    total = sum(weights)
    return [w / total for w in weights]
