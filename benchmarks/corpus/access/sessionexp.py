"""Session expiry rules where every moment is passed in by the caller.

Moments are whole seconds counted from any fixed origin. Lengths named
seconds are in seconds and lengths named minutes are in minutes.
"""


def is_expired(issued_at, now, ttl_seconds):
    """Tell whether a session has passed its absolute lifetime.

    A session lives for ttl_seconds after it was issued. At the very moment
    issued_at plus ttl_seconds it counts as expired already, so a session is
    valid only while strictly less than ttl_seconds have gone by. A moment
    before issued_at is not expired.

    Args:
        issued_at: When the session was issued, in seconds.
        now: The current moment in seconds.
        ttl_seconds: The lifetime in seconds, a positive int.

    Returns:
        True when the session has expired and False otherwise.

    >>> is_expired(1000, 1500, 3600)
    False
    >>> is_expired(1000, 9000, 3600)
    True
    """
    return now - issued_at >= ttl_seconds


def seconds_left(issued_at, last_seen, now, ttl_seconds, idle_minutes):
    """Return how many seconds a session can still live.

    Two limits apply: the absolute lifetime of ttl_seconds from issued_at,
    and an idle limit of idle_minutes counted from last_seen. The session
    ends at the earlier of the two, so the result is the smaller of the two
    remaining times. The result is never below 0.

    Args:
        issued_at: When the session was issued, in seconds.
        last_seen: When the session was last used, in seconds.
        now: The current moment in seconds.
        ttl_seconds: The absolute lifetime in seconds.
        idle_minutes: The allowed idle time in minutes.

    Returns:
        The remaining seconds as a number that is not negative.

    >>> seconds_left(0, 900, 1000, 1200, 400)
    200
    >>> seconds_left(0, 0, 5000, 3600, 30)
    0
    """
    absolute = issued_at + ttl_seconds - now
    idle = last_seen + idle_minutes * 60 - now
    return max(0, min(absolute, idle))


def extended_expiry(issued_at, now, extension_seconds, max_lifetime_seconds):
    """Return the new expiry moment after a session is renewed.

    A renewal pushes the expiry to now plus extension_seconds. However, no
    session may live longer than max_lifetime_seconds from the moment it was
    issued, so the new expiry is capped at issued_at plus
    max_lifetime_seconds.

    Args:
        issued_at: When the session was first issued, in seconds.
        now: The moment of the renewal in seconds.
        extension_seconds: How far a renewal pushes the expiry, in seconds.
        max_lifetime_seconds: The longest total life in seconds.

    Returns:
        The new expiry as a moment in seconds.

    >>> extended_expiry(0, 1000, 600, 86400)
    1600
    >>> extended_expiry(0, 80000, 600, 80400)
    80400
    """
    return min(now + extension_seconds, issued_at + max_lifetime_seconds)


def expiry_warning(remaining_seconds, warn_seconds=300):
    """Tell whether the user should see an expiry warning.

    The warning shows when the session has not ended yet and no more than
    warn_seconds remain, so a remaining time equal to warn_seconds warns.
    Nothing is shown for a session that has no time left. The default
    warn_seconds is 300.

    Args:
        remaining_seconds: Seconds left in the session, a number.
        warn_seconds: The warning threshold in seconds. Defaults to 300.

    Returns:
        True when the warning should be shown and False otherwise.

    >>> expiry_warning(120)
    True
    >>> expiry_warning(900)
    False
    """
    return 0 < remaining_seconds <= warn_seconds
