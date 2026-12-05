"""Parking fees for a small car park, in whole cents and whole hours.

All money values are integers in cents and all durations are integers in
minutes. The functions never read the clock: callers pass the times in.
"""

CURRENCY = "EUR"


def billable_hours(minutes, grace_minutes=15):
    """Return the number of hours that a stay is billed for.

    A stay that is no longer than the grace period is free and bills 0 hours.
    Any longer stay is billed from its first minute: the whole stay (the grace
    period is not deducted) is rounded up to the next full hour.

    Args:
        minutes: Length of the stay in minutes, an int that is not negative.
        grace_minutes: Free period in minutes. Defaults to 15.

    Returns:
        The billable hours as an int.

    Raises:
        ValueError: If minutes is negative.

    >>> billable_hours(10)
    0
    >>> billable_hours(61)
    2
    """
    if minutes < 0:
        raise ValueError("minutes must not be negative")
    if minutes <= grace_minutes:
        return 0
    return -(-minutes // 60)


def apply_daily_cap(fee_cents, cap_cents):
    """Limit a day's fee to the daily cap.

    The result is the fee itself when the fee is below the cap, and the cap
    otherwise. A cap of 0 means that the car park has no cap, so the fee is
    returned unchanged.

    Args:
        fee_cents: The uncapped fee in cents, an int that is not negative.
        cap_cents: The daily cap in cents, or 0 for no cap.

    Returns:
        The fee to charge, in cents.

    >>> apply_daily_cap(1800, 1500)
    1500
    >>> apply_daily_cap(900, 1500)
    900
    """
    if cap_cents == 0:
        return fee_cents
    return min(fee_cents, cap_cents)


def night_surcharge(entry_hour, base_cents):
    """Return the night surcharge for a car that enters at the given hour.

    The surcharge applies to entry hours 22 and 23 and to hours 0 up to and
    including 5 (that is from 22:00 to 05:59). It is 25 percent of the base
    fee, rounded half up to a whole cent. For every other entry hour the
    surcharge is 0.

    Args:
        entry_hour: Hour of entry, an int from 0 to 23.
        base_cents: Base fee in cents, an int that is not negative.

    Returns:
        The surcharge in cents as an int.

    Raises:
        ValueError: If entry_hour is outside 0 to 23.

    >>> night_surcharge(23, 1000)
    250
    >>> night_surcharge(12, 1000)
    0
    """
    if not 0 <= entry_hour <= 23:
        raise ValueError("entry_hour must be 0 to 23")
    if entry_hour >= 22 or entry_hour <= 5:
        return (base_cents * 25 + 50) // 100
    return 0


def format_fee(cents):
    """Format an amount of cents as text with the currency code first.

    The text is the currency code, one space, the whole units and exactly two
    decimals, for example "EUR 12.05". Zero is "EUR 0.00". There is no
    thousands separator.

    Args:
        cents: The amount in cents, an int that is not negative.

    Returns:
        The formatted string.

    Raises:
        ValueError: If cents is negative.

    >>> format_fee(1205)
    'EUR 12.05'
    >>> format_fee(7)
    'EUR 0.07'
    """
    if cents < 0:
        raise ValueError("cents must not be negative")
    return f"{CURRENCY} {cents // 100}.{cents % 100:02d}"
