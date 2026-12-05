"""Sliding-window rate limiting over a list of request timestamps.

Timestamps and the current moment are seconds as numbers (ints or floats)
passed in by the caller. Nothing here looks at a clock.
"""

import math


def requests_in_window(timestamps, now, window_seconds):
    """Count the requests that fall inside the sliding window ending at now.

    A request counts when it is newer than now minus window_seconds and not
    later than now. A request that is exactly window_seconds old has just
    left the window and is not counted. Requests stamped after now are
    ignored.

    Args:
        timestamps: A list of request times in seconds, in any order.
        now: The current moment in seconds.
        window_seconds: The window length in seconds, a positive number.

    Returns:
        The number of counted requests as an int.

    Raises:
        ValueError: If window_seconds is not positive.

    >>> requests_in_window([1, 5, 9], 10, 6)
    2
    >>> requests_in_window([], 10, 6)
    0
    """
    if window_seconds <= 0:
        raise ValueError("window_seconds must be positive")
    floor = now - window_seconds
    return sum(1 for t in timestamps if floor < t <= now)


def is_allowed(timestamps, now, window_seconds, limit):
    """Tell whether one more request may be made right now.

    The request is allowed while the number of requests already in the
    window is smaller than the limit. A limit of 0 therefore allows nothing.

    Args:
        timestamps: A list of earlier request times in seconds.
        now: The current moment in seconds.
        window_seconds: The window length in seconds, a positive number.
        limit: The most requests allowed per window, an int that is not
            negative.

    Returns:
        True when the request may go ahead and False otherwise.

    >>> is_allowed([1, 5, 9], 10, 6, 3)
    True
    >>> is_allowed([5, 9], 10, 6, 2)
    False
    """
    return requests_in_window(timestamps, now, window_seconds) < limit


def retry_after(timestamps, now, window_seconds, limit):
    """Return how long a caller has to wait before one more request is allowed.

    The answer is 0 when a request is allowed already. Otherwise it is the
    time until enough old requests leave the window, in seconds, rounded up
    to the next whole second. A limit of 0 can never be satisfied, so it
    raises an error.

    Args:
        timestamps: A list of earlier request times in seconds.
        now: The current moment in seconds.
        window_seconds: The window length in seconds, a positive number.
        limit: The most requests allowed per window, an int.

    Returns:
        The wait in whole seconds as an int.

    Raises:
        ValueError: If limit is less than 1.

    >>> retry_after([5, 9], 10, 6, 2)
    1
    >>> retry_after([5, 9], 10, 6, 3)
    0
    """
    if limit < 1:
        raise ValueError("limit must be at least 1")
    live = sorted(t for t in timestamps if now - window_seconds < t <= now)
    if len(live) < limit:
        return 0
    blocker = live[len(live) - limit]
    return math.floor(blocker + window_seconds - now)


def window_start(timestamp, window_seconds):
    """Return the start of the fixed window that contains a timestamp.

    Fixed windows are aligned to multiples of window_seconds counted from
    zero, so the result is the largest multiple that is not above the
    timestamp. A timestamp on a multiple is the start of its own window.

    Args:
        timestamp: A time in seconds, an int that is not negative.
        window_seconds: The window length in whole seconds, a positive int.

    Returns:
        The window start in seconds as an int.

    Raises:
        ValueError: If window_seconds is not positive.

    >>> window_start(125, 60)
    120
    >>> window_start(60, 60)
    60
    """
    if window_seconds <= 0:
        raise ValueError("window_seconds must be positive")
    return timestamp - timestamp % window_seconds
