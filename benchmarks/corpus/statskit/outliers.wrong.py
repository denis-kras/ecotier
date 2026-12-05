"""Outlier rules: Tukey fences and z-scores for lists of numbers.

Quartiles here are the hinges: the lists are sorted, split in a lower and
an upper half of n // 2 values each (the middle value of an odd list is in
neither half), and each quartile is the median of its half.
"""

import math


def _median(sorted_part):
    n = len(sorted_part)
    mid = n // 2
    if n % 2:
        return float(sorted_part[mid])
    return (sorted_part[mid - 1] + sorted_part[mid]) / 2


def iqr_fences(values, k=1.5):
    """Return the lower and upper Tukey fence of the values.

    With q1 and q3 the hinge quartiles and iqr = q3 - q1, the fences are
    q1 - k * iqr and q3 + k * iqr.

    Args:
        values: A list of at least two numbers, in any order.
        k: Fence width in units of iqr, a number that is not negative.
            Defaults to 1.5.

    Returns:
        A tuple (lower, upper) of floats.

    Raises:
        ValueError: If there are fewer than two values or k is negative.

    >>> iqr_fences([1, 2, 3, 4, 5, 6, 7, 8, 100])
    (-5.0, 15.0)
    """
    if len(values) < 2:
        raise ValueError("at least two values are required")
    if k < 0:
        raise ValueError("k must not be negative")
    data = sorted(values)
    half = len(data) // 2
    q1 = _median(data[:half])
    q3 = _median(data[len(data) - half:])
    spread = q3 - q1
    return (q1 - k * spread, q3 + k * spread)


def flag_outliers(values, k=1.5):
    """Return the positions of the values that lie outside the fences.

    A value is an outlier only when it is strictly below the lower fence or
    strictly above the upper fence, so a value exactly on a fence is not
    flagged. The fences are those of iqr_fences with the same k.

    Args:
        values: A list of at least two numbers, in any order.
        k: Fence width in units of iqr. Defaults to 1.5.

    Returns:
        A list of indexes into values, in increasing order.

    Raises:
        ValueError: If there are fewer than two values or k is negative.

    >>> flag_outliers([1, 2, 3, 4, 5, 6, 7, 8, 100])
    [8]
    """
    low, high = iqr_fences(values, k)
    return [i for i, v in enumerate(values) if v <= low or v >= high]


def winsorize_fences(values, k=1.5):
    """Clamp every value into the interval between the two fences.

    Values below the lower fence become the lower fence and values above
    the upper fence become the upper fence. Other values are kept. The
    order of the list is preserved and the input is not modified.

    Args:
        values: A list of at least two numbers.
        k: Fence width in units of iqr. Defaults to 1.5.

    Returns:
        A new list of floats as long as values.

    Raises:
        ValueError: If there are fewer than two values or k is negative.

    >>> winsorize_fences([1, 2, 3, 4, 5, 6, 7, 8, 100])[-2:]
    [8.0, 15.0]
    """
    low, high = iqr_fences(values, k)
    return [float(min(max(v, low), high)) for v in values]


def zscore_outliers(values, threshold=3.0):
    """Return the positions of values with a large z-score.

    The z-score of a value is its distance from the mean divided by the
    population standard deviation (divisor n). A value is flagged when the
    absolute z-score is greater than the threshold. If the standard
    deviation is 0 nothing is flagged.

    Args:
        values: A non-empty list of numbers.
        threshold: Limit for the absolute z-score. Defaults to 3.0.

    Returns:
        A list of indexes, in increasing order.

    Raises:
        ValueError: If values is empty.

    >>> zscore_outliers([10] * 9 + [50], 2)
    [9]
    """
    if not values:
        raise ValueError("values must not be empty")
    n = len(values)
    mean = sum(values) / n
    std = math.sqrt(sum((v - mean) ** 2 for v in values) / n)
    if std == 0:
        return []
    return [i for i, v in enumerate(values) if abs(v - mean) / std > threshold]
