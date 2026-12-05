"""Delivery time windows, given as minutes after midnight (0 to 1439)."""


def _check_minute(value):
    if not 0 <= value <= 1439:
        raise ValueError("minutes must be 0 to 1439")


def window_length(start_min, end_min):
    """Return the length of a delivery window in minutes.

    A window whose end is earlier than its start runs past midnight into the
    next day, so 1440 is added to the end before measuring. A window whose end
    equals its start would be empty and is not allowed.

    Args:
        start_min: First minute of the window, an int from 0 to 1439.
        end_min: End minute of the window, an int from 0 to 1439.

    Returns:
        The length in minutes as an int.

    Raises:
        ValueError: If a time is outside 0 to 1439, or end equals start.

    >>> window_length(540, 660)
    120
    >>> window_length(1320, 120)
    240
    """
    _check_minute(start_min)
    _check_minute(end_min)
    if start_min == end_min:
        raise ValueError("window must not be empty")
    if end_min < start_min:
        end_min += 1440
    return end_min - start_min


def in_window(minute, start_min, end_min):
    """Tell whether a minute of the day falls inside a delivery window.

    The start minute is inside the window and the end minute is outside it.
    A window that runs past midnight (end earlier than start) contains the
    minutes from its start up to 1439 and the minutes from 0 up to, but not
    including, its end.

    Args:
        minute: The minute to test, an int from 0 to 1439.
        start_min: First minute of the window, an int from 0 to 1439.
        end_min: End minute of the window, an int from 0 to 1439.

    Returns:
        True when the minute is inside the window, otherwise False.

    Raises:
        ValueError: If any of the three times is outside 0 to 1439.

    >>> in_window(600, 540, 660)
    True
    >>> in_window(660, 540, 660)
    False
    """
    for value in (minute, start_min, end_min):
        _check_minute(value)
    if start_min < end_min:
        return start_min <= minute < end_min
    return minute >= start_min or minute < end_min


def next_slot(minute, slot_starts):
    """Find the first delivery slot that can still be used.

    The answer is the earliest slot start that is at or after the given
    minute on the same day (a slot starting exactly at the minute counts). If
    no slot is left today, it is the earliest slot of the next day.

    Args:
        minute: The current minute of the day, an int from 0 to 1439.
        slot_starts: A non-empty list of slot start minutes, in any order.

    Returns:
        A tuple (day_offset, slot_start) where day_offset is 0 for today and
        1 for tomorrow.

    Raises:
        ValueError: If the minute is outside 0 to 1439 or no slots are given.

    >>> next_slot(600, [540, 720, 900])
    (0, 720)
    >>> next_slot(1000, [540, 720])
    (1, 540)
    """
    _check_minute(minute)
    if not slot_starts:
        raise ValueError("slot_starts must not be empty")
    later = [slot for slot in slot_starts if slot >= minute]
    if later:
        return (0, min(later))
    return (1, min(slot_starts))


def format_window(start_min, end_min):
    """Format a window as text such as "09:00-11:30".

    Times are written as two-digit hours and minutes on the 24 hour clock,
    joined by a hyphen. A window that runs past midnight gets the suffix
    " (+1)" after the end time; other windows have no suffix.

    Args:
        start_min: First minute of the window, an int from 0 to 1439.
        end_min: End minute of the window, an int from 0 to 1439.

    Returns:
        The formatted text.

    Raises:
        ValueError: If a time is outside 0 to 1439, or end equals start.

    >>> format_window(540, 690)
    '09:00-11:30'
    >>> format_window(1320, 120)
    '22:00-02:00 (+1)'
    """
    window_length(start_min, end_min)
    text = "%02d:%02d-%02d:%02d" % (*divmod(start_min, 60), *divmod(end_min, 60))
    if end_min < start_min:
        text += " (+1)"
    return text
