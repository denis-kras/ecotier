"""Account lockout rules after repeated failed sign-ins.

Moments are seconds passed in by the caller and counts are whole numbers.
The functions return new values and never change anything in place.
"""

LOCK_THRESHOLD = 5


def register_failure(failures, last_failure_at, now, reset_after_seconds):
    """Return the failure count after one more failed sign-in.

    Failures that are far apart do not add up. When at least
    reset_after_seconds have passed since last_failure_at, the old failures
    are forgotten and the count starts again at 1. Otherwise the count goes
    up by 1. A last_failure_at of None means there was no earlier failure.

    Args:
        failures: The failures counted so far, an int that is not negative.
        last_failure_at: Moment of the latest failure in seconds, or None.
        now: The moment of this failure in seconds.
        reset_after_seconds: The quiet period that clears the count.

    Returns:
        The new failure count as an int of at least 1.

    >>> register_failure(2, 100, 160, 900)
    3
    >>> register_failure(4, None, 160, 900)
    1
    """
    if last_failure_at is None:
        return 1
    if now - last_failure_at >= reset_after_seconds:
        return 1
    return failures + 1


def lock_duration(failures, base_seconds=30, max_seconds=3600):
    """Return how long an account is locked for a given failure count.

    Fewer than 5 failures do not lock the account and give 0. From the 5th
    failure the lock lasts base_seconds, and every further failure doubles
    it. The duration never exceeds max_seconds. The defaults are 30 seconds
    for base_seconds and 3600 seconds for max_seconds.

    Args:
        failures: The failure count, an int that is not negative.
        base_seconds: The lock for the 5th failure. Defaults to 30.
        max_seconds: The longest lock. Defaults to 3600.

    Returns:
        The lock length in seconds as an int.

    >>> lock_duration(4)
    0
    >>> lock_duration(7)
    120
    """
    if failures < LOCK_THRESHOLD:
        return 0
    steps = min(failures - LOCK_THRESHOLD, 30)
    return min(base_seconds * 2 ** steps, max_seconds)


def is_locked(locked_until, now):
    """Tell whether an account is locked at a given moment.

    The account is locked while now is before locked_until. At the moment
    locked_until itself the lock has ended. A locked_until of None means the
    account was never locked.

    Args:
        locked_until: Moment the lock ends in seconds, or None.
        now: The current moment in seconds.

    Returns:
        True while the account is locked and False otherwise.

    >>> is_locked(500, 400)
    True
    >>> is_locked(None, 400)
    False
    """
    if locked_until is None:
        return False
    return now < locked_until


def remaining_attempts(failures, max_attempts=None):
    """Return how many more failed sign-ins an account may have.

    This is max_attempts minus the failures so far, and it never goes below
    0. When max_attempts is not given it is 5, the same number that triggers
    a lock.

    Args:
        failures: The failure count, an int that is not negative.
        max_attempts: The allowed failures, or None for the default of 5.

    Returns:
        The attempts left as an int that is not negative.

    >>> remaining_attempts(2, 5)
    3
    >>> remaining_attempts(9, 5)
    0
    """
    if max_attempts is None:
        max_attempts = 5
    return max(0, max_attempts - failures)
