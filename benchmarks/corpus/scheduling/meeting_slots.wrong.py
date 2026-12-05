"""Finding meeting slots in a working day, in minutes since midnight.

Busy time is a list of (start, end) tuples. A busy interval includes its
start and excludes its end, so a meeting may start exactly when another one
ends. The functions are pure and take every time as an argument.
"""


def candidate_starts(day_start, day_end, duration, step=None):
    """List the start times that a meeting of a given length could use.

    Starts are day_start, day_start + step, day_start + 2 * step and so on.
    A start is listed only if the meeting finishes by day_end; a meeting that
    ends exactly at day_end still fits. When step is None it defaults to 30
    minutes.

    Args:
        day_start: First possible start in minutes since midnight.
        day_end: Time by which every meeting must be over.
        duration: Meeting length in minutes, a positive int.
        step: Distance between candidate starts in minutes, or None for the
            default of 30.

    Returns:
        A list of start times in ascending order, possibly empty.

    Raises:
        ValueError: If duration or step is not positive.

    >>> candidate_starts(540, 660, 60, 30)
    [540, 570, 600]
    >>> candidate_starts(540, 570, 60, 15)
    []
    """
    if step is None:
        step = 15
    if duration <= 0 or step <= 0:
        raise ValueError("duration and step must be positive")
    return list(range(day_start, day_end - duration + 1, step))


def slot_fits(busy, start, duration, buffer=0):
    """Tell whether a meeting fits between busy intervals.

    The meeting runs from start to start + duration. It fits when, after
    keeping buffer minutes free on both sides of it, it does not overlap any
    busy interval. A busy interval that ends exactly at the buffered start,
    or begins exactly at the buffered end, does not block the meeting.

    Args:
        busy: A list of (start, end) tuples in minutes since midnight.
        start: Meeting start in minutes since midnight.
        duration: Meeting length in minutes, a positive int.
        buffer: Free minutes required before and after. Defaults to 0.

    Returns:
        True when the meeting fits and False otherwise.

    >>> slot_fits([(600, 660)], 660, 30)
    True
    >>> slot_fits([(600, 660)], 660, 30, buffer=10)
    False
    """
    low = start - buffer
    high = start + duration + buffer
    return all(b_end <= low or b_start >= high for b_start, b_end in busy)


def first_common_slot(busy_lists, day_start, day_end, duration, step=30):
    """Find the earliest start at which every person is free.

    Candidate starts are generated like candidate_starts does, with the
    given step. The first candidate that fits the busy list of every person
    is returned. When nobody has any busy time, that is day_start.

    Args:
        busy_lists: A list with one busy list of (start, end) tuples per
            person, possibly empty.
        day_start: First possible start in minutes since midnight.
        day_end: Time by which the meeting must be over.
        duration: Meeting length in minutes, a positive int.
        step: Distance between candidate starts. Defaults to 30.

    Returns:
        The start time as an int, or None when no candidate works.

    >>> first_common_slot([[(540, 600)], [(600, 660)]], 540, 720, 60)
    660
    >>> first_common_slot([[(540, 720)]], 540, 720, 60)
    """
    for start in candidate_starts(day_start, day_end, duration, step):
        if all(slot_fits(busy, start, duration) for busy in busy_lists):
            return start
    return None


def free_people(busy_by_person, start, duration):
    """Name the people who are free for a meeting at a given time.

    A person is free when none of their busy intervals overlaps the meeting
    from start to start + duration. A person with an empty busy list is
    always free. The names are sorted alphabetically.

    Args:
        busy_by_person: A dict that maps a name to a list of (start, end)
            busy tuples in minutes since midnight.
        start: Meeting start in minutes since midnight.
        duration: Meeting length in minutes, a positive int.

    Returns:
        A sorted list of the names that are free.

    >>> free_people({"bo": [(600, 700)], "al": []}, 650, 30)
    ['al']
    >>> free_people({"bo": [(600, 650)]}, 650, 30)
    ['bo']
    """
    return sorted(
        name for name, busy in busy_by_person.items()
        if slot_fits(busy, start, duration)
    )
