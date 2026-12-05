"""Running totals and other cumulative figures over a list of numbers.

Every function returns a new list that is as long as its input and keeps
the order of the input. Inputs are never modified.
"""


def running_total(values, start=0):
    """Return the cumulative sums of the values.

    Entry i is start plus values[0] up to and including values[i]. The
    start is added once, at the beginning, and is not a separate entry.

    Args:
        values: A list of numbers, possibly empty.
        start: The amount that the total begins with. Defaults to 0.

    Returns:
        A list of numbers as long as values.

    >>> running_total([1, 2, 3])
    [1, 3, 6]
    >>> running_total([5, -2], 10)
    [15, 13]
    """
    out = []
    total = start
    for v in values:
        total += v
        out.append(total)
    return out


def running_max(values):
    """Return the largest value seen so far at every position.

    Entry i is the maximum of values[0] up to and including values[i], so
    the result never decreases. An empty list gives an empty list.

    Args:
        values: A list of numbers, possibly empty.

    Returns:
        A list of numbers as long as values.

    >>> running_max([3, 1, 4, 1, 5])
    [3, 3, 4, 4, 5]
    >>> running_max([-2, -5])
    [-2, -2]
    """
    out = []
    for v in values:
        out.append(v if not out or v > out[-1] else out[-1])
    return out


def reset_total(values, limit):
    """Return a running total that starts again after reaching a limit.

    The total grows by each value. When it reaches the limit or goes above
    it (a total equal to the limit already counts), that entry still shows
    the total, and the next entry starts again from 0 instead of carrying
    the total forward.

    Args:
        values: A list of numbers, possibly empty.
        limit: The total at which the count restarts, above 0.

    Returns:
        A list of numbers as long as values.

    Raises:
        ValueError: If limit is not above 0.

    >>> reset_total([3, 4, 5, 2, 6], 10)
    [3, 7, 12, 2, 8]
    >>> reset_total([1, 1], 5)
    [1, 2]
    """
    if limit <= 0:
        raise ValueError("limit must be above 0")
    out = []
    total = 0
    for v in values:
        total += v
        out.append(total)
        if total >= limit:
            total = 0
    return out


def cumulative_share(values):
    """Return each running total as a percentage of the grand total.

    Entry i is the sum of values[0] up to and including values[i], divided
    by the sum of all values, times 100, rounded to 1 decimal with Python's
    round. The last entry is therefore 100.0. An empty list gives an empty
    list.

    Args:
        values: A list of numbers whose sum is not 0.

    Returns:
        A list of floats as long as values.

    Raises:
        ValueError: If the list is not empty and its sum is 0.

    >>> cumulative_share([1, 1, 2])
    [25.0, 50.0, 100.0]
    >>> cumulative_share([])
    []
    """
    grand = sum(values)
    if values and grand == 0:
        raise ValueError("the values must not add up to 0")
    return [round(t * 100 / grand, 1) for t in running_total(values)]
