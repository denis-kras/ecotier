"""Waiting time estimates for a service queue, in whole minutes.

The estimates are simple averages, not simulations. Times of day are minutes
since midnight and are always passed in by the caller.
"""


def expected_wait(people_ahead, service_minutes, counters=1):
    """Estimate how long a new arrival has to wait.

    The estimate is people_ahead times service_minutes divided by the number
    of open counters. A fraction of a minute is rounded up to the next whole
    minute, so the estimate is never too optimistic. Nobody ahead means 0.

    Args:
        people_ahead: Number of people in the queue, not negative.
        service_minutes: Average service time per person in whole minutes.
        counters: Number of counters serving at once. Defaults to 1.

    Returns:
        The wait in minutes as an int.

    Raises:
        ValueError: If counters is less than 1 or people_ahead is negative.

    >>> expected_wait(6, 5, 2)
    15
    >>> expected_wait(0, 5)
    0
    """
    if counters < 1:
        raise ValueError("counters must be at least 1")
    if people_ahead < 0:
        raise ValueError("people_ahead must not be negative")
    return -(-people_ahead * service_minutes // counters)


def ready_time(now_minute, wait_minutes):
    """Return the time of day at which a waiting person will be served.

    The time is now_minute plus wait_minutes, in minutes since midnight. When
    that passes midnight it wraps around, so the result is always from 0 to
    1439.

    Args:
        now_minute: Current time in minutes since midnight, 0 to 1439.
        wait_minutes: Expected wait in minutes, not negative.

    Returns:
        The service time in minutes since midnight as an int.

    >>> ready_time(600, 45)
    645
    >>> ready_time(1420, 30)
    10
    """
    return (now_minute + wait_minutes) % 1440


def served_in_window(rate_per_hour, window_minutes):
    """Estimate how many people a counter serves in a time window.

    The counter serves rate_per_hour people per 60 minutes at a steady pace.
    Only completed services count, so the figure is rounded down to a whole
    person.

    Args:
        rate_per_hour: People served per hour, not negative.
        window_minutes: Length of the window in minutes, not negative.

    Returns:
        The number of people served as an int.

    >>> served_in_window(12, 30)
    6
    >>> served_in_window(10, 45)
    7
    """
    return rate_per_hour * window_minutes // 60


def wait_band(wait_minutes):
    """Classify a wait for display on a ticket screen.

    A wait of 10 minutes or less is "short". A wait of more than 10 and up to
    30 minutes inclusive is "medium". Anything longer is "long".

    Args:
        wait_minutes: The wait in minutes, not negative.

    Returns:
        One of "short", "medium" and "long".

    Raises:
        ValueError: If wait_minutes is negative.

    >>> wait_band(10)
    'short'
    >>> wait_band(45)
    'long'
    """
    if wait_minutes < 0:
        raise ValueError("wait_minutes must not be negative")
    if wait_minutes <= 10:
        return "short"
    if wait_minutes <= 30:
        return "medium"
    return "long"
