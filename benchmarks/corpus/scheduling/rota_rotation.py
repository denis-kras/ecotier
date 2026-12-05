"""Rotating rota patterns that repeat every few days or weeks.

Days are counted from 0 as whole days since the rota started. Times of day
are minutes since midnight and a day has 1440 minutes.
"""


def shift_for_day(pattern, start_offset, day):
    """Return the shift a worker has on a given day of a repeating pattern.

    The pattern is a list of shift names that repeats forever. On day 0 the
    worker is at position start_offset of the pattern, and each day moves one
    position on. The answer is the entry at position (start_offset + day)
    modulo the pattern length. A negative day counts backwards through the
    pattern.

    Args:
        pattern: A non-empty list of shift names, for example "early".
        start_offset: Position in the pattern on day 0.
        day: Whole days since the rota started.

    Returns:
        The shift name for that day.

    Raises:
        ValueError: If pattern is empty.

    >>> shift_for_day(["early", "late", "off"], 1, 0)
    'late'
    >>> shift_for_day(["early", "late", "off"], 0, 7)
    'late'
    """
    if not pattern:
        raise ValueError("pattern must not be empty")
    return pattern[(start_offset + day) % len(pattern)]


def week_of_cycle(day_number, cycle_weeks=4):
    """Return which week of a repeating cycle a day belongs to.

    A week is 7 days. Day 0 is the first day of week 1, day 7 is the first
    day of week 2, and after cycle_weeks weeks the count starts again at 1.

    Args:
        day_number: Whole days since the rota started, not negative.
        cycle_weeks: Number of weeks in the cycle. Defaults to 4.

    Returns:
        The week number as an int from 1 to cycle_weeks.

    Raises:
        ValueError: If day_number is negative or cycle_weeks is below 1.

    >>> week_of_cycle(3)
    1
    >>> week_of_cycle(0, 2)
    1
    """
    if day_number < 0 or cycle_weeks < 1:
        raise ValueError("day_number must be 0 or more and cycle_weeks 1 or more")
    return (day_number // 7) % cycle_weeks + 1


def rest_hours(end_day, end_minute, start_day, start_minute):
    """Return the rest between the end of one shift and the start of the next.

    Each moment is a day number plus minutes since midnight. The rest is
    measured in whole hours and rounded down, so 10 hours and 59 minutes of
    rest is 10.

    Args:
        end_day: Day on which the earlier shift ends.
        end_minute: Minutes since midnight at which it ends.
        start_day: Day on which the next shift starts.
        start_minute: Minutes since midnight at which it starts.

    Returns:
        The rest in whole hours as an int.

    Raises:
        ValueError: If the next shift starts before the earlier one ends.

    >>> rest_hours(2, 1320, 3, 480)
    10
    >>> rest_hours(2, 600, 2, 780)
    3
    """
    total = (start_day - end_day) * 1440 + start_minute - end_minute
    if total < 0:
        raise ValueError("the next shift starts before the earlier one ends")
    return total // 60


def is_rest_sufficient(end_day, end_minute, start_day, start_minute, min_hours=11):
    """Tell whether the rest between two shifts meets the minimum.

    The rest is counted in whole hours as rest_hours does, rounded down. It is
    sufficient when it is at least min_hours, so exactly min_hours passes.

    Args:
        end_day: Day on which the earlier shift ends.
        end_minute: Minutes since midnight at which it ends.
        start_day: Day on which the next shift starts.
        start_minute: Minutes since midnight at which it starts.
        min_hours: Minimum rest in hours. Defaults to 11.

    Returns:
        True when the rest is sufficient and False otherwise.

    Raises:
        ValueError: If the next shift starts before the earlier one ends.

    >>> is_rest_sufficient(2, 1320, 3, 540)
    True
    >>> is_rest_sufficient(2, 1320, 3, 480)
    False
    """
    return rest_hours(end_day, end_minute, start_day, start_minute) >= min_hours
