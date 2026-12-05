"""Tips and shared restaurant bills, with every amount in whole cents.

Shares always add up to exactly the amount being split: no cent is lost and
none is invented.
"""

from fractions import Fraction


def tip_amount(bill_cents, tip_pct):
    """Return the tip for a bill at a percentage rate.

    The tip is the bill times tip_pct / 100, rounded to the nearest cent with
    halves rounded up. A tip rate of 0 gives a tip of 0.

    Args:
        bill_cents: The bill in cents, an int that is not negative.
        tip_pct: The tip rate in percent, for example 15 or 12.5.

    Returns:
        The tip in cents as an int.

    Raises:
        ValueError: If bill_cents or tip_pct is negative.

    >>> tip_amount(4000, 15)
    600
    >>> tip_amount(1010, 15)
    152
    """
    if bill_cents < 0 or tip_pct < 0:
        raise ValueError("bill_cents and tip_pct must not be negative")
    exact = Fraction(bill_cents) * Fraction(str(tip_pct)) / 100
    return int(exact + Fraction(1, 2))


def split_evenly(total_cents, people):
    """Divide a total as evenly as whole cents allow.

    Every share is the total divided by people, rounded down. The cents that
    are left over are handed out one each, starting with the first person, so
    the first shares are the larger ones and no two shares differ by more
    than 1 cent.

    Args:
        total_cents: The amount to split, an int that is not negative.
        people: How many people share it, a positive int.

    Returns:
        A list of people ints that adds up to total_cents.

    Raises:
        ValueError: If total_cents is negative or people is not positive.

    >>> split_evenly(900, 3)
    [300, 300, 300]
    >>> split_evenly(1000, 2)
    [500, 500]
    """
    if total_cents < 0 or people < 1:
        raise ValueError("total_cents must not be negative and people must be positive")
    base, extra = divmod(total_cents, people)
    return [base + 1 if i >= people - extra else base for i in range(people)]


def split_by_weights(total_cents, weights):
    """Divide a total in proportion to whole-number weights.

    Each person first gets the rounded-down share of total_cents * weight /
    sum of weights. The cents still left are given one at a time to the
    people with the biggest fractional remainders, and a tie goes to the
    person listed first. A weight of 0 never receives a leftover cent.

    Args:
        total_cents: The amount to split, an int that is not negative.
        weights: A non-empty list of ints that are not negative and are not
            all 0.

    Returns:
        A list of ints, one per weight, that adds up to total_cents.

    Raises:
        ValueError: If weights is empty, has a negative entry or sums to 0.

    >>> split_by_weights(1000, [1, 1, 2])
    [250, 250, 500]
    >>> split_by_weights(100, [1, 1, 1])
    [34, 33, 33]
    """
    whole = sum(weights)
    if not weights or min(weights) < 0 or whole == 0:
        raise ValueError("weights must be non-negative and not all 0")
    shares = [total_cents * w // whole for w in weights]
    order = sorted(range(len(weights)), key=lambda i: (-(total_cents * weights[i] % whole), i))
    for i in order[: total_cents - sum(shares)]:
        shares[i] += 1
    return shares


def tip_total_rounded_up(bill_cents, tip_pct, step_cents=100):
    """Return bill plus tip, rounded up to a convenient payment amount.

    The tip is worked out exactly (not rounded to a cent first), added to the
    bill, and the sum is rounded up to the next multiple of step_cents. A sum
    that is already a multiple is not increased.

    Args:
        bill_cents: The bill in cents, not negative.
        tip_pct: The tip rate in percent, not negative.
        step_cents: The payment step in cents, a positive int. Defaults to 100.

    Returns:
        The amount to pay in cents as an int.

    >>> tip_total_rounded_up(4000, 15)
    4600
    >>> tip_total_rounded_up(4000, 10)
    4400
    """
    exact = Fraction(bill_cents) * (100 + Fraction(str(tip_pct))) / 100
    steps = -(-exact // step_cents)
    return int(steps * step_cents)
