"""Converting between clock text and minutes since midnight.

A day has 1440 minutes. Minutes since midnight run from 0 to 1439, and the
text form is a 24-hour "HH:MM" string. Nothing here reads the clock.
"""


def to_minutes(text):
    """Convert "HH:MM" text into minutes since midnight.

    The text must be exactly two digits, a colon and two digits. Hours go from
    00 to 23 and minutes from 00 to 59. The special text "24:00" is accepted
    and means 1440, the end of the day.

    Args:
        text: A 24-hour clock string such as "09:05".

    Returns:
        The minutes since midnight as an int.

    Raises:
        ValueError: If the text is not in that form or is out of range.

    >>> to_minutes("09:05")
    545
    >>> to_minutes("24:00")
    1440
    """
    parts = text.split(":")
    if len(parts) != 2 or not all(p.isdigit() and len(p) == 2 for p in parts):
        raise ValueError("expected HH:MM")
    if text == "24:00":
        return 1440
    hours, minutes = int(parts[0]), int(parts[1])
    if hours > 23 or minutes > 59:
        raise ValueError("time out of range")
    return hours * 60 + minutes


def to_clock(minute):
    """Format minutes since midnight as zero-padded "HH:MM" text.

    A value of a whole day or more wraps around, so 1440 is "00:00" and 1500
    is "01:00". A negative value wraps backwards from midnight, so -1 is
    "23:59".

    Args:
        minute: Minutes since midnight, any int.

    Returns:
        The 24-hour clock string.

    >>> to_clock(545)
    '09:05'
    >>> to_clock(1500)
    '01:00'
    """
    minute %= 1440
    return f"{minute // 60:02d}:{minute % 60:02d}"


def add_minutes(minute, delta):
    """Move a time of day forwards or backwards by some minutes.

    The result is minute plus delta wrapped into the range 0 to 1439. A
    positive delta that passes midnight continues on the next day, and a
    negative delta that passes midnight continues on the previous day, so
    adding -30 to 10 gives 1420.

    Args:
        minute: Minutes since midnight, 0 to 1439.
        delta: Minutes to add, which may be negative or larger than a day.

    Returns:
        The new time in minutes since midnight as an int.

    >>> add_minutes(1430, 20)
    10
    >>> add_minutes(100, 50)
    150
    """
    return max(0, minute + delta) % 1440


def round_up_to_slot(minute, slot=15):
    """Round a time of day up to the next slot boundary.

    Slot boundaries are the multiples of slot minutes counted from midnight.
    A minute that already is a boundary is returned unchanged. Rounding up
    from the last slot of the day can give 1440.

    Args:
        minute: Minutes since midnight, not negative.
        slot: Slot length in minutes. Defaults to 15.

    Returns:
        The rounded time in minutes since midnight as an int.

    Raises:
        ValueError: If slot is less than 1.

    >>> round_up_to_slot(541)
    555
    >>> round_up_to_slot(540)
    540
    """
    if slot < 1:
        raise ValueError("slot must be at least 1")
    return -(-minute // slot) * slot
