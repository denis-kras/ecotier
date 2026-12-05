"""Percentage rollouts for feature flags using a number supplied by the caller.

The caller hashes a user however it likes and passes the resulting number
in. Buckets are whole numbers from 0 up to but not including the bucket
count, which is 100 unless said otherwise.
"""


def bucket_for(number, buckets=100):
    """Map any whole number onto a bucket.

    The bucket is the remainder of the number divided by the bucket count.
    The result is always from 0 to buckets minus 1, including for negative
    numbers, where the remainder is taken the mathematical way (-1 falls in
    the last bucket).

    Args:
        number: Any int.
        buckets: How many buckets there are, a positive int. Defaults to 100.

    Returns:
        The bucket as an int.

    Raises:
        ValueError: If buckets is not positive.

    >>> bucket_for(1234)
    34
    >>> bucket_for(-1)
    99
    """
    if buckets <= 0:
        raise ValueError("buckets must be positive")
    return number % buckets


def in_rollout(bucket, percent):
    """Tell whether a bucket is inside a percentage rollout.

    Buckets 0 up to but not including percent are in. So a percent of 0
    includes nobody, a percent of 100 includes everybody and a percent of 25
    includes buckets 0 to 24.

    Args:
        bucket: A bucket from 0 to 99.
        percent: The rollout size, an int from 0 to 100.

    Returns:
        True when the bucket is in the rollout and False otherwise.

    >>> in_rollout(24, 25)
    True
    >>> in_rollout(60, 25)
    False
    """
    return bucket < percent


def resolve_flag(bucket, percent, forced_on=False, forced_off=False):
    """Decide the final state of a flag for one user.

    Overrides come first. When forced_off is true the flag is off, even if
    forced_on is true as well. Otherwise, when forced_on is true the flag is
    on. With no override the percentage rollout decides.

    Args:
        bucket: The user's bucket from 0 to 99.
        percent: The rollout size, an int from 0 to 100.
        forced_on: True to switch the flag on for this user.
        forced_off: True to switch the flag off for this user.

    Returns:
        True when the flag is on and False otherwise.

    >>> resolve_flag(80, 10, forced_on=True)
    True
    >>> resolve_flag(5, 10)
    True
    """
    if forced_on:
        return True
    if forced_off:
        return False
    return in_rollout(bucket, percent)


def ramp_percent(start, end, now, final_percent):
    """Return the rollout size of a flag that ramps up in a straight line.

    Before start the size is 0 and from end onward it is final_percent. In
    between it grows evenly with time, and the value is rounded down to a
    whole percent. Start and end are moments in seconds, with start earlier
    than end.

    Args:
        start: When the ramp begins, in seconds.
        end: When the ramp ends, in seconds, later than start.
        now: The current moment in seconds.
        final_percent: The size at the end of the ramp, an int up to 100.

    Returns:
        The current size as an int.

    Raises:
        ValueError: If end is not later than start.

    >>> ramp_percent(0, 100, 50, 40)
    20
    >>> ramp_percent(0, 100, 200, 40)
    40
    """
    if end <= start:
        raise ValueError("end must be later than start")
    if now <= start:
        return 0
    if now >= end:
        return final_percent
    return final_percent * (now - start) // (end - start)
