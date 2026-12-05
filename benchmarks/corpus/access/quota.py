"""Storage quota accounting in whole kilobytes.

Every amount is an int number of kilobytes. A limit of 0 is the way to say
that an account has no quota at all.
"""


class QuotaExceeded(ValueError):
    """Raised when a charge would take usage over the limit."""


def remaining_quota(limit_kb, used_kb):
    """Return how much space is left under a quota.

    A limit of 0 means the account is unlimited and the result is None. For a
    real limit the result is the limit minus the usage, and it is never
    below 0 even when the account is over its limit.

    Args:
        limit_kb: The quota in kilobytes, an int that is not negative.
        used_kb: The space used in kilobytes, an int that is not negative.

    Returns:
        The kilobytes left as an int, or None for an unlimited account.

    >>> remaining_quota(1000, 250)
    750
    >>> remaining_quota(1000, 1400)
    0
    """
    if limit_kb == 0:
        return None
    return max(0, limit_kb - used_kb)


def charge(used_kb, amount_kb, limit_kb):
    """Add an amount to the usage of an account and return the new usage.

    The new usage may reach the limit exactly but not pass it: a charge that
    would end above the limit raises QuotaExceeded and changes nothing. With
    a limit of 0 every charge is accepted.

    Args:
        used_kb: The current usage in kilobytes, an int that is not negative.
        amount_kb: The size to add in kilobytes, an int that is not negative.
        limit_kb: The quota in kilobytes, with 0 meaning unlimited.

    Returns:
        The new usage in kilobytes as an int.

    Raises:
        QuotaExceeded: If the new usage would be above a non-zero limit.

    >>> charge(400, 100, 1000)
    500
    >>> charge(900, 100, 1000)
    1000
    """
    total = used_kb + amount_kb
    if limit_kb and total > limit_kb:
        raise QuotaExceeded("%d kB would pass the limit of %d kB" % (total, limit_kb))
    return total


def refund(used_kb, amount_kb):
    """Take an amount off the usage of an account, for example after a delete.

    The usage never drops below 0: refunding more than is used leaves an
    empty account instead of a negative one.

    Args:
        used_kb: The current usage in kilobytes, an int that is not negative.
        amount_kb: The size to give back in kilobytes, an int that is not
            negative.

    Returns:
        The new usage in kilobytes as an int that is not negative.

    >>> refund(500, 120)
    380
    >>> refund(50, 80)
    0
    """
    return max(0, used_kb - amount_kb)


def percent_used(used_kb, limit_kb):
    """Return how full a quota is as a whole percentage.

    The share is rounded up to the next whole percent, so any non-empty
    usage shows at least 1. The result is capped at 100 for accounts that
    are over their limit. Usage of 0 gives 0, and so does an unlimited
    account with a limit of 0.

    Args:
        used_kb: The space used in kilobytes, an int that is not negative.
        limit_kb: The quota in kilobytes, with 0 meaning unlimited.

    Returns:
        The percentage as an int from 0 to 100.

    >>> percent_used(500, 1000)
    50
    >>> percent_used(2000, 1000)
    100
    """
    if limit_kb == 0 or used_kb == 0:
        return 0
    percent = -(-used_kb * 100 // limit_kb)
    return min(percent, 100)
