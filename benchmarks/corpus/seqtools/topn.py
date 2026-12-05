"""Selecting the largest values and best items from a collection.

Functions work on lists of comparable items and return new lists or numbers.
Arguments are never modified.
"""


def top_n(items, n, key=None):
    """Return the n largest items, biggest first.

    Items are ordered by key (or by themselves when key is None) from the
    largest to the smallest. Items with equal keys stay in their input order.
    When n is larger than the list, all items are returned, and n of 0 gives
    an empty list.

    Args:
        items: A list of comparable items, possibly empty.
        n: How many items to return, an int of 0 or more.
        key: A function from an item to its sort value, or None.

    Returns:
        A new list with at most n items.

    Raises:
        ValueError: If n is negative.

    >>> top_n([5, 1, 9, 7], 2)
    [9, 7]
    >>> top_n(["bb", "a", "ccc"], 1, key=len)
    ['ccc']
    """
    if n < 0:
        raise ValueError("n must not be negative")
    ordered = sorted(items, key=key, reverse=True)
    return ordered[:n]


def nth_distinct_largest(values, n):
    """Find the n-th largest value when equal values are counted once.

    The count starts at 1, so n of 1 is the maximum. Repeated values occupy
    only one place, which means [9, 9, 5] has 9 as its largest and 5 as its
    second largest. When the list has fewer than n different values the answer
    is None.

    Args:
        values: A list of comparable values, possibly empty.
        n: The place to look up, an int of at least 1.

    Returns:
        The value at that place, or None.

    Raises:
        ValueError: If n is smaller than 1.

    >>> nth_distinct_largest([4, 8, 2, 6], 2)
    6
    >>> nth_distinct_largest([4], 3)
    """
    if n < 1:
        raise ValueError("n must be at least 1")
    distinct = sorted(set(values), reverse=True)
    if n > len(distinct):
        return None
    return distinct[n - 1]


def top_share(values, n):
    """Compute how much of the total the n largest values make up.

    The result is the sum of the n largest values divided by the sum of all
    values, rounded to 3 decimal places. When the total is 0 the share is 0.0.
    An n larger than the list counts every value.

    Args:
        values: A list of numbers that are not negative, possibly empty.
        n: How many of the largest values to add up, an int of 0 or more.

    Returns:
        The share as a float from 0.0 to 1.0.

    Raises:
        ValueError: If n is negative.

    >>> top_share([50, 30, 20], 1)
    0.5
    >>> top_share([1, 1, 1], 2)
    0.667
    """
    if n < 0:
        raise ValueError("n must not be negative")
    total = sum(values)
    if total == 0:
        return 0.0
    best = sum(sorted(values, reverse=True)[:n])
    return round(best / total, 3)


def running_peaks(values):
    """List the values that set a new record while reading left to right.

    A value is a peak when it is strictly greater than every value before it,
    so a value equal to the current record is not a peak. The first value is
    always a peak. The peaks are returned in input order.

    Args:
        values: A list of comparable values, possibly empty.

    Returns:
        A new list of the peaks.

    >>> running_peaks([3, 1, 4, 4, 2, 6])
    [3, 4, 6]
    >>> running_peaks([])
    []
    """
    peaks = []
    for value in values:
        if not peaks or value > peaks[-1]:
            peaks.append(value)
    return peaks
