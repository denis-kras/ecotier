"""Gaps between the periods of a school or lecture timetable.

A period is a (start, end) tuple in minutes since midnight. Periods may be
given in any order and may overlap. Periods that touch leave no gap between
them.
"""


def _merged(periods):
    merged = []
    for start, end in sorted(periods):
        if merged and merged[-1][1] >= start:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return [(s, e) for s, e in merged]


def gaps_between(periods, day_start, day_end):
    """List the free gaps of a day.

    A gap is a stretch of the day from day_start to day_end that is not
    covered by any period. Gaps are returned as (start, end) tuples in time
    order. A gap of zero length is never returned, so periods that touch, or
    that begin exactly at day_start or end exactly at day_end, leave no gap.

    Args:
        periods: A list of (start, end) tuples, possibly empty.
        day_start: Start of the day in minutes since midnight.
        day_end: End of the day in minutes since midnight.

    Returns:
        A list of (start, end) gaps.

    >>> gaps_between([(540, 600), (660, 720)], 480, 780)
    [(480, 540), (600, 660), (720, 780)]
    >>> gaps_between([(480, 780)], 480, 780)
    []
    """
    gaps = []
    cursor = day_start
    for start, end in _merged(periods):
        if start >= day_end:
            break
        if start > cursor:
            gaps.append((cursor, start))
        cursor = max(cursor, end)
    if cursor < day_end:
        gaps.append((cursor, day_end))
    return gaps


def longest_gap(periods):
    """Find the longest gap between two periods.

    Only gaps that lie between the first and the last period count; time
    before the first period and after the last one is ignored. When two gaps
    have the same length, the earlier one is returned.

    Args:
        periods: A list of (start, end) tuples, possibly empty.

    Returns:
        The (start, end) tuple of the longest gap, or None when there is no
        gap between periods.

    >>> longest_gap([(480, 540), (600, 720), (750, 800)])
    (540, 600)
    >>> longest_gap([(480, 540), (540, 600)])
    """
    merged = _merged(periods)
    best = None
    for (_, end), (start, _) in zip(merged, merged[1:]):
        if best is None or start - end >= best[1] - best[0]:
            best = (end, start)
    return best


def has_free_period(periods, minute):
    """Tell whether nothing is scheduled at a given minute.

    A period covers its start minute and every minute after it, but not its
    end minute. A minute is free when no period covers it, so a minute equal
    to a period's end is free unless another period starts there.

    Args:
        periods: A list of (start, end) tuples, possibly empty.
        minute: Minutes since midnight to test.

    Returns:
        True when the minute is free and False otherwise.

    >>> has_free_period([(540, 600)], 600)
    True
    >>> has_free_period([(540, 600)], 599)
    False
    """
    return not any(start <= minute < end for start, end in periods)


def idle_minutes(periods):
    """Total the idle time between the first and the last period.

    Overlapping and touching periods are merged first. The idle time is the
    sum of the gaps between the merged periods, so time before the first
    period and after the last one is not included. Fewer than two merged
    periods give 0.

    Args:
        periods: A list of (start, end) tuples, possibly empty.

    Returns:
        The idle minutes as an int.

    >>> idle_minutes([(480, 540), (600, 660), (690, 720)])
    90
    >>> idle_minutes([(480, 540)])
    0
    """
    merged = _merged(periods)
    return sum(start - end for (_, end), (start, _) in zip(merged, merged[1:]))
