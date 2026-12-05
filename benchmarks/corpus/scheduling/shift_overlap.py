"""Overlap arithmetic for rota shifts given as minutes since midnight.

A shift is a (start, end) tuple of ints with start < end, both measured in
minutes since midnight. Nothing here reads the clock or changes its input.
"""


def _check(start, end):
    if end <= start:
        raise ValueError("a shift must end after it starts")


def overlap_minutes(start_a, end_a, start_b, end_b):
    """Return how many minutes two shifts have in common.

    The overlap is the time that lies inside both shifts. Shifts that only
    touch (one ends exactly when the other starts) overlap by 0 minutes, and
    shifts that are far apart also give 0, never a negative number.

    Args:
        start_a: Start of the first shift in minutes since midnight.
        end_a: End of the first shift, later than start_a.
        start_b: Start of the second shift in minutes since midnight.
        end_b: End of the second shift, later than start_b.

    Returns:
        The shared minutes as an int that is not negative.

    Raises:
        ValueError: If a shift does not end after it starts.

    >>> overlap_minutes(480, 720, 600, 840)
    120
    >>> overlap_minutes(480, 600, 600, 720)
    0
    """
    _check(start_a, end_a)
    _check(start_b, end_b)
    return max(0, min(end_a, end_b) - max(start_a, start_b))


def shifts_clash(start_a, end_a, start_b, end_b, min_gap=0):
    """Tell whether two shifts clash.

    Two shifts clash when they share at least one minute, or when the gap
    between them is smaller than min_gap minutes. A gap exactly equal to
    min_gap is acceptable. With the default min_gap of 0, shifts that merely
    touch do not clash.

    Args:
        start_a: Start of the first shift in minutes since midnight.
        end_a: End of the first shift, later than start_a.
        start_b: Start of the second shift in minutes since midnight.
        end_b: End of the second shift, later than start_b.
        min_gap: Required free minutes between the shifts. Defaults to 0.

    Returns:
        True when the shifts clash and False otherwise.

    Raises:
        ValueError: If a shift does not end after it starts.

    >>> shifts_clash(480, 600, 600, 720)
    False
    >>> shifts_clash(480, 600, 610, 720, 15)
    True
    """
    _check(start_a, end_a)
    _check(start_b, end_b)
    gap = max(start_a, start_b) - min(end_a, end_b)
    if gap < 0:
        return True
    return gap < min_gap


def merge_shifts(shifts):
    """Merge shifts that overlap or touch into single shifts.

    Shifts that overlap are joined, and shifts that touch (one ends exactly
    when the next starts) are joined as well. The result is sorted by start
    time. The input list is not modified and may be in any order.

    Args:
        shifts: A list of (start, end) tuples in minutes since midnight,
            possibly empty.

    Returns:
        A list of merged (start, end) tuples sorted by start.

    Raises:
        ValueError: If a shift does not end after it starts.

    >>> merge_shifts([(600, 720), (480, 660)])
    [(480, 720)]
    >>> merge_shifts([(480, 540), (600, 660)])
    [(480, 540), (600, 660)]
    """
    merged = []
    for start, end in sorted(shifts):
        _check(start, end)
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def total_cover(shifts):
    """Return the minutes covered by at least one shift.

    Time that lies inside several shifts is counted once, so the answer is
    never larger than the sum of the shift lengths.

    Args:
        shifts: A list of (start, end) tuples in minutes since midnight,
            possibly empty.

    Returns:
        The covered minutes as an int.

    Raises:
        ValueError: If a shift does not end after it starts.

    >>> total_cover([(480, 600), (540, 660)])
    180
    >>> total_cover([])
    0
    """
    return sum(end - start for start, end in merge_shifts(shifts))
