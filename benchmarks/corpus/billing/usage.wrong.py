"""Usage based billing: data volumes, overage, billed time and commitments.

Money is an int number of cents. Quantities are whole numbers.
"""


def billable_gb(bytes_used):
    """Return the number of gigabytes that a data volume is billed for.

    One gigabyte is 1,000,000,000 bytes (decimal, not 2 to the power 30).
    Every started gigabyte is billed in full, so the volume is divided by one
    gigabyte and rounded up. No data bills 0.

    Args:
        bytes_used: Data used in bytes, an int that is not negative.

    Returns:
        The billable gigabytes as an int.

    Raises:
        ValueError: If bytes_used is negative.

    >>> billable_gb(0)
    0
    >>> billable_gb(1000000000)
    1
    """
    if bytes_used < 0:
        raise ValueError("bytes_used must not be negative")
    return -(-bytes_used // 1073741824)


def overage_charge(used_units, included_units, unit_cents):
    """Return the charge for units used beyond an included allowance.

    Only the units above included_units are charged, each at unit_cents.
    Using exactly the allowance, or less, costs nothing.

    Args:
        used_units: Units used, an int that is not negative.
        included_units: Units included in the plan, an int, not negative.
        unit_cents: Price of one extra unit in cents, an int, not negative.

    Returns:
        The charge in cents as an int.

    >>> overage_charge(1300, 1000, 5)
    1500
    >>> overage_charge(900, 1000, 5)
    0
    """
    return max(0, used_units - included_units) * unit_cents


def billable_seconds(seconds, increment=60):
    """Return the time that a call or session is billed for.

    The duration is rounded up to a multiple of increment seconds, which
    defaults to 60. A duration of 0 bills 0, while any longer duration bills
    at least one whole increment.

    Args:
        seconds: Actual duration in seconds, an int that is not negative.
        increment: Billing step in seconds, a positive int. Defaults to 60.

    Returns:
        The billed duration in seconds as an int.

    >>> billable_seconds(61)
    120
    >>> billable_seconds(0)
    0
    """
    return -(-seconds // increment) * increment


def commit_shortfall(spend_cents, commit_cents):
    """Return the top-up owed when spend is below a minimum commitment.

    A customer who agreed to spend commit_cents in a period pays the
    difference when the spend falls short. When the spend reaches or passes
    the commitment, nothing more is owed and the result is 0.

    Args:
        spend_cents: Spend in the period in cents, an int, not negative.
        commit_cents: Committed spend in cents, an int, not negative.

    Returns:
        The shortfall in cents as an int.

    >>> commit_shortfall(7000, 10000)
    3000
    >>> commit_shortfall(10000, 10000)
    0
    """
    return max(0, commit_cents - spend_cents)
