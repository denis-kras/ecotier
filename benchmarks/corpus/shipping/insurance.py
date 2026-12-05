"""Shipment insurance: declared value fees, claim payouts and claim handling."""


def declared_value_fee_cents(value_cents):
    """Return the insurance fee for a declared value.

    A declared value of up to and including 10000 cents is covered free, so
    the fee is 0. Above that the fee is 1 percent of the whole declared value,
    rounded up to the next whole cent, but never less than 150 cents.

    Args:
        value_cents: The declared value in cents, an int not negative.

    Returns:
        The fee in cents as an int.

    Raises:
        ValueError: If value_cents is negative.

    >>> declared_value_fee_cents(5000)
    0
    >>> declared_value_fee_cents(50000)
    500
    """
    if value_cents < 0:
        raise ValueError("value_cents must not be negative")
    if value_cents <= 10000:
        return 0
    return max(150, -(-value_cents // 100))


def claim_payout_cents(loss_cents, insured_cents, deductible_cents=0):
    """Return the amount paid out for a claim.

    The loss is first limited to the insured amount. The deductible is then
    subtracted from that. The payout is never below 0. The deductible
    defaults to 0.

    Args:
        loss_cents: The proven loss in cents, an int not negative.
        insured_cents: The insured amount in cents, an int not negative.
        deductible_cents: The deductible in cents, an int not negative.

    Returns:
        The payout in cents as an int.

    Raises:
        ValueError: If any amount is negative.

    >>> claim_payout_cents(3000, 5000, 500)
    2500
    >>> claim_payout_cents(9000, 5000)
    5000
    """
    if loss_cents < 0 or insured_cents < 0 or deductible_cents < 0:
        raise ValueError("amounts must not be negative")
    covered = min(loss_cents, insured_cents)
    return max(0, covered - deductible_cents)


def claim_in_time(days_since_delivery, window_days=30):
    """Tell whether a claim is still within the claim period.

    A claim may be filed up to and including the last day of the window, so a
    claim on day 30 of a 30 day window is in time and one on day 31 is late.
    The window defaults to 30 days.

    Args:
        days_since_delivery: Whole days since delivery, an int not negative.
        window_days: Length of the claim period in days. Defaults to 30.

    Returns:
        True when the claim is in time, otherwise False.

    Raises:
        ValueError: If days_since_delivery is negative.

    >>> claim_in_time(30)
    True
    >>> claim_in_time(31)
    False
    """
    if days_since_delivery < 0:
        raise ValueError("days_since_delivery must not be negative")
    return days_since_delivery <= window_days


def oldest_claims_first(claims):
    """Order open claims for handling, the longest open first.

    Claims are sorted by days open from the highest to the lowest. Claims that
    have been open for the same number of days are ordered by claim id in
    ascending text order.

    Args:
        claims: A list of (claim_id, days_open) tuples, possibly empty.

    Returns:
        A list of claim ids in handling order.

    >>> oldest_claims_first([("c", 4), ("a", 4), ("b", 4)])
    ['a', 'b', 'c']
    >>> oldest_claims_first([])
    []
    """
    ordered = sorted(claims, key=lambda claim: (-claim[1], claim[0]))
    return [claim_id for claim_id, _ in ordered]
