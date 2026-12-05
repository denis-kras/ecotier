"""Closed intervals on a number line, written as (low, high) pairs.

An interval includes both of its ends. In every function low is not larger
than high, and the arguments are never changed.
"""


def merge_intervals(items):
    """Combine intervals that overlap or share an end point.

    Two intervals are joined when the start of the later one is at or before
    the end of the earlier one, so (1, 2) and (2, 3) become (1, 3), while
    (1, 2) and (3, 4) stay apart. The input may be in any order and the result
    is sorted by low end.

    Args:
        items: A list of (low, high) pairs, possibly empty.

    Returns:
        A new list of (low, high) tuples that do not touch each other.

    >>> merge_intervals([(5, 8), (1, 3), (2, 4)])
    [(1, 4), (5, 8)]
    >>> merge_intervals([])
    []
    """
    merged = []
    for low, high in sorted(items):
        if merged and low <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], high))
        else:
            merged.append((low, high))
    return merged


def overlap_length(a, b):
    """Return how much of the number line two intervals both cover.

    The result is the length of the part they share. Intervals that are apart
    share nothing, so the result is 0 and never negative. Intervals that only
    meet at one end point also share a length of 0.

    Args:
        a: First interval as (low, high).
        b: Second interval as (low, high).

    Returns:
        The shared length, a number that is not negative.

    >>> overlap_length((1, 5), (3, 9))
    2
    >>> overlap_length((0, 10), (2, 4))
    2
    """
    low = max(a[0], b[0])
    high = min(a[1], b[1])
    return max(high - low, 0)


def free_gaps(busy, start, end):
    """List the stretches of a window that no busy interval covers.

    The window runs from start to end. Busy intervals may overlap, come in any
    order, and may reach outside the window. Free stretches are listed from
    low to high and are cut to the window. A stretch of zero length is not
    reported.

    Args:
        busy: A list of (low, high) busy intervals.
        start: Start of the window.
        end: End of the window, not smaller than start.

    Returns:
        A list of (low, high) tuples for the free stretches.

    >>> free_gaps([(2, 4), (3, 6)], 0, 10)
    [(0, 2), (6, 10)]
    >>> free_gaps([], 5, 8)
    [(5, 8)]
    """
    gaps = []
    cursor = start
    for low, high in merge_intervals(busy):
        if low > cursor and end > cursor:
            gaps.append((cursor, min(low, end)))
        cursor = max(cursor, high)
        if cursor >= end:
            return gaps
    if cursor < end:
        gaps.append((cursor, end))
    return gaps


def point_in_any(items, x):
    """Tell whether a number lies inside at least one interval.

    Both ends of each interval count as inside, so a number equal to a low or
    a high end is covered. An empty list covers nothing.

    Args:
        items: A list of (low, high) pairs, possibly empty.
        x: The number to look for.

    Returns:
        True when some interval contains x and False otherwise.

    >>> point_in_any([(1, 3), (7, 9)], 8)
    True
    >>> point_in_any([(1, 3), (7, 9)], 5)
    False
    """
    return any(low <= x <= high for low, high in items)
