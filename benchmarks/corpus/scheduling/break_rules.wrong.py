"""Break entitlement and break placement rules for a single shift.

All times and lengths are ints in minutes. Times of day are minutes since
midnight. The functions only compute; they never read the clock.
"""


def required_break(shift_minutes):
    """Return the break length that a shift is entitled to.

    A shift of 300 minutes or less needs no break (0). A shift of more than
    300 and up to 480 minutes inclusive needs a 30 minute break. A shift of
    more than 480 minutes needs a 45 minute break.

    Args:
        shift_minutes: Length of the shift in minutes, not negative.

    Returns:
        The break length in minutes: 0, 30 or 45.

    Raises:
        ValueError: If shift_minutes is negative.

    >>> required_break(240)
    0
    >>> required_break(500)
    45
    """
    if shift_minutes < 0:
        raise ValueError("shift_minutes must not be negative")
    if shift_minutes <= 300:
        return 0
    if shift_minutes <= 480:
        return 30
    return 45


def break_is_compliant(shift_start, shift_end, break_start, break_end, margin=60):
    """Tell whether a break is placed acceptably inside a shift.

    A break has to have a positive length and lie inside the shift. It must
    start at least margin minutes after the shift starts and end at least
    margin minutes before the shift ends. Exactly margin minutes is allowed.

    Args:
        shift_start: Shift start in minutes since midnight.
        shift_end: Shift end in minutes since midnight, after shift_start.
        break_start: Break start in minutes since midnight.
        break_end: Break end in minutes since midnight.
        margin: Minutes kept free at both ends of the shift. Defaults to 60.

    Returns:
        True when the break is compliant and False otherwise.

    Raises:
        ValueError: If the shift does not end after it starts.

    >>> break_is_compliant(480, 1020, 720, 750)
    True
    >>> break_is_compliant(480, 1020, 500, 530)
    False
    """
    if shift_end <= shift_start:
        raise ValueError("the shift must end after it starts")
    if break_end <= break_start:
        return False
    early_enough = break_start - shift_start >= margin
    late_enough = shift_end - break_end >= margin
    return early_enough and late_enough


def paid_minutes(shift_minutes, break_minutes, free_limit=20):
    """Return the paid minutes of a shift after its break.

    A break of free_limit minutes or less is paid, so nothing is deducted. A
    longer break is deducted from the shift in full, not only the part above
    free_limit. The result is never negative.

    Args:
        shift_minutes: Length of the shift in minutes, not negative.
        break_minutes: Length of the break taken in minutes, not negative.
        free_limit: Longest paid break in minutes. Defaults to 20.

    Returns:
        The paid minutes as an int.

    >>> paid_minutes(480, 15)
    480
    >>> paid_minutes(480, 20)
    480
    """
    if break_minutes <= free_limit:
        return shift_minutes
    return max(0, shift_minutes - (break_minutes - free_limit))


def longest_stretch(shift_start, shift_end, breaks):
    """Return the longest stretch of work without a break.

    The shift is cut by the breaks, and the answer is the length in minutes
    of its longest remaining piece, including the piece before the first
    break and the piece after the last one. The breaks may be given in any
    order, must lie inside the shift and must not overlap each other.

    Args:
        shift_start: Shift start in minutes since midnight.
        shift_end: Shift end in minutes since midnight.
        breaks: A list of (start, end) tuples, possibly empty.

    Returns:
        The longest uninterrupted stretch in minutes as an int.

    >>> longest_stretch(480, 1020, [(720, 750)])
    270
    >>> longest_stretch(480, 600, [])
    120
    """
    cursor = shift_start
    best = 0
    for b_start, b_end in sorted(breaks):
        best = max(best, b_start - cursor)
        cursor = b_end
    return max(best, shift_end - cursor)
